import math, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g

BASE = '.'
OUT = f'{BASE}/se_full_v3'
os.makedirs(OUT, exist_ok=True)
PC = g.PC; AU = g.AU; LY = g.LY
S = g.S
norm = g.norm; smooth = g.smooth

def quat_from_aim(aim, up_hint):
    f = norm(np.array(aim, float)); up = norm(np.array(up_hint, float))
    if abs(np.dot(f, up)) > 0.95:
        up = norm(np.cross(f, [1.0, 0, 0]))
    r = norm(np.cross(f, up)); up2 = np.cross(r, f)
    m = np.column_stack([r, up2, -f]); tr = np.trace(m)
    if tr > 0:
        Sq = math.sqrt(tr + 1) * 2
        q = np.array([0.25 * Sq, (m[2,1]-m[1,2])/Sq, (m[0,2]-m[2,0])/Sq, (m[1,0]-m[0,1])/Sq])
    else:
        i = int(np.argmax(np.diag(m)))
        if i == 0:
            Sq = math.sqrt(1 + m[0,0] - m[1,1] - m[2,2]) * 2
            q = np.array([(m[2,1]-m[1,2])/Sq, 0.25*Sq, (m[0,1]+m[1,0])/Sq, (m[0,2]+m[2,0])/Sq])
        elif i == 1:
            Sq = math.sqrt(1 + m[1,1] - m[0,0] - m[2,2]) * 2
            q = np.array([(m[0,2]-m[2,0])/Sq, (m[0,1]+m[1,0])/Sq, 0.25*Sq, (m[1,2]+m[2,1])/Sq])
        else:
            Sq = math.sqrt(1 + m[2,2] - m[0,0] - m[1,1]) * 2
            q = np.array([(m[1,0]-m[0,1])/Sq, (m[0,2]+m[2,0])/Sq, (m[1,2]+m[2,1])/Sq, 0.25*Sq])
    return q / np.linalg.norm(q)

def spline_lines(name, body, parent, pos_fn, aim_fn, up_hint, T, preroll=8.0):
    Ttot = preroll + T
    L = ['ClearSplinePaths', f'SplinePath "{name}" {{', f'Body "{body}"', f'Parent "{parent}"',
         'SyncRot false', f'Duration {Ttot:.2f}', 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
         'StereoSpline "Catmull-Rom"']
    p0 = pos_fn(-preroll); q0 = quat_from_aim(aim_fn(-preroll, p0), up_hint)
    L.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
    L.append('SplineData {'); pq = None
    n = int(Ttot / 0.2)
    for i in range(n + 1):
        tt = min(i * 0.2, Ttot); t = tt - preroll
        p = pos_fn(t); q = quat_from_aim(aim_fn(t, p), up_hint)
        if pq is not None and np.dot(q, pq) < 0: q = -q
        pq = q; pp = p / PC
        L.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
    L += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }', f'PlaySplinePath "{name}"', f'Wait {Ttot:.2f}']
    return L

def write_script(fn, labels, waypoints, body_lines, extras=None):
    L = g.header(labels, waypoints, extras) + [''] + body_lines
    open(f'{OUT}/{fn}', 'w').write('\n'.join(L) + '\n')
    print(fn, len(L), 'lines')
    return fn

# ---------- shot lookup (v1 build + v2 fix overrides) ----------
SHOTS = {}
for sh, wp in g.build():
    SHOTS[sh.key] = sh
for idx, sh, wp in g.build_fix():
    SHOTS[sh.key] = sh

def end_pose(key):
    sh = SHOTS[key]
    p = sh.pos(sh.T)
    return sh, p, sh.aim(sh.T, p)

# approx heliocentric positions (AU) from sun dirs: P = -s * r
RAU = dict(earth=1.0, moon=1.0, mars=1.52, jupiter=5.2, saturn=9.58, uranus=19.2, neptune=30.1, pluto=29.7)
def helio(key):
    return -norm(S[key]) * RAU[key]
def dir_to(a, b):
    return norm(helio(b) - helio(a))

WP_SUN_EARTH = g.WP_PLANET
def wp1(name, parent, color='(0.6, 1.0, 0.6, 1.0)'):
    return [(name, parent, color)]

