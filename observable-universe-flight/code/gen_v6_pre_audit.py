import math, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g
from gen_full_v3 import spline_lines, quat_from_aim

BASE = '.'
OUT = f'{BASE}/se_v6'; os.makedirs(OUT, exist_ok=True)
PC, AU, LY, C = g.PC, g.AU, g.LY, g.C
S = g.S; norm = g.norm; smooth = g.smooth
ARB = norm([0.2, 0.9, 0.39])

def frame(s, sign=1):
    s = norm(s); u = norm(np.cross(s, [0, 0, 1.0])) * sign
    if np.linalg.norm(u) < 0.1: u = norm(np.cross(s, [0, 1.0, 0])) * sign
    n = norm(np.cross(s, u)); return s, u, n

def hermite_val(x, m0, m1):
    return (x**3 - 2*x**2 + x) * m0 + (-2*x**3 + 3*x**2) + (x**3 - x**2) * m1

class Unit:
    def __init__(self, key, body, parent, T, pos, aim, up, labels, wps, target_cn,
                 earth_ly, state_fn, nav):
        self.__dict__.update(locals()); del self.self
    def vel(self, t):
        dt = 0.02; return (self.pos(t + dt) - self.pos(t - dt)) / (2 * dt)

def planet_unit(key, body, R, sign, Tapp=10, Tarc=16, Tdep=10, rarc=4.6,
                earth_ly=(0, 0), target_cn='', labels='planet', extra_wp=None):
    s, u, n = frame(S[key], sign)
    phi0, phi1 = math.radians(45), math.radians(155)  # 110 deg arc, sunlit-upper -> backlit-oblique
    def arc_pos(phi):
        # constant-radius arc: tangent entry/exit exact, no join kink
        # (radius modulation gave 7-9deg velocity-direction kink). 2026-12-15
        r = rarc * R
        return r * (math.cos(phi) * s + math.sin(phi) * u)
    Pe, Px = arc_pos(phi0), arc_pos(phi1)
    te = norm(-math.sin(phi0) * s + math.cos(phi0) * u)
    tx = norm(-math.sin(phi1) * s + math.cos(phi1) * u)
    Lapp, Ldep = 60 * R, 90 * R
    varc = rarc * R * (phi1 - phi0) / Tarc
    T = Tapp + Tarc + Tdep
    def arc_at(x):
        xe = x - 0.08 * math.sin(2 * math.pi * x) / (2 * math.pi)
        return arc_pos(phi0 + (phi1 - phi0) * min(max(xe, 0), 1))
    # instantaneous arc speeds at joins (avg varc mismatched by ~26%)
    v_in = np.linalg.norm(arc_at(0.01) - arc_at(0.0)) / (0.01 * Tarc)
    v_out = np.linalg.norm(arc_at(1.0) - arc_at(0.99)) / (0.01 * Tarc)
    def pos(t):
        if t < Tapp:
            x = t / Tapp
            # distance remaining: hermite 1->0, end slope matches arc speed
            m1 = -v_in * Tapp / Lapp
            # m0=1.2: approach accelerates first (24.4k->26.9k km/s mars t0-2)
            # then brakes to arc speed; aim peak 28.7deg/s <30. Design:
            # approach accelerate / near target slow / departure accelerate.
            d = Lapp * (1 - hermite_val(min(max(x, -0.8), 1.0), 1.2, -m1)) if x >= 0 else Lapp * (1 - x * 1.2)
            return Pe - te * max(d, 0.0) if t >= 0 else Pe - te * (Lapp - t * 1.2 * Lapp / Tapp)
        if t < Tapp + Tarc:
            return arc_at((t - Tapp) / Tarc)
        x = (t - Tapp - Tarc) / Tdep
        m0 = v_out * Tdep / Ldep
        d = Ldep * hermite_val(min(max(x, 0), 1.3), m0, 2.2)
        return Px + tx * d
    def aim(t, p):
        jd = -p / np.linalg.norm(p)
        # sun blend in last half of arc + departure: include sun, planet stays in frame
        f = 0.40 * smooth((t - (Tapp + Tarc * 0.45)) / (Tarc * 0.55))
        a = norm(jd * (1 - f) + s * f)
        # NO heading turn inside segment: 170deg in 4s = 143deg/s whip,
        # violates design slow-continuous turn (v5 audit cap 30deg/s, 12s).
        # Departure lookback holds to the cut (design fig departure arrows
        # all point back at planet); midpoint turn is compressed into the
        # segment-boundary hard cut to next approach. Fixed 2026-12-15 audit.
        return a
    def state(t):
        return ('加速接近' if t < 3 else '减速接近') if t < Tapp else ('切线绕行' if t < Tapp + Tarc else '加速离开')
    wps = [(target_cn, body, '(0.6, 1.0, 0.6, 1.0)'), ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)')] + (extra_wp or [])
    return Unit(key, body, 'Sol', T, pos, aim, n, labels, wps, target_cn, earth_ly, state, 'solar')

