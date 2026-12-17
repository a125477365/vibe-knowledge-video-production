import math, json, os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g
import gen_v6 as v6
from gen_full_v3 import spline_lines

BASE = '.'
OUT = f'{BASE}/se_v7'; os.makedirs(OUT, exist_ok=True)
PC, AU, LY, C = g.PC, g.AU, g.LY, g.C
S = g.S; norm = g.norm; smooth = g.smooth
ARB = v6.ARB
frame, hermite_val, Unit, lerp_dir = v6.frame, v6.hermite_val, v6.Unit, v6.lerp_dir
RAU, PRAD, PSIGN = v6.RAU, v6.PRAD, v6.PSIGN
helio = v6.helio

# ---------- profiles ----------
def trap_frac(x, ramp=0.15):
    # integral of trapezoidal velocity: peak 1/(1-ramp), smooth ends via
    # cosine ramps. Used for aim turns (peak angular rate control).
    x = min(max(x, 0.0), 1.0); r = ramp; P = 1.0 / (1.0 - r)
    def vel(u):
        if u < r: return P * 0.5 * (1 - math.cos(math.pi * u / r))
        if u > 1 - r: return P * 0.5 * (1 + math.cos(math.pi * (u - (1 - r)) / r))
        return P
    n = 200; xs = np.linspace(0, x, n + 1)
    return float(np.trapz([vel(u) for u in xs], xs)) if x > 0 else 0.0

_TRAP = {}
def trap_frac_fast(x, ramp=0.15):
    if ramp not in _TRAP:
        xs = np.linspace(0, 1, 2001)
        _TRAP[ramp] = (xs, np.array([trap_frac(u, ramp) for u in xs]))
    xs, ys = _TRAP[ramp]
    return float(np.interp(min(max(x, 0), 1), xs, ys))

def cruise_frac2(x, m0, m1):
    # speed shape: smoothstep m0->P (0..0.3), plateau, ->m1 (0.7..1);
    # P solved for integral 1. Peak ~1.4-1.8x avg (v6 sin^8 peaked 3.5x
    # and dipped to 0.13x when m0>1: perceived stop, audit point 4).
    key = (round(m0, 10), round(m1, 10))
    if key not in _CRUISE_CACHE:
        xs = np.linspace(0, 1, 1001)
        up = np.array([smooth(u / 0.3) for u in xs])
        dn = np.array([smooth((u - 0.7) / 0.3) for u in xs])
        # w = m0*(1-up) + P*up*(1-dn) + m1*dn ; solve integral=1 for P
        base = m0 * (1 - up) + m1 * dn
        coef = up * (1 - dn)
        P = (1 - np.trapz(base, xs)) / np.trapz(coef, xs)
        w = base + P * coef
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(xs))])
        _CRUISE_CACHE[key] = (xs, cum / cum[-1], P, w.min(), w.max())
    xs, cum, P, wmin, wmax = _CRUISE_CACHE[key]
    return float(np.interp(x, xs, cum))
_CRUISE_CACHE = {}

def cruise_frac_adaptive(x, m0, m1, ramp=0.12):
    key = ('ad', round(m0, 10), round(m1, 10), ramp)
    if key not in _CRUISE_CACHE:
        xs = np.linspace(0, 1, 1001)
        up = np.array([smooth(u / ramp) for u in xs])
        dn = np.array([smooth((u - (1 - ramp)) / ramp) for u in xs])
        base = m0 * (1 - up) + m1 * dn
        coef = up * (1 - dn)
        P = (1 - np.trapz(base, xs)) / np.trapz(coef, xs)
        w = base + P * coef
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(xs))])
        _CRUISE_CACHE[key] = (xs, cum / cum[-1], P, w.min(), w.max())
    xs, cum, P, wmin, wmax = _CRUISE_CACHE[key]
    return float(np.interp(min(max(x, 0), 1), xs, cum))

