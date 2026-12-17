#!/usr/bin/env python3
"""Build one-take .se.  Probe mode: TRUE single spline (mars+jupiter
merged in Mars frame, zero Body switches -- 2026-12-16 jump fix).
Full mode: 18 v9 splines back-to-back in ONE script (not yet merged;
waypoint/label switching between units still needed there)."""
import json, re, os, sys

BASE = '.'
MF = json.load(open(f'{BASE}/manifest_v9.json'))['units']
ORDER = [m['key'] for m in MF]
DUR = {m['key']: m['duration'] for m in MF}

def parse(key):
    txt = open(f'{BASE}/se_v9/{key}.se').read().splitlines()
    i = txt.index('ClearSplinePaths')
    header = txt[:i]
    # spline block lines from ClearSplinePaths to Select line
    j = next(n for n, l in enumerate(txt) if l.startswith('Select '))
    block = txt[i:j]
    knots = [l for l in block if l.startswith('(')]
    meta = [l for l in block if not l.startswith('(') and l not in ('}', 'SplineData {')]
    return header, meta, knots

def knot_t(l):
    return float(l[1:].split(',')[0])

def retime(l, dt):
    t = knot_t(l) - dt
    return re.sub(r'^\(\d+\.\d+', f'({t:.3f}', l)

def seg_block(key, first=False, last=False):
    header, meta, knots = parse(key)
    T = DUR[key]
    lo = 0.0 if first else 8.0
    hi = 8.0 + T + (4.0 if last else 0.0)
    ks = [retime(l, lo) for l in knots if lo - 1e-9 <= knot_t(l) <= hi + 1e-9]
    dur = hi - lo
    out = []
    # Orbit policy (user 2026-12-16): no orbit lines inside solar system;
    # planet orbits only during solar_lookback; off afterwards.
    orbit_planets = (key == 'solar_lookback')
    def orbit_filter(lines):
        res=[]
        for l in lines:
            if l.startswith('Set ShowOrbitsPlanets'):
                res.append(f"Set ShowOrbitsPlanets {'true' if orbit_planets else 'false'}")
            elif l.startswith('Set ShowOrbitsMoons'):
                res.append('Set ShowOrbitsMoons false')
            elif l.strip() in ('Show Orbits','Hide Orbits'):
                res.append('Show Orbits' if orbit_planets else 'Hide Orbits')
            else:
                res.append(l)
        return res
    if first:
        out += orbit_filter([l for l in header if not l.startswith('//')])
    else:
        # only Set/Clear/Waypoint/Show/Hide lines; no Date/StartTime reset
        out += orbit_filter([l for l in header if re.match(
            r'^(Set |ClearWaypoints|Waypoint |Show |Hide )', l)])
    for l in meta:
        if l.startswith('Duration '):
            out.append(f'Duration {dur:.4f}')
        elif l.startswith('SplinePath '):
            out.append(f'SplinePath "v9x_{key}" {{')
        else:
            out.append(l)
    out.append('SplineData {')
    out += ks
    out += ['}', '}', f'Select "v9x_{key}"', 'Goto { Time 0 }',
            f'PlaySplinePath "v9x_{key}"', f'Wait {dur:.4f}']
    return out, dur

def build(keys, path):
    lines = [f'// one-take v9x segments={",".join(keys)}']
    total = 0.0
    for n, key in enumerate(keys):
        blk, dur = seg_block(key, first=(n == 0), last=(n == len(keys) - 1))
        lines += blk
        total += dur
        print(key, round(dur, 3), 'cum', round(total, 3))
    open(path, 'w').write('\n'.join(lines) + '\n')
    print('TOTAL', round(total, 4), '->', path)
    return total

# ---------- true single-spline probe (2026-12-16 jump fix) ----------
# Old probe played mars spline (Body Mars) then jupiter spline
# (Body Jupiter) back-to-back: at the switch (~68s) the camera
# teleported between reference frames -- Jupiter flew past at 66s,
# then Jupiter+Saturn reappeared ahead at 68s (user review).
# Merged probe: ONE SplinePath, Body Mars / Parent Sol for the whole
# recording.  Jupiter knots are translated by the Mars->Jupiter
# centre offset into the Mars frame; quaternions are already in the
# common design frame.  Zero Body switches, zero header switches.
# Waypoints: Sun/Mars/Jupiter only -- Saturn/Uranus/Neptune/Pluto/
# Earth labels hidden for the whole probe, so no second planet label
# ahead during Jupiter approach.
# Centre offset: design H (Keplerian, gen_v9._H_REAL) by default;
# if script/calibration_offsets.json exists with
# {"jupiter_minus_mars_km": [x,y,z]} (SE-measured), that wins.
PC_KM = 3.085677581e13
PROBE_WPS = ('太阳', '火星', '木星')