def earth_unit():
    s, u, n = frame(S['earth'], 1)
    d = norm(-s + 0.45 * u); T = 25.0
    def pos(t):
        x = min(max(t / T, -0.3), 1.15)
        r = 3.0 * (70 / 3.0) ** (max(x,0) ** 1.25) * 6371 * (1+min(x,0))
        return r * d
    def aim(t, p):
        # lookback at Earth to the cut; no 5s heading whip (was 156deg/s)
        return -p / np.linalg.norm(p)
    return Unit('earth', 'Earth', 'Sol', T, pos, aim, n, 'planet',
                [('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'), ('火星', 'Mars', '(1.0, 0.6, 0.4, 1.0)'),
                 ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)')],
                '地球', (0.0, 0.00004), lambda t: '加速离开' if t < 18 else '巡航', 'solar')

def flyby_unit(key, body, parent, Rvis, offset_mult, T, earth_ly, target_cn,
               labels='nebula', nav='galaxy', wps=None, aim_back=False):
    a = ARB; b = norm(np.cross(a, [0, 0, 1.0])); n = norm(np.cross(a, b))
    off = offset_mult * Rvis; L = 9 * off; k = 1.4
    def pos(t):
        x = min(max(t / T, -0.25), 1.2)
        # sinh profile: slowest at closest approach, faster at ends
        # (design: flyby slows to look, then accelerates away).
        # tanh was inverted: fastest at center, HUD state false. 2026-12-15.
        z = L * math.sinh(k * (2 * x - 1)) / math.sinh(k)
        return z * a + off * b
    def aim(t, p):
        return -p / np.linalg.norm(p)
    def state(t):
        x = t / T
        return '减速接近' if x < 0.38 else ('飞掠' if x < 0.62 else '加速离开')
    return Unit(key, body, parent, T, pos, aim, n, labels, wps or
                [(target_cn, body, '(0.6, 1.0, 0.6, 1.0)')], target_cn, earth_ly, state, nav)

def recede_unit(key, body, parent, R, r0, r1, T, earth_ly, target_cn, labels,
                wps, nav, dirv=None, state_name='远离回望'):
    d = norm(dirv) if dirv is not None else ARB
    n = norm(np.cross(d, [0, 0, 1.0])) if abs(d[2]) < 0.9 else np.array([0., 1, 0])
    def pos(t):
        x = min(max(t / T, -0.2), 1.1)
        return r0 * (r1 / r0) ** (max(x,0) ** 1.15) * R * d * (1+min(x,0)*0.5)
    def aim(t, p):
        return -p / np.linalg.norm(p)
    return Unit(key, body, parent, T, pos, aim, n, labels, wps, target_cn,
                earth_ly, lambda t: state_name, nav)