def bezier_path2(A, B, dirA, dirB, v0, v1, T):
    D = np.linalg.norm(B - A)
    C1, C2 = A + dirA * 0.25 * D, B - dirB * 0.25 * D
    pts = np.array([(1-x)**3*A + 3*(1-x)**2*x*C1 + 3*(1-x)*x*x*C2 + x**3*B
                    for x in np.linspace(0, 1, 201)])
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    L = cum[-1]; m0, m1 = v0 * T / L, v1 * T / L
    def pos(t):
        x = t / T
        frac = cruise_frac2(x, m0, m1) if 0 <= x <= 1 else (x * m0 if x < 0 else 1 + (x - 1) * m1)
        d = frac * L
        if d < 0: return pts[0] + norm(pts[1] - pts[0]) * d
        if d > L: return pts[-1] + norm(pts[-1] - pts[-2]) * (d - L)
        i = min(max(int(np.searchsorted(cum, d)), 1), 200)
        seg = cum[i] - cum[i-1] or 1
        return pts[i-1] + (pts[i] - pts[i-1]) * ((d - cum[i-1]) / seg)
    return pos, L, m0, m1

_QUINTIC = {}
def hermite_h(x, m0, m1):
    # quintic h: h(0)=0,h(1)=1,h'(0)=m0,h'(1)=m1,h''(0)=h''(1)=0.
    # Cubic hermite accelerated too abruptly at segment starts
    # (HUD speed jump at proxima->orion boundary, v7 audit).
    key = (round(m0, 10), round(m1, 10))
    if key not in _QUINTIC:
        A = np.array([[1,1,1],[3,4,5],[6,12,20]], float)
        _QUINTIC[key] = np.linalg.solve(A, np.array([1-m0, m1-m0, 0.0]))
    c3, c4, c5 = _QUINTIC[key]
    x = min(max(x, 0.0), 1.0)
    return m0*x + c3*x**3 + c4*x**4 + c5*x**5

# ---------- planet geometry: 800R log approach entry ----------
TAPP, TARC, TCR = 18.0, 15.0, 24.0
ENTRY_R = 800.0
def planet_geom7(key):
    s, u, n = frame(S[key], PSIGN[key]); R = PRAD[key]
    phi0, phi1 = math.radians(45), math.radians(155)
    def arc_pos(phi):
        return 4.6 * R * (math.cos(phi) * s + math.sin(phi) * u)
    Pe, Px = arc_pos(phi0), arc_pos(phi1)
    te = norm(-math.sin(phi0) * s + math.cos(phi0) * u)
    tx = norm(-math.sin(phi1) * s + math.cos(phi1) * u)
    def arc_at(x):
        xe = x - 0.08 * math.sin(2 * math.pi * x) / (2 * math.pi)
        return arc_pos(phi0 + (phi1 - phi0) * min(max(xe, 0), 1))
    v_in = np.linalg.norm(arc_at(0.01) - arc_at(0.0)) / (0.01 * TARC)
    v_out = np.linalg.norm(arc_at(1.0) - arc_at(0.99)) / (0.01 * TARC)
    # approach: remaining d(t) = (D0+a)exp(-ln((D0+a)/a) h(x)) - a,
    # D0 = ENTRY_R*R - |Pe| approx along tangent; a = 4.6R.
    D0 = ENTRY_R * R; a = 4.6 * R
    lnr = math.log((D0 + a) / a)
    m1h = v_in * TAPP / (a * lnr)          # end speed = arc entry speed
    m0h = 1.3
    v_app0 = (D0 + a) * lnr * m0h / TAPP   # entry speed (cruise must match)
    entry = Pe - te * D0
    return dict(s=s, u=u, n=n, R=R, Pe=Pe, Px=Px, te=te, tx=tx, arc_at=arc_at,
                v_in=v_in, v_out=v_out, entry=entry, v_app0=v_app0,
                D0=D0, a=a, lnr=lnr, m0h=m0h, m1h=m1h, H=helio(key))

def approach_pos(gm, t):
    x = t / TAPP
    if x < 0:  # preroll extrapolation along tangent at entry speed
        return gm['entry'] - gm['te'] * (-t * gm['v_app0'])
    h = hermite_h(x, gm['m0h'], gm['m1h'])
    d = (gm['D0'] + gm['a']) * math.exp(-gm['lnr'] * h) - gm['a']
    return gm['Pe'] - gm['te'] * max(d, 0.0)