# ---------- generic transition: continue departing A, turn aim to B ----------
def transition(fn, akey, body, parent, R, aim_b, wp_b, labels='planet', T=4.0, k=None,
               end_r_mult=None, extras=None, extra_wp=None, start=None):
    if start is None:
        sh, p_end, aim_end = end_pose(akey)
    else:
        p_end, aim_end = start
    if k is None:
        k = 0.8
    if end_r_mult:
        k = math.log(end_r_mult) / T
    up = norm(np.cross(norm(p_end), [0, 0, 1.0])) if abs(norm(p_end)[2]) < 0.9 else np.array([0., 1, 0])
    # up hint: keep roughly segment's n if available
    sh = SHOTS.get(akey)
    if sh is not None and hasattr(sh, 'n'):
        up = sh.n
    def pos_fn(t):
        kk = k if t >= 0 else 0.06
        return p_end * math.exp(kk * t)
    def aim_fn(t, p):
        if t < 0:
            return aim_end
        f = smooth((t - 0.4) / max(T - 1.2, 0.5))
        return norm(aim_end * (1 - f) + norm(aim_b) * f)
    lines = spline_lines(fn.replace('.se', ''), body, parent, pos_fn, aim_fn, up, T)
    wps = list(extra_wp or []) + wp_b
    return write_script(fn, labels, wps, lines, extras)

# ---------- probes ----------
def probe_earth_moon():
    # earth pullback spline 10s (3R -> 40R), then Center/Goto Moon, Orbit 180, Goto Earth far
    sh = SHOTS['earth']
    pb = sh.pullback
    def pos_fn(t):
        tt = min(max(t, 0), 10.0)
        x = tt / 10.0
        r = 3.0 * (40.0 / 3.0) ** (x ** 1.2)
        return r * norm(pb['dir']) * sh.R
    def aim_fn(t, p):
        return -norm(p)
    lines = spline_lines('probe_em_a', 'Earth', 'Sol', pos_fn, aim_fn, sh.n, 10.0)
    lines += [
        'Select "Moon"',
        'Center { Time 3 }',
        'Wait 3.5',
        'Goto { Time 12 AccelTime 3 DriftTime 6 DecelTime 3 DistRad 7 Center true }',
        'Wait 12.5',
        'Orbit { AngularSpeed 22.5 FadeTime 2 Func "Cubic" }',
        'Wait 8.5',
        'StopOrbit { FadeTime 1.5 Func "Cubic" }',
        'Wait 1.5',
        'Select "Earth"',
        'Goto { Time 10 AccelTime 2.5 DriftTime 5 DecelTime 2.5 DistRad 85 Center true }',
        'Wait 10.5',
        'Wait 4',
    ]
    wps = [('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)'), ('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'),
           ('月球', 'Moon', '(0.9, 0.9, 0.9, 1.0)')]
    write_script('probe_em.se', 'planet', wps, lines)

def probe_3gal():
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    cands = [
        ('a_mwdir_r40', mwdir, 40),
        ('b_mwdir_r90', mwdir, 90),
        ('c_perp_r60', norm(np.cross(mwdir, [0, 0, 1.0])), 60),
        ('d_up_r60', norm([0.1, 0.2, 1.0]), 60),
    ]
    lines = []
    for name, d, r in cands:
        def make(d=d, r=r):
            def pos_fn(t):
                rr = r * math.exp(0.02 * max(t, 0))
                return rr * d * MWR
            def aim_fn(t, p):
                return -d
            return pos_fn, aim_fn
        pf, af = make()
        lines += spline_lines('probe3_' + name, 'Milky Way', 'Milky Way', pf, af,
                              norm(np.cross(d, [0, 1.0, 0])), 5.0, preroll=2.0)
    wps = [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'), ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
           ('大麦哲伦云', 'LMC', '(0.7, 1.0, 0.7, 1.0)'), ('小麦哲伦云', 'SMC', '(0.7, 1.0, 0.7, 1.0)'),
           ('三角座星系', 'M 33', '(1.0, 0.7, 0.9, 1.0)')]
    write_script('probe_3gal.se', 'galaxy_only', wps, lines,
                 extras=['Set GalaxyMagnLimit -2', 'Set DSOBrightness 1.5'])