def build():
    units = [earth_unit()]
    # NO moon segment (user 2026-12-15): Earth departure -> Mars directly.
    # Total 646s, 17 segments.
    G = '(0.6, 1.0, 0.6, 1.0)'
    planets = [('mars', 'Mars', 3390, 1, '火星', (0.00004, 2.4e-5), [('木星', 'Jupiter', G)]),
               ('jupiter', 'Jupiter', 69911, -1, '木星', (2.4e-5, 8.2e-5),
                [('木卫一', 'Io', G), ('木卫二', 'Europa', G), ('木卫三', 'Ganymede', G),
                 ('木卫四', 'Callisto', G), ('土星', 'Saturn', G)]),
               ('saturn', 'Saturn', 58232, 1, '土星', (8.2e-5, 1.5e-4),
                [('土卫六', 'Titan', G), ('天王星', 'Uranus', G)]),
               ('uranus', 'Uranus', 25362, -1, '天王星', (1.5e-4, 3.0e-4), [('海王星', 'Neptune', G)]),
               ('neptune', 'Neptune', 24622, 1, '海王星', (3.0e-4, 4.8e-4), [('冥王星', 'Pluto', G)]),
               ('pluto', 'Pluto', 1188, -1, '冥王星', (4.8e-4, 6.2e-4), [('比邻星', 'Proxima', G)])]
    for key, body, R, sign, cn, ely, xwp in planets:
        units.append(planet_unit(key, body, R, sign, earth_ly=ely, target_cn=cn, extra_wp=xwp))
    se = norm(S['earth']); u = norm(np.cross(se, [0, 0, 1.0]))
    units.append(recede_unit('solar_lookback', 'Earth', 'Sol', 6371,
                             25 * AU / 6371, 1.6 * LY / 6371, 45, (6.2e-4, 1.6),
                             '太阳系', 'solar',
                             [('太阳系', 'Sol', '(0.6, 0.9, 1.0, 1.0)'),
                              ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)'), ('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'),
                              ('比邻星', 'Proxima', '(0.6, 1.0, 0.6, 1.0)')],
                             'solar', dirv=norm(-se + 0.35 * u)))
    G = '(0.6, 1.0, 0.6, 1.0)'
    units.append(flyby_unit('proxima', 'Proxima', 'Milky Way', 107280, 60, 35,
                            (1.6, 4.24), '比邻星', labels='star',
                            wps=[('比邻星', 'Proxima', G), ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)'),
                                 ('猎户座大星云', 'M 42', G)]))
    neb = [('orion', 'M 42', 12 * LY, 2.0, 35, '猎户座大星云', (4.24, 1344), '马头星云', 'Horsehead Nebula'),
           ('horsehead', 'Horsehead Nebula', 3.5 * LY, 2.2, 30, '马头星云', (1344, 1375), '礁湖星云', 'M 8'),
           ('lagoon', 'M 8', 55 * LY, 1.6, 30, '礁湖星云', (1375, 4100), '鹰状星云', 'M 16'),
           ('eagle', 'M 16', 35 * LY, 1.8, 30, '鹰状星云', (4100, 7000), '欧米伽星团', 'NGC 5139'),
           ('omega', 'NGC 5139', 86 * LY, 1.6, 30, '欧米伽星团', (7000, 15800), '银河系中心', 'Milky Way Central Black Hole'),
           ('galcenter', 'Milky Way Central Black Hole', 50 * LY, 2.0, 35, '银河系中心', (15800, 26000), '银河系', 'Milky Way')]
    for key, body, R, om, T, cn, ely, ncn, nbody in neb:
        units.append(flyby_unit(key, body, 'Milky Way', R, om, T, ely, cn,
                                wps=[(cn, body, G), (ncn, nbody, G)]))
    mwdir = S.get('mw_dir', [0.25, 0.15, 0.957])
    units.append(recede_unit('mw_recede', 'Milky Way', 'Milky Way', 50000 * LY,
                             1.05, 11.0, 60, (26000, 560000), '银河系', 'galaxy',
                             [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
                              ('太阳系', 'Sol', '(0.6, 0.9, 1.0, 1.0)'),
                              ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
                              ('大麦哲伦云', 'LMC', '(0.6, 1.0, 0.6, 1.0)'),
                              ('小麦哲伦云', 'SMC', '(0.6, 1.0, 0.6, 1.0)')],
                             'galaxy', dirv=mwdir))
    units.append(recede_unit('universe_recede', 'Milky Way', 'Milky Way', 50000 * LY,
                             11.0, 60000.0, 75, (560000, 46.5e9), '可观测宇宙', 'galaxy',
                             [('银河系', 'Milky Way', '(1.0, 0.9, 0.6, 1.0)')],
                             'off', dirv=mwdir))
    return units