def cruise_aim(t, Tcr, a0, next_center_fn, pos_world_fn, t_turn=16.0):
    # Camera rotates at capped rate from cruise-start aim (lookback
    # direction) to next target; planet drifts/shrinks out of frame as
    # ship accelerates. Dynamic lookback aim would whip >100deg/s when
    # cruise acceleration covers >> planet distance in the first second
    # (v7 numeric audit). Turn >=15s, trap profile peak 1.18x mean.
    if t < t_turn:
        a1 = norm(next_center_fn() - pos_world_fn(t_turn))
        return lerp_dir(a0, a1, trap_frac_fast(t / t_turn))
    return norm(next_center_fn() - pos_world_fn(t))

def earth_unit7(mars_g, wps):
    # 1) arc beside Earth sunlit -> backlit-oblique (Earth behind, Sun in
    # frame), NOT flying at the Sun; 2) cruise to Mars 800R entry with
    # slow midpoint turn to Mars point.
    Tarc_e, Tcr_e = 15.0, 27.0; T = Tarc_e + Tcr_e
    s, u, n = frame(S['earth'], 1); R = PRAD['earth']
    phi0, phi1 = math.radians(30), math.radians(155)
    def arc_pos(x):
        phi = phi0 + (phi1 - phi0) * (x - 0.08 * math.sin(2*math.pi*x)/(2*math.pi))
        r = (3.2 + 1.4 * smooth(x)) * R
        return r * (math.cos(phi) * s + math.sin(phi) * u)
    Px = arc_pos(1.0)
    tx = norm(arc_pos(1.0) - arc_pos(0.99))
    v_out = np.linalg.norm(arc_pos(1.0) - arc_pos(0.99)) / (0.01 * Tarc_e)
    H = helio('earth'); A = H + Px; B = mars_g['H'] + mars_g['entry']
    cruise, L, m0, m1 = bezier_path2(A, B, tx, mars_g['te'], v_out,
                                     mars_g['v_app0'], Tcr_e)
    def pos(t):
        if t < Tarc_e:
            return arc_pos(min(max(t / Tarc_e, 0.0), 1.0)) if t >= 0 else \
                arc_pos(0.0) - norm(arc_pos(0.01) - arc_pos(0.0)) * (-t * v_out)
        return cruise(t - Tarc_e) - H
    def aim(t, p):
        if t < Tarc_e:
            return -p / np.linalg.norm(p)
        tc = t - Tarc_e
        return cruise_aim(tc, Tcr_e, -Px / np.linalg.norm(Px),
                          lambda: mars_g['H'],
                          lambda tt: cruise(tt), t_turn=20.0)
    def state(t):
        if t < Tarc_e: return '绕地球·背阳侧'
        tc = t - Tarc_e
        return '回望离开·缓慢转向火星' if tc < 20 else '跟踪火星光点'
    un = Unit('earth', 'Earth', 'Sol', T, pos, aim, n, 'planet', wps,
              '地球', (0.0, 0.52 * AU / LY), state, 'solar')
    un.world = lambda t: H + pos(t)
    un.hud = lambda t: ('地球', np.linalg.norm(pos(t))) if t < Tarc_e + 12 else \
        ('火星', np.linalg.norm(mars_g['H'] - (H + pos(t))))
    un.camera = lambda t: '对准地球中心' if t < Tarc_e else \
        ('回望地球·缓慢转向火星' if t < Tarc_e + 20 else '对准火星光点')
    un.cruise_m = (m0, m1, L)
    return un