def _centre_offset_km():
    cal = f'{BASE}/calibration_offsets.json'
    if os.path.exists(cal):
        d = json.load(open(cal))
        if 'jupiter_minus_mars_km' in d:
            print('calibration offset from', cal, d['jupiter_minus_mars_km'])
            return [float(x) for x in d['jupiter_minus_mars_km']]
    sys.path.insert(0, f'{BASE}/script')
    import gen_v9 as _g
    off = (_g._H_REAL['jupiter'] - _g._H_REAL['mars']).tolist()
    print('design H offset jupiter-mars km', off)
    return off

def _parse_knot(l):
    f = [x.strip() for x in l.strip().strip('()').split(',')]
    return float(f[0]), [float(x) for x in f[1:4]], f[4:]

def build_probe_single(path):
    off_pc = [x / PC_KM for x in _centre_offset_km()]
    header, meta, knots_m = parse('mars')
    _, _, knots_j = parse('jupiter')
    Tm, Tj = DUR['mars'], DUR['jupiter']
    # mars: preroll + duration (no tail); jupiter: from t=8 (unit
    # start, same global instant as mars end) through duration+tail
    km = [_parse_knot(l) for l in knots_m if knot_t(l) <= 8.0 + Tm + 1e-9]
    kj = [_parse_knot(l) for l in knots_j if knot_t(l) >= 8.0 - 1e-9]
    t_switch = 8.0 + Tm
    merged = [(t, p, q) for t, p, q in km]
    for t, p, q in kj:
        tt = t_switch + (t - 8.0)
        if tt <= merged[-1][0] + 1e-9:
            continue  # duplicate boundary knot
        merged.append((tt, [p[i] + off_pc[i] for i in range(3)], q))
    total = merged[-1][0]
    # header: mars header, orbits off, waypoints Sun/Mars/Jupiter only
    out = ['// one-take SINGLE spline probe mars->jupiter, Body Mars, '
           'zero switches, waypoints Sun/Mars/Jupiter only']
    for l in header:
        if l.startswith('//'):
            continue
        if l.startswith('Waypoint '):
            name = re.match(r'Waypoint "([^"]+)"', l).group(1)
            if name not in PROBE_WPS:
                continue
        if l.startswith('Set ShowOrbits'):
            l = re.sub(r'(true|false)$', 'false', l)
        if l.strip() in ('Show Orbits', 'Hide Orbits'):
            l = 'Hide Orbits'
        out.append(l)
    follow = [l for l in meta if l.startswith('FollowQuat')]
    out += ['ClearSplinePaths', 'SplinePath "v9_probe_fix3_20261216" {',
            'Body "Mars"', 'Parent "Sol"', 'SyncRot false',
            f'Duration {total:.4f}', 'PosSpline "Catmull-Rom"',
            'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"'] + follow
    out.append('SplineData {')
    for t, p, q in merged:
        out.append(f'({t:.3f}, {p[0]:.12e}, {p[1]:.12e}, {p[2]:.12e}, '
                   f'{", ".join(q)})')
    out += ['}', '}', 'Select "v9_probe_fix3_20261216"', 'Goto { Time 0 }',
            'PlaySplinePath "v9_probe_fix3_20261216"', f'Wait {total:.4f}']
    open(path, 'w').write('\n'.join(out) + '\n')
    print('probe single spline knots', len(merged), 'switch_t',
          round(t_switch, 3), 'TOTAL', round(total, 4), '->', path)
    return total

if __name__ == '__main__':
    os.makedirs(f'{BASE}/se_v9x', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'probe':
        build_probe_single(f'{BASE}/se_v9x/probe_mars_jupiter_single.se')
    else:
        build(ORDER, f'{BASE}/se_v9x/onetake_v9x.se')