# v5 recorded extras (gen_v5.py): DSO suppresses background nebulae/galaxies,
# mw exposure anti-white-fog, universe galaxy limit, proxima/solar flare.
DSO = ['Set NebulaMagnLimit 0', 'Set ClusterMagnLimit 0', 'Set GalaxyMagnLimit -5']
EXTRAS = {
    'solar_lookback': ['Set LensFlareBright 0.3', 'Set PseudoFlareBright 0.3',
                       'Set PointFlareBright 0.5', 'Set BloomBright 0.2'],
    'proxima': ['Set LensFlareBright 1.6', 'Set PseudoFlareBright 0.4',
                'Set PointFlareBright 2.5', 'Set BloomBright 0.6',
                'Set ExposureComp 0.2', 'Set StarMagnLimit 0'],
    'mw_recede': ['Set GalaxyMagnLimit 7', 'Set DSOBrightness 1.0',
                  'Set PointOverbright 0.8', 'Set ExposureComp -1.0', 'Set BloomBright 0.2'],
    'universe_recede': ['Set GalaxyMagnLimit 9', 'Set DSOBrightness 0.9',
                        'Set PointOverbright 1.0'],
}
for _k in ('orion', 'horsehead', 'lagoon', 'eagle', 'omega', 'galcenter'):
    EXTRAS[_k] = DSO

if __name__ == '__main__':
    units = build(); manifest = []; timeline = []; tglob = 0.0
    for un in units:
        lines = spline_lines(f'v6_{un.key}', un.body, un.parent, un.pos, un.aim, un.up, un.T + 4)
        L = g.header(un.labels, un.wps, EXTRAS.get(un.key)) + [''] + lines
        # freeze epoch: replace TimeScale 1 with 0
        L = ['TimeScale 0' if x == 'TimeScale 1' else x for x in L]
        # bulk labels OFF, waypoint names only (v5 recorded定版; bulk-on =
        # label soup). Orbit visibility from labelset is kept.
        import re as _re
        L = [_re.sub(r'^(Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets)) true$',
                     r'\1 false', x) for x in L]
        open(f'{OUT}/{un.key}.se', 'w').write('\n'.join(L) + '\n')
        manifest.append(dict(key=un.key, file=f'{un.key}.se', duration=un.T,
                             record_dur=un.T + 12, start=round(tglob, 1), nav=un.nav,
                             target=un.target_cn))
        knots = []
        for _ln in lines:
            _m = __import__('re').match(r'\(([\d.]+),\s*([-\d.e+]+),\s*([-\d.e+]+),\s*([-\d.e+]+),', _ln)
            if _m: knots.append((float(_m.group(1)), np.array([float(_m.group(i)) * PC for i in (2, 3, 4)])))
        def knot_speed_dist(t):
            tt = t + 8.0
            i = min(range(len(knots)), key=lambda j: abs(knots[j][0] - tt))
            i0, i1 = max(i - 1, 0), min(i + 1, len(knots) - 1)
            dt = knots[i1][0] - knots[i0][0]
            return np.linalg.norm(knots[i1][1] - knots[i0][1]) / dt, np.linalg.norm(knots[i][1])
        for sec in range(int(un.T) + 1):
            t = min(float(sec), un.T); v, _kd = knot_speed_dist(t); p = un.pos(t)
            e0, e1 = un.earth_ly; x = t / un.T
            ed = math.exp(math.log(max(e0, 1e-7)) + (math.log(max(e1, 1e-7)) - math.log(max(e0, 1e-7))) * x) if e0 > 0 else e1 * x
            timeline.append(dict(t=round(tglob + t, 1), segment=un.key, target=un.target_cn,
                                 state=un.state_fn(t), nav=un.nav,
                                 speed_km_s=float(f'{v:.6g}'), c_multiple=float(f'{v / C:.6g}'),
                                 dist_target_km=float(f'{_kd:.6g}'),
                                 dist_earth_ly=float(f'{ed:.6g}')))
        tglob += un.T
        print(un.key, un.T, 'cum', round(tglob, 1))
    json.dump(manifest, open(f'{BASE}/manifest_v6.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(timeline, open(f'{BASE}/timeline_v6.json', 'w'), ensure_ascii=False)
    print('total', tglob)