def probe_transition():
    # moon -> mars transition sample
    transition('probe_tr_moon_mars.se', 'moon', 'Moon', 'Earth', 1737,
               dir_to('earth', 'mars'), wp1('火星', 'Mars'), T=4.0, end_r_mult=60,
               extra_wp=[('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)')])

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'probe':
    probe_earth_moon(); probe_3gal(); probe_transition()

def goto_transition(fn, akey, body, parent, bname, bparent, wp_b, labels='planet',
                    spline_T=1.5, center_T=2.5, goto_T=5.0, dist_rad=2500, extras=None, extra_wp=None):
    sh, p_end, aim_end = end_pose(akey)
    up = sh.n if hasattr(sh, 'n') else np.array([0., 0, 1])
    def pos_fn(t):
        return p_end * math.exp(0.10 * t)
    def aim_fn(t, p):
        return aim_end
    lines = spline_lines(fn.replace('.se', ''), body, parent, pos_fn, aim_fn, up, spline_T)
    lines += [f'Select "{bname}"', f'Center {{ Time {center_T} }}', f'Wait {center_T + 0.3}',
              f'Goto {{ Time {goto_T} AccelTime {goto_T*0.3:.1f} DriftTime {goto_T*0.5:.1f} DecelTime {goto_T*0.2:.1f} DistRad {dist_rad} Center true }}',
              f'Wait {goto_T + 0.3}']
    wps = list(extra_wp or []) + wp_b
    dur = spline_T + center_T + 0.3 + goto_T + 0.3
    write_script(fn, labels, wps, lines, extras)
    return dur