def planet_unit7(key, body, cn, gm, nxt, wps, prev_cn):
    T = TAPP + TARC + TCR; R = gm['R']
    A = gm['H'] + gm['Px']; B = nxt['entry_h']
    cruise, L, m0, m1 = bezier_path2(A, B, gm['tx'], nxt['te'],
                                     gm['v_out'], nxt['v_end'], TCR)
    def pos(t):
        if t < TAPP: return approach_pos(gm, t)
        if t < TAPP + TARC: return gm['arc_at']((t - TAPP) / TARC)
        return cruise(t - TAPP - TARC) - gm['H']
    def aim(t, p):
        if t < TAPP + TARC:
            return -p / np.linalg.norm(p)   # pure centre, NO sun blend
        tc = t - TAPP - TARC
        return cruise_aim(tc, TCR, -gm['Px'] / np.linalg.norm(gm['Px']),
                          lambda: nxt['H'],
                          lambda tt: cruise(tt), t_turn=19.0)
    def state(t):
        if t < TAPP: return '减速接近'
        if t < TAPP + TARC: return '切线绕行'
        tc = t - TAPP - TARC
        return ('回望离开·缓慢转向' + nxt['cn'] if tc < 19
                else '跟踪' + nxt['cn'] + '光点')
    un = Unit(key, body, 'Sol', T, pos, aim, gm['n'], 'planet', wps, cn,
              (0, 0), state, 'solar')
    un.world = lambda t: gm['H'] + pos(t)
    un.hud = lambda t: (cn, np.linalg.norm(pos(t))) if t < TAPP + TARC + 11 else \
        (nxt['cn'], np.linalg.norm(nxt['H'] - (gm['H'] + pos(t))))
    un.camera = lambda t: f'对准{cn}中心' if t < TAPP + TARC else \
        (f'回望{cn}·缓慢转向{nxt["cn"]}' if t < TAPP + TARC + 19
         else f'对准{nxt["cn"]}光点')
    un.cruise_m = (m0, m1, L)
    return un

def recede_h_unit(key, body, parent, r0_km, r1_km, T, target_cn, labels,
                  wps, nav, dir_fn, m0h, m1h, state_name='远离回望'):
    # log-radius with hermite h; dir_fn(x)->unit direction (may rotate)
    lnr = math.log(r1_km / r0_km)
    def pos(t):
        x = t / T
        if x < 0:
            return r0_km * math.exp(lnr * m0h * x) * dir_fn(0.0)
        h = hermite_h(x, m0h, m1h) if x <= 1 else 1 + m1h * (x - 1)
        return r0_km * math.exp(lnr * h) * dir_fn(min(x, 1.0))
    def aim(t, p):
        return -p / np.linalg.norm(p)
    n = norm(np.cross(dir_fn(0.0), [0, 0, 1.0]))
    if np.linalg.norm(n) < 0.1: n = np.array([0., 1, 0])
    un = Unit(key, body, parent, T, pos, aim, n, labels, wps, target_cn,
              (0, 0), lambda t: state_name, nav)
    un.v0 = r0_km * lnr * m0h / T
    un.vend = r1_km * lnr * m1h / T
    un.r_of_t = lambda t: np.linalg.norm(pos(t))
    return un

def flyby_unit7(key, body, Rvis_km, off_mult, Tcr, Tfly, D_cruise_km,
                v_start_km_s, target_cn, labels, wps, nav, prev_cn, next_cn,
                earth_ly, prev_aim=None):
    # cruise: log-remaining profile to flyby entry, aim lookback prev ->
    # 15s turn -> track target point growing; flyby sinh, slowest closest.
    a = ARB; b = norm(np.cross(a, [0, 0, 1.0])); n = norm(np.cross(a, b))
    off = off_mult * Rvis_km; L = 3.0 * off; k = 2.2; T = Tcr + Tfly
    v_fly = 2 * L * k * math.cosh(k) / math.sinh(k) / Tfly
    entry = -L * a + off * b
    aa = L  # log-profile scale
    lnr = math.log((D_cruise_km + aa) / aa)
    m0h = v_start_km_s * Tcr / ((D_cruise_km + aa) * lnr)
    m1h = v_fly * Tcr / (aa * lnr)
    use_log = 0 <= m0h <= 3.5 and 0 <= m1h <= 3.5
    def cruise_pos(t):
        x = t / Tcr
        if x < 0:
            s_rem = D_cruise_km + (-t) * v_start_km_s
        elif use_log:
            h = hermite_h(x, m0h, m1h)
            s_rem = (D_cruise_km + aa) * math.exp(-lnr * h) - aa
        else:
            # short hop, hard deceleration: speed-shape frac, short ramps
            frac = cruise_frac_adaptive(x, v_start_km_s * Tcr / D_cruise_km,
                                        v_fly * Tcr / D_cruise_km)
            s_rem = D_cruise_km * (1 - frac)
        return entry - a * max(s_rem, 0.0)
    def pos(t):
        if t < Tcr: return cruise_pos(t)
        x = min(max((t - Tcr) / Tfly, 0.0), 1.15)
        z = L * math.sinh(k * (2 * x - 1)) / math.sinh(k)
        return z * a + off * b
    def aim(t, p):
        if t < Tcr:
            return cruise_aim(t, Tcr, prev_aim if prev_aim is not None else -a,
                              lambda: np.zeros(3), lambda tt: cruise_pos(tt),
                              t_turn=18.0)
        return -p / np.linalg.norm(p)
    def state(t):
        if t < Tcr:
            return ('回望离开·缓慢转向' + target_cn if t < 18
                    else '跟踪' + target_cn + '光点')
        x = (t - Tcr) / Tfly
        return '减速接近' if x < 0.38 else ('飞掠' if x < 0.62 else '加速离开')
    un = Unit(key, body, 'Milky Way', T, pos, aim, n, labels, wps,
              target_cn, earth_ly, state, nav)
    un.v_end = v_fly; un.cruise_m = (m0h, m1h, D_cruise_km)
    un.hud = lambda t: (prev_cn, np.linalg.norm(pos(t)) + D_cruise_km) if t < 10.5 else \
        (target_cn, np.linalg.norm(pos(t)))
    un.camera = lambda t: (f'回望{prev_cn}·缓慢转向{target_cn}' if t < 18
                           else f'对准{target_cn}中心')
    # dist-earth: log interp endpoints (narrative), derivative NOT speed
    e0, e1 = earth_ly
    un.ed = lambda t: math.exp(math.log(e0) + (math.log(e1) - math.log(e0)) *
                               min(max(t / T, 0), 1))
    return un