def probe2():
    goto_transition('probe2_tr_mars.se', 'moon', 'Moon', 'Earth', 'Mars', 'Mars',
                    wp1('火星', 'Mars'), dist_rad=2500,
                    extra_wp=[('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'), ('月球', 'Moon', '(0.9,0.9,0.9,1.0)')])
    goto_transition('probe2_tr_uranus.se', 'saturn', 'Saturn', 'Sol', 'Uranus', 'Uranus',
                    wp1('天王星', 'Uranus'), dist_rad=1200,
                    extra_wp=[('土星', 'Saturn', '(0.9,0.8,0.6,1.0)')])
    # moon pullback earth+moon same frame
    sh, p_end, aim_end = end_pose('moon')
    def pos_fn(t):
        tt = min(max(t, 0), 7.0)
        return p_end * math.exp(math.log(350/40) * (tt/7.0) ** 1.1) if t >= 0 else p_end * math.exp(0.06*t)
    def aim_fn(t, p):
        if t < 0: return aim_end
        f = smooth(t/2.5)
        return norm(aim_end*(1-f) + (-norm(p))*f)
    lines = spline_lines('probe2_moon_pb', 'Moon', 'Earth', pos_fn, aim_fn, sh.n, 7.0)
    write_script('probe2_moon_pb.se', 'planet',
                 [('地球','Earth','(0.6,0.9,1.0,1.0)'),('月球','Moon','(0.9,0.9,0.9,1.0)')], lines)
    # 3gal v2
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    cands = [('a_mwdir_r15', mwdir, 15), ('b_mwdir_r25', mwdir, 25),
             ('c_perp_r25', norm(np.cross(mwdir, [0,0,1.0])), 25),
             ('d_up_r25', norm([0.1,0.2,1.0]), 25)]
    lines = []
    for name, d, r in cands:
        def make(d=d, r=r):
            return (lambda t: r*math.exp(0.02*max(t,0))*d*MWR), (lambda t,p: -d)
        pf, af = make()
        lines += spline_lines('probe3b_'+name, 'Milky Way', 'Milky Way', pf, af,
                              norm(np.cross(d,[0,1.0,0])), 5.0, preroll=2.0)
    wps = [('银河系','Milky Way','(0.6,0.9,1.0,1.0)'),('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),
           ('大麦哲伦云','LMC','(0.7,1.0,0.7,1.0)'),('小麦哲伦云','SMC','(0.7,1.0,0.7,1.0)')]
    write_script('probe2_3gal.se', 'galaxy_only', wps, lines,
                 extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 0.8','Set PointOverbright 0.7'])

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'probe2':
    probe2()

# ---------- v3 full ----------
def goto_tr(fn, akey, body, parent, bname, wp_b, labels='none', spline_T=1.0, center_T=2.2,
            goto_T=4.5, dist_rad=3000, extras=None, extra_wp=None, start=None, mid_lines=None):
    if start is None:
        sh, p_end, aim_end = end_pose(akey)
        up = sh.n if hasattr(sh, 'n') else np.array([0., 0, 1])
    else:
        p_end, aim_end, up = start
    def pos_fn(t):
        return p_end * math.exp(0.10 * t)
    def aim_fn(t, p):
        return aim_end
    lines = spline_lines(fn.replace('.se', ''), body, parent, pos_fn, aim_fn, up, spline_T)
    if mid_lines: lines += mid_lines
    lines += [f'Select "{bname}"', f'Center {{ Time {center_T} }}', f'Wait {center_T + 0.3}',
              f'Goto {{ Time {goto_T} AccelTime {goto_T*0.3:.1f} DriftTime {goto_T*0.5:.1f} DecelTime {goto_T*0.2:.1f} DistRad {dist_rad} Center true }}',
              f'Wait {goto_T + 0.3}']
    dur = spline_T + center_T + 0.3 + goto_T + 0.3
    write_script(fn, labels, list(extra_wp or []) + wp_b, lines, extras)
    return round(dur, 2)

def earth_moon_mars():
    sh, p_end, aim_end = end_pose('earth')
    def pos_fn(t):
        return p_end * math.exp(0.08 * t)
    def aim_fn(t, p):
        return aim_end
    lines = spline_lines('earth_moon_mars', 'Earth', 'Sol', pos_fn, aim_fn, sh.n, 1.5)
    lines += [
        'Select "Moon"', 'Center { Time 2.5 }', 'Wait 2.8',
        'Goto { Time 8 AccelTime 2.4 DriftTime 4 DecelTime 1.6 DistRad 7 Center true }', 'Wait 8.3',
        'Orbit { AngularSpeed 25.7 FadeTime 2 Func "Cubic" }', 'Wait 7',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        'Select "Earth"',
        'Goto { Time 7 AccelTime 2.1 DriftTime 3.5 DecelTime 1.4 DistRad 45 Center true }', 'Wait 7.3',
        'Orbit { AngularSpeed 16.7 FadeTime 2 Func "Cubic" }', 'Wait 9',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        'Select "Mars"', 'Center { Time 2.5 }', 'Wait 2.8',
        'Goto { Time 4.5 AccelTime 1.4 DriftTime 2.2 DecelTime 0.9 DistRad 4000 Center true }', 'Wait 4.8',
    ]
    wps = [('地球','Earth','(0.6,0.9,1.0,1.0)'),('月球','Moon','(0.9,0.9,0.9,1.0)'),
           ('火星','Mars','(1.0,0.6,0.4,1.0)')]
    write_script('earth_moon_mars.se', 'planet', wps, lines)
    return 45.8

def jupiter_end():
    s = norm(np.array([-0.4133, 0.8789, 0.2382]))
    u = norm(np.cross(s, [0, 0, 1.0])); w = np.cross(u, s)
    x = 1.0
    r = 7.8 * math.exp(math.log(77.0/7.8) * x**2)
    phi = 180.0 + 38.0 * (1 - math.exp(-2.2*x)) / (1 - math.exp(-2.2))
    ph = math.radians(phi)
    p = (r * (math.cos(ph)*s + math.sin(ph)*u) + 3.0*w) * 69911.0
    # velocity dir numeric
    def dep(xx):
        rr = 7.8 * math.exp(math.log(77.0/7.8) * xx**2)
        pp = 180.0 + 38.0 * (1 - math.exp(-2.2*xx)) / (1 - math.exp(-2.2))
        ph2 = math.radians(pp)
        return rr * (math.cos(ph2)*s + math.sin(ph2)*u) + 3.0*xx*xx*w
    v = norm(dep(1.0) - dep(0.99))
    n = norm(np.cross(s, u))
    return p, v, n

def galcenter_mw():
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    sh, p_end, aim_end = end_pose('galcenter')
    T = 8.0
    def pos_fn(t):
        tt = min(max(t, 0), T)
        r = 0.03 * (1.1/0.03) ** ((tt/T) ** 1.1)
        return r * mwdir * MWR if t >= 0 else 0.03 * math.exp(0.06*t) * mwdir * MWR
    def aim_fn(t, p):
        if t < 0: return aim_end
        f = smooth(t/3.0)
        return norm(aim_end*(1-f) + (-mwdir)*f)
    lines = spline_lines('tr_galcenter_mw', 'Milky Way', 'Milky Way', pos_fn, aim_fn,
                         norm(np.cross(mwdir, [0,1.0,0])), T)
    write_script('tr_galcenter_mw.se', 'mw',
                 [('太阳系','Sol','(0.6,0.9,1.0,1.0)'),('银河系','Milky Way','(0.6,0.9,1.0,1.0)')], lines)
    return T

def three_galaxies_new():
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    perp = norm(np.cross(mwdir, [0, 0, 1.0]))
    T = 14.0
    up_hint = norm(np.cross(perp, [0, 1.0, 0]))
    def dir_at(t):
        f = smooth(min(max(t, 0), T) / T)
        return norm(mwdir*(1-f) + perp*f)
    def pos_fn(t):
        tt = min(max(t, 0), T)
        r = 2.6 * (20.0/2.6) ** ((tt/T) ** 1.1)
        return r * dir_at(t) * MWR if t >= 0 else 2.6*math.exp(0.05*t)*mwdir*MWR
    def aim_fn(t, p):
        d = dir_at(t)
        # tilt aim up toward Andromeda as pullback proceeds
        f = smooth(min(max(t,0),T)/T)
        up2 = norm(up_hint - d*np.dot(up_hint, d))
        return norm(-d + 0.16*f*up2)
    lines = spline_lines('three_galaxies_new', 'Milky Way', 'Milky Way', pos_fn, aim_fn, up_hint, T)
    lines += ['Select "M 31"', 'Center { Time 2.5 }', 'Wait 2.8',
              'Goto { Time 5 AccelTime 1.5 DriftTime 2.5 DecelTime 1 DistRad 22.7 Center true }', 'Wait 5.3']
    wps = [('银河系','Milky Way','(0.6,0.9,1.0,1.0)'),('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),
           ('大麦哲伦云','LMC','(0.7,1.0,0.7,1.0)'),('小麦哲伦云','SMC','(0.7,1.0,0.7,1.0)')]
    write_script('three_galaxies_new.se', 'galaxy_only', wps, lines,
                 extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 1.3','Set PointOverbright 1.0'])
    return T + 8.1

def local_group_new():
    sh, p_end, aim_end = end_pose('andromeda')
    d = norm(p_end); T = 11.6
    def pos_fn(t):
        if t < 0: return p_end * math.exp(0.06*t)
        tt = min(t, T)
        return p_end * math.exp(math.log(2.2) * (tt/T) ** 1.1)
    def aim_fn(t, p):
        if t < 0: return aim_end
        f = smooth(t/3.5)
        return norm(aim_end*(1-f) + (-d)*f)
    lines = spline_lines('local_group_new', 'M 31', 'Milky Way', pos_fn, aim_fn, sh.n, T)
    write_script('local_group_new.se', 'galaxy_only',
                 [('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),('银河系','Milky Way','(0.6,0.9,1.0,1.0)')],
                 lines, extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 1.3'])
    # end pose for next transition
    pT = p_end * 2.2
    return T, (pT, -d, sh.n)

def universe_single():
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    perp = norm(np.cross(mwdir, [0, 0, 1.0]))
    T = 38.0
    def pos_fn(t):
        if t < 0: return 30*math.exp(0.05*t)*mwdir*MWR
        tt = min(t, T)
        r = 30.0 * (160000.0/30.0) ** ((tt/T) ** 1.12)
        return r * mwdir * MWR
    def aim_fn(t, p):
        # theta 0=look back at MW, pi=forward; rotate fwd t2-7, back t30-36
        if t < 2: th = 0.0
        elif t < 7: th = math.pi * smooth((t-2)/5)
        elif t < 30: th = math.pi
        elif t < 36: th = math.pi * (1 - smooth((t-30)/6))
        else: th = 0.0
        return norm(-mwdir*math.cos(th) + perp*math.sin(th))
    lines = spline_lines('universe_single', 'Milky Way', 'Milky Way', pos_fn, aim_fn,
                         norm(np.cross(mwdir, [0,1.0,0])), T)
    write_script('universe_single.se', 'none', [], lines,
                 extras=['Set GalaxyMagnLimit 9','Set DSOBrightness 1.5','Set PointOverbright 1.5'])
    return T

def build_v3():
    rec = []  # label, script, dur
    rec.append(('earth_moon_mars', 'earth_moon_mars.se', earth_moon_mars()))
    rec.append(('tr_mars_jup', 'tr_mars_jup.se', goto_tr('tr_mars_jup.se', 'mars', 'Mars', 'Sol',
                'Jupiter', wp1('木星','Jupiter'), dist_rad=2500, extra_wp=wp1('火星','Mars'))))
    jp, jv, jn = jupiter_end()
    rec.append(('tr_jup_sat', 'tr_jup_sat.se', goto_tr('tr_jup_sat.se', 'jupiter_cruise', 'Jupiter', 'Sol',
                'Saturn', wp1('土星','Saturn'), dist_rad=3000, extra_wp=wp1('木星','Jupiter'),
                start=(jp, jv, jn))))
    rec.append(('tr_sat_ura', 'tr_sat_ura.se', goto_tr('tr_sat_ura.se', 'saturn', 'Saturn', 'Sol',
                'Uranus', wp1('天王星','Uranus'), dist_rad=3000, extra_wp=wp1('土星','Saturn'))))
    rec.append(('tr_ura_nep', 'tr_ura_nep.se', goto_tr('tr_ura_nep.se', 'uranus', 'Uranus', 'Sol',
                'Neptune', wp1('海王星','Neptune'), dist_rad=3000, extra_wp=wp1('天王星','Uranus'))))
    rec.append(('tr_nep_plu', 'tr_nep_plu.se', goto_tr('tr_nep_plu.se', 'neptune', 'Neptune', 'Sol',
                'Pluto', wp1('冥王星','Pluto'), dist_rad=3000, extra_wp=wp1('海王星','Neptune'))))
    rec.append(('tr_plu_solar', 'tr_plu_solar.se', goto_tr('tr_plu_solar.se', 'pluto', 'Pluto', 'Sol',
                'Earth', wp1('地球','Earth'), dist_rad=60000, extra_wp=wp1('冥王星','Pluto'))))
    rec.append(('tr_solar_proxima', 'tr_solar_proxima.se', goto_tr('tr_solar_proxima.se', 'solar', 'Earth', 'Sol',
                'Proxima', wp1('比邻星','Proxima'), labels='solar', goto_T=5.5, dist_rad=2000000,
                extra_wp=WP_SUN_EARTH, mid_lines=['Hide Orbits'])))
    neb = [('proxima','Proxima','Milky Way','orion','M 42','猎户座大星云',112),
           ('orion','M 42','Milky Way','horsehead','Horsehead Nebula','马头星云',60),
           ('horsehead','Horsehead Nebula','Milky Way','lagoon','M 8','礁湖星云',80),
           ('lagoon','M 8','Milky Way','eagle','M 16','鹰状星云',80),
           ('eagle','M 16','Milky Way','omega','NGC 5139','欧米伽星团',100),
           ('omega','NGC 5139','Milky Way','galcenter','Milky Way Central Black Hole','银河系中心',120)]
    for akey, abody, apar, bkey, bname, bcn, dr in neb:
        fn = f'tr_{akey}_{bkey}.se'
        rec.append((f'tr_{akey}_{bkey}', fn, goto_tr(fn, akey, abody, apar, bname, wp1(bcn, bname),
                    labels='nebula_only', spline_T=1.0, center_T=1.8, goto_T=3.5, dist_rad=dr,
                    extras=g.DSO)))
    rec.append(('tr_galcenter_mw', 'tr_galcenter_mw.se', galcenter_mw()))
    rec.append(('three_galaxies_new', 'three_galaxies_new.se', three_galaxies_new()))
    lg_dur, lg_end = local_group_new()
    rec.append(('local_group_new', 'local_group_new.se', lg_dur))
    rec.append(('tr_local_m87', 'tr_local_m87.se', goto_tr('tr_local_m87.se', 'local_group', 'M 31', 'Milky Way',
                'M 87', wp1('M87星系','M 87'), labels='galaxy_only', dist_rad=883,
                extras=g.DSO, start=lg_end, extra_wp=wp1('仙女座星系','M 31'))))
    rec.append(('tr_m87_universe', 'tr_m87_universe.se', goto_tr('tr_m87_universe.se', 'm87', 'M 87', 'Milky Way',
                'Milky Way', wp1('银河系','Milky Way'), labels='galaxy_only', dist_rad=30,
                extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 1.3'], extra_wp=wp1('M87星系','M 87'))))
    rec.append(('universe_single', 'universe_single.se', universe_single()))
    json.dump(rec, open(f'{OUT}/record_list.json', 'w'), ensure_ascii=False, indent=1)
    for r in rec: print(r)
    print('record total dur', sum(r[2] for r in rec))
    return rec

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'build':
    build_v3()

def earth_moon_mars_v2():
    sh, p_end, aim_end = end_pose('earth')
    def pos_fn(t):
        return p_end * math.exp(0.08 * t)
    def aim_fn(t, p):
        return aim_end
    lines = spline_lines('earth_moon_mars', 'Earth', 'Sol', pos_fn, aim_fn, sh.n, 1.0)
    lines += [
        'Select "Moon"', 'Center { Time 1.8 }', 'Wait 2.1',
        'Goto { Time 8 AccelTime 2.4 DriftTime 4 DecelTime 1.6 DistRad 7 Center true }', 'Wait 8.3',
        'Orbit { AngularSpeed 25.7 FadeTime 2 Func "Cubic" }', 'Wait 7',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        # pull back from far side of Moon: Earth beyond Moon enters frame, both discs
        'Goto { Time 7 AccelTime 2.1 DriftTime 3.5 DecelTime 1.4 DistRad 110 Center true }', 'Wait 7.3',
        'Orbit { AngularSpeed 9 FadeTime 2 Func "Cubic" }', 'Wait 6',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        'Select "Mars"', 'Center { Time 2.2 }', 'Wait 2.5',
        'Goto { Time 4.5 AccelTime 1.4 DriftTime 2.2 DecelTime 0.9 DistRad 4000 Center true }', 'Wait 4.8',
    ]
    wps = [('地球','Earth','(0.6,0.9,1.0,1.0)'),('月球','Moon','(0.9,0.9,0.9,1.0)'),
           ('火星','Mars','(1.0,0.6,0.4,1.0)')]
    write_script('earth_moon_mars.se', 'planet', wps, lines)
    return 41.6

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'em2':
    print(earth_moon_mars_v2())

def fix_round():
    # three galaxies dimmer
    MWR = 50000 * LY
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    perp = norm(np.cross(mwdir, [0, 0, 1.0])); T = 14.0
    up_hint = norm(np.cross(perp, [0, 1.0, 0]))
    def dir_at(t):
        f = smooth(min(max(t, 0), T) / T); return norm(mwdir*(1-f) + perp*f)
    def pos_fn(t):
        tt = min(max(t, 0), T); r = 2.6 * (20.0/2.6) ** ((tt/T) ** 1.1)
        return r * dir_at(t) * MWR if t >= 0 else 2.6*math.exp(0.05*t)*mwdir*MWR
    def aim_fn(t, p):
        d = dir_at(t); f = smooth(min(max(t,0),T)/T)
        up2 = norm(up_hint - d*np.dot(up_hint, d)); return norm(-d + 0.16*f*up2)
    lines = spline_lines('three_galaxies_new', 'Milky Way', 'Milky Way', pos_fn, aim_fn, up_hint, T)
    lines += ['Select "M 31"', 'Center { Time 2.5 }', 'Wait 2.8',
              'Goto { Time 5 AccelTime 1.5 DriftTime 2.5 DecelTime 1 DistRad 22.7 Center true }', 'Wait 5.3']
    wps = [('银河系','Milky Way','(0.6,0.9,1.0,1.0)'),('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),
           ('大麦哲伦云','LMC','(0.7,1.0,0.7,1.0)'),('小麦哲伦云','SMC','(0.7,1.0,0.7,1.0)')]
    write_script('three_galaxies_new.se', 'galaxy_only', wps, lines,
                 extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 0.8','Set PointOverbright 0.7'])
    # local group dimmer
    sh, p_end, aim_end = end_pose('andromeda'); d = norm(p_end); T2 = 11.6
    def pos2(t):
        if t < 0: return p_end * math.exp(0.06*t)
        return p_end * math.exp(math.log(2.2) * (min(t,T2)/T2) ** 1.1)
    def aim2(t, p):
        if t < 0: return aim_end
        f = smooth(t/3.5); return norm(aim_end*(1-f) + (-d)*f)
    lines = spline_lines('local_group_new', 'M 31', 'Milky Way', pos2, aim2, sh.n, T2)
    write_script('local_group_new.se', 'galaxy_only',
                 [('仙女座星系','M 31','(1.0,0.8,0.5,1.0)'),('银河系','Milky Way','(0.6,0.9,1.0,1.0)')],
                 lines, extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 0.8','Set PointOverbright 0.7'])
    # universe start r300 dimmer
    perp2 = norm(np.cross(mwdir, [0, 0, 1.0])); T3 = 38.0
    def pos3(t):
        if t < 0: return 300*math.exp(0.05*t)*mwdir*MWR
        r = 300.0 * (160000.0/300.0) ** ((min(t,T3)/T3) ** 1.12)
        return r * mwdir * MWR
    def aim3(t, p):
        if t < 2: th = 0.0
        elif t < 7: th = math.pi * smooth((t-2)/5)
        elif t < 30: th = math.pi
        elif t < 36: th = math.pi * (1 - smooth((t-30)/6))
        else: th = 0.0
        return norm(-mwdir*math.cos(th) + perp2*math.sin(th))
    lines = spline_lines('universe_single', 'Milky Way', 'Milky Way', pos3, aim3,
                         norm(np.cross(mwdir, [0,1.0,0])), T3)
    write_script('universe_single.se', 'none', [], lines,
                 extras=['Set GalaxyMagnLimit 9','Set DSOBrightness 0.9','Set PointOverbright 1.0'])
    # tr_m87_universe DistRad300 dimmer
    goto_tr('tr_m87_universe.se', 'm87', 'M 87', 'Milky Way', 'Milky Way', wp1('银河系','Milky Way'),
            labels='galaxy_only', dist_rad=300,
            extras=['Set GalaxyMagnLimit -5','Set DSOBrightness 0.8','Set PointOverbright 0.7'],
            extra_wp=wp1('M87星系','M 87'))
    # earth moon closer same-frame orbit
    sh, p_end, aim_end = end_pose('earth')
    lines = spline_lines('earth_moon_mars', 'Earth', 'Sol',
                         lambda t: p_end*math.exp(0.08*t), lambda t,p: aim_end, sh.n, 1.0)
    lines += ['Select "Moon"', 'Center { Time 1.8 }', 'Wait 2.1',
        'Goto { Time 8 AccelTime 2.4 DriftTime 4 DecelTime 1.6 DistRad 7 Center true }', 'Wait 8.3',
        'Orbit { AngularSpeed 25.7 FadeTime 2 Func "Cubic" }', 'Wait 7',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        'Goto { Time 6 AccelTime 1.8 DriftTime 3 DecelTime 1.2 DistRad 60 Center true }', 'Wait 6.3',
        'Orbit { AngularSpeed 9 FadeTime 2 Func "Cubic" }', 'Wait 10',
        'StopOrbit { FadeTime 1 Func "Cubic" }', 'Wait 1.3',
        'Select "Mars"', 'Center { Time 2.2 }', 'Wait 2.5',
        'Goto { Time 4.5 AccelTime 1.4 DriftTime 2.2 DecelTime 0.9 DistRad 4000 Center true }', 'Wait 4.8']
    write_script('earth_moon_mars.se', 'planet',
                 [('地球','Earth','(0.6,0.9,1.0,1.0)'),('月球','Moon','(0.9,0.9,0.9,1.0)'),
                  ('火星','Mars','(1.0,0.6,0.4,1.0)')], lines)
    print('fix durations: three22.1 local11.6 universe38 tr_m87 8.3 earth_moon45.6')

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'fix':
    fix_round()