def build():
    G = '(0.6, 1.0, 0.6, 1.0)'; Y = '(1.0, 0.9, 0.4, 1.0)'
    geoms = {k: planet_geom7(k) for k in PSIGN}
    units = [earth_unit7(geoms['mars'],
             [('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'), ('火星', 'Mars', '(1.0, 0.6, 0.4, 1.0)'),
              ('太阳', 'Sol', Y)])]
    # solar lookback: 25AU -> 3.5ly, m0 small (pluto cruise end), m1=0.5
    se = norm(S['earth']); ue = norm(np.cross(se, [0, 0, 1.0]))
    sdir = norm(-se + 0.35 * ue)
    solar = recede_h_unit('solar_lookback', 'Earth', 'Sol', 25 * AU, 3.5 * LY,
                          45, '太阳系', 'solar',
                          [('太阳系', 'Sol', '(0.6, 0.9, 1.0, 1.0)'),
                           ('地球', 'Earth', G), ('比邻星', 'Proxima', G)],
                          'solar', lambda x: sdir, m0h=0.22, m1h=0.5,
                          state_name='远离回望太阳系')
    solar.world = lambda t: helio('earth') + solar.pos(t)
    solar.hud = lambda t: ('太阳系', np.linalg.norm(solar.pos(t)))
    solar.camera = lambda t: '回望太阳系'
    solar.nav_fn = lambda t: 'solar' if solar.r_of_t(t) < 0.3 * LY else 'galaxy'
    solar.ed = lambda t: solar.r_of_t(t) / LY
    planets = [('mars', 'Mars', '火星', '地球',
                [('地球', 'Earth', G), ('木星', 'Jupiter', G)]),
               ('jupiter', 'Jupiter', '木星', '火星',
                [('火星', 'Mars', G), ('土星', 'Saturn', G),
                 ('木卫一', 'Io', G), ('木卫二', 'Europa', G),
                 ('木卫三', 'Ganymede', G), ('木卫四', 'Callisto', G)]),
               ('saturn', 'Saturn', '土星', '木星',
                [('木星', 'Jupiter', G), ('天王星', 'Uranus', G), ('土卫六', 'Titan', G)]),
               ('uranus', 'Uranus', '天王星', '土星',
                [('土星', 'Saturn', G), ('海王星', 'Neptune', G)]),
               ('neptune', 'Neptune', '海王星', '天王星',
                [('天王星', 'Uranus', G), ('冥王星', 'Pluto', G)]),
               ('pluto', 'Pluto', '冥王星', '海王星',
                [('海王星', 'Neptune', G), ('比邻星', 'Proxima', G)])]
    order = [p[0] for p in planets]
    for i, (key, body, cn, prev_cn, xwp) in enumerate(planets):
        gm = geoms[key]
        if i + 1 < len(order):
            ng = geoms[order[i + 1]]
            nxt = dict(H=ng['H'], entry_h=ng['H'] + ng['entry'], te=ng['te'],
                       v_end=ng['v_app0'], cn=planets[i + 1][2])
        else:
            nxt = dict(H=helio('earth'), entry_h=helio('earth') + 25 * AU * sdir,
                       te=sdir, v_end=solar.v0, cn='太阳系')
        wps = [(cn, body, G), ('太阳', 'Sol', Y)] + xwp
        units.append(planet_unit7(key, body, cn, gm, nxt, wps, prev_cn))
    units.append(solar)
    # galaxy flybys chained by exit speed
    gal = [('proxima', 'Proxima', 107280, 40, 22, 18, '比邻星', '太阳系', '猎户座大星云',
            (3.5, 4.24), 'star', 0.74 * LY,
            [('太阳系', 'Sol', G), ('比邻星', 'Proxima', G), ('猎户座大星云', 'M 42', G)]),
           ('orion', 'M 42', 12 * LY, 2.5, 22, 18, '猎户座大星云', '比邻星', '马头星云',
            (4.24, 1344), 'nebula', 1340 * LY,
            [('比邻星', 'Proxima', G), ('猎户座大星云', 'M 42', G), ('马头星云', 'Horsehead Nebula', G)]),
           ('horsehead', 'Horsehead Nebula', 3.5 * LY, 2.5, 22, 18, '马头星云', '猎户座大星云', '礁湖星云',
            (1344, 1375), 'nebula', 31 * LY,
            [('猎户座大星云', 'M 42', G), ('马头星云', 'Horsehead Nebula', G), ('礁湖星云', 'M 8', G)]),
           ('lagoon', 'M 8', 55 * LY, 2.5, 22, 18, '礁湖星云', '马头星云', '鹰状星云',
            (1375, 4100), 'nebula', 2725 * LY,
            [('马头星云', 'Horsehead Nebula', G), ('礁湖星云', 'M 8', G), ('鹰状星云', 'M 16', G)]),
           ('eagle', 'M 16', 35 * LY, 2.5, 22, 18, '鹰状星云', '礁湖星云', '欧米伽星团',
            (4100, 7000), 'nebula', 2900 * LY,
            [('礁湖星云', 'M 8', G), ('鹰状星云', 'M 16', G), ('欧米伽星团', 'NGC 5139', G)]),
           ('omega', 'NGC 5139', 86 * LY, 2.5, 22, 18, '欧米伽星团', '鹰状星云', '银河系中心',
            (7000, 15800), 'nebula', 8800 * LY,
            [('鹰状星云', 'M 16', G), ('欧米伽星团', 'NGC 5139', G),
             ('银河系中心', 'Milky Way Central Black Hole', G)]),
           ('galcenter', 'Milky Way Central Black Hole', 50 * LY, 2.5, 22, 18,
            '银河系中心', '欧米伽星团', '银河系', (15800, 26000), 'nebula', 10200 * LY,
            [('欧米伽星团', 'NGC 5139', G), ('银河系中心', 'Milky Way Central Black Hole', G),
             ('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
             ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
             ('大麦哲伦云', 'LMC', G), ('小麦哲伦云', 'SMC', G)])]
    v_start = solar.vend
    _a = ARB; _b = norm(np.cross(_a, [0, 0, 1.0]))
    prev_aim = -sdir  # solar lookback end aim
    for key, body, Rvis, om, Tcr, Tfly, cn, prev_cn, next_cn, ely, labels, Dcr, wps in gal:
        un = flyby_unit7(key, body, Rvis, om, Tcr, Tfly, Dcr, v_start, cn,
                         labels, wps, 'galaxy', prev_cn, next_cn, ely,
                         prev_aim=prev_aim)
        units.append(un); v_start = un.v_end
        prev_aim = -norm(3.0 * _a + 1.0 * _b)  # flyby exit aim
    # mw recede: start inside galaxy near centre (r=3000ly, disk fills frame)
    # along galcenter exit direction, rotate to mwdir, log out to 650k ly;
    # disk + Magellanic + M31 enter gradually. Nav off after 200k ly.
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    a = ARB; b = norm(np.cross(a, [0, 0, 1.0]))
    d0 = norm(3.0 * a + 1.0 * b)  # galcenter exit pos direction (L=3off)
    def mw_dir_fn(x):
        return lerp_dir(d0, mwdir, trap_frac_fast(x / 0.45))
    r0mw, r1mw, Tmw = 10000 * LY, 650000 * LY, 70
    lnr_mw = math.log(r1mw / r0mw)
    m0_mw = v_start * Tmw / (r0mw * lnr_mw)
    mw_wps = [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
              ('银河系中心', 'Milky Way Central Black Hole', G),
              ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
              ('大麦哲伦云', 'LMC', G), ('小麦哲伦云', 'SMC', G)]
    mw = recede_h_unit('mw_recede', 'Milky Way', 'Milky Way', r0mw, r1mw, Tmw,
                       '银河系', 'galaxy', mw_wps, 'galaxy', mw_dir_fn,
                       m0h=min(max(m0_mw, 0.05), 2.5), m1h=0.30,
                       state_name='远离回望银河系')
    mw.hud = lambda t: ('银河系', mw.r_of_t(t))
    mw.camera = lambda t: '回望银河系'
    mw.nav_fn = lambda t: 'galaxy' if mw.r_of_t(t) < 200000 * LY else 'off'
    mw.ed = lambda t: math.exp(math.log(26000) + (math.log(650000) - math.log(26000)) *
                               min(max(t / Tmw, 0), 1))
    units.append(mw)
    # universe: recede lookback -> turn forward (dark) -> hold -> turn back
    # -> lookback to 46.5B ly, universe shrinks to a point. Same dir/aim
    # continuity at mw boundary.
    r0u, r1u, Tu = r1mw, 46.5e9 * LY, 110
    lnr_u = math.log(r1u / r0u)
    m0_u = mw.vend * Tu / (r0u * lnr_u)
    uni = recede_h_unit('universe_recede', 'Milky Way', 'Milky Way', r0u, r1u,
                        Tu, '可观测宇宙', 'galaxy', mw_wps, 'off',
                        lambda x: mwdir, m0h=min(max(m0_u, 0.02), 1.0), m1h=0.12,
                        state_name='远离回望')
    base_aim = uni.aim
    perp = norm(np.cross(mwdir, [0, 0, 1.0]))
    def uni_aim(t, p):
        back = -p / np.linalg.norm(p); fwd = -back
        if t < 65: return back
        if t < 80:
            f = trap_frac_fast((t - 65) / 15) * math.pi
            return norm(back * math.cos(f) + perp * math.sin(f))
        if t < 85: return fwd
        if t < 100:
            f = trap_frac_fast((t - 85) / 15) * math.pi
            return norm(fwd * math.cos(f) - perp * math.sin(f))
        return back
    uni.aim = uni_aim
    uni.state_fn = lambda t: '远离回望' if t < 65 else (
        '转向前方' if t < 80 else ('前方变暗·宇宙边缘' if t < 85 else
                                   ('回眸' if t < 100 else '回望宇宙成点')))
    uni.hud = lambda t: ('可观测宇宙边缘', max(46.5e9 * LY - uni.r_of_t(t), 0.0))
    uni.camera = lambda t: '回望银河系' if t < 65 else (
        '转向前方' if t < 80 else ('面向宇宙边缘' if t < 85 else
                                   ('回眸转向' if t < 100 else '回望宇宙成点')))
    uni.nav_fn = lambda t: 'off'
    uni.ed = lambda t: uni.r_of_t(t) / LY
    units.append(uni)
    return units

# unified EXTRAS baseline, identical every segment (audit point 5)
BASE_EXTRAS = ['Set LensFlareBright 0.7', 'Set PseudoFlareBright 0.7',
               'Set PointFlareBright 1.0', 'Set BloomBright 0.3',
               'Set ExposureComp -0.4', 'Set DSOBrightness 1.0',
               'Set GalaxyMagnLimit 7', 'Set NebulaMagnLimit 7',
               'Set ClusterMagnLimit 7', 'Set StarMagnLimit 7',
               'Set PointOverbright 0.9']

def aim_angle(a1, a2):
    return math.degrees(math.acos(max(-1, min(1, float(np.dot(norm(a1), norm(a2)))))))

def audit(units):
    rows = []
    for i, un in enumerate(units):
        ts = np.linspace(0, un.T, int(un.T * 5) + 1)
        aims = [un.aim(t, un.pos(t)) for t in ts]
        rates = [aim_angle(aims[j], aims[j+1]) / (ts[j+1] - ts[j])
                 for j in range(len(ts) - 1)]
        vels = [np.linalg.norm(un.vel(t)) for t in ts[2:-2]]
        row = dict(key=un.key, T=un.T, aim_rate_max=round(max(rates), 2),
                   aim_rate_p99=round(float(np.percentile(rates, 99)), 2),
                   v_min=float(f'{min(vels):.4g}'), v_max=float(f'{max(vels):.4g}'),
                   v_start=float(f'{np.linalg.norm(un.vel(0.05)):.4g}'),
                   v_end=float(f'{np.linalg.norm(un.vel(un.T-0.05)):.4g}'))
        if hasattr(un, 'cruise_m'):
            row['cruise_m0_m1'] = [round(un.cruise_m[0], 3), round(un.cruise_m[1], 3)]
        if i + 1 < len(units):
            nx = units[i + 1]
            row['aim_jump_next_deg'] = round(aim_angle(
                un.aim(un.T, un.pos(un.T)), nx.aim(0, nx.pos(0))), 2)
            row['speed_ratio_next'] = round(
                np.linalg.norm(nx.vel(0.05)) / np.linalg.norm(un.vel(un.T - 0.05)), 3)
            if hasattr(un, 'world') and hasattr(nx, 'world'):
                row['pos_jump_km'] = float(f"{np.linalg.norm(un.world(un.T)-nx.world(0)):.4g}")
        rows.append(row)
        print(row)
    return rows

if __name__ == '__main__':
    units = build()
    if len(sys.argv) > 1 and sys.argv[1] == 'audit':
        rows = audit(units)
        json.dump(rows, open(f'{BASE}/audit_v7_numeric.json', 'w'),
                  ensure_ascii=False, indent=1)
        print('total', sum(u.T for u in units), 'segments', len(units))
        sys.exit(0)
    manifest = []; timeline = []; tglob = 0.0
    earth_H = helio('earth')
    for un in units:
        lines = spline_lines(f'v7_{un.key}', un.body, un.parent, un.pos,
                             un.aim, un.up, un.T + 4)
        L = g.header(un.labels, un.wps, BASE_EXTRAS) + [''] + lines
        L = ['TimeScale 0' if x == 'TimeScale 1' else x for x in L]
        L = [re.sub(r'^(Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets)) true$',
                    r'\1 false', x) for x in L]
        open(f'{OUT}/{un.key}.se', 'w').write('\n'.join(L) + '\n')
        manifest.append(dict(key=un.key, file=f'{un.key}.se', duration=un.T,
                             record_dur=un.T + 4, start=round(tglob, 1),
                             nav=un.nav, target=un.target_cn))
        for sec in range(int(un.T) + 1):
            t = min(float(sec), un.T)
            v = np.linalg.norm(un.vel(t))
            tgt, dist_km = un.hud(t)
            if hasattr(un, 'world'):
                ed = np.linalg.norm(un.world(t) - earth_H) / LY
            elif hasattr(un, 'ed'):
                ed = un.ed(t)
            else:
                ed = 0.0
            nav = un.nav_fn(t) if hasattr(un, 'nav_fn') else un.nav
            timeline.append(dict(t=round(tglob + t, 1), segment=un.key,
                                 target=tgt, state=un.state_fn(t), nav=nav,
                                 camera=un.camera(t),
                                 speed_km_s=float(f'{v:.6g}'),
                                 c_multiple=float(f'{v / C:.6g}'),
                                 dist_target_km=float(f'{dist_km:.6g}'),
                                 dist_earth_ly=float(f'{ed:.6g}')))
        tglob += un.T
        print(un.key, un.T, 'cum', round(tglob, 1))
    json.dump(manifest, open(f'{BASE}/manifest_v7.json', 'w'),
              ensure_ascii=False, indent=1)
    json.dump(timeline, open(f'{BASE}/timeline_v7.json', 'w'),
              ensure_ascii=False)
    print('total', tglob)
