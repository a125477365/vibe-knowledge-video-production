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
    off = offset_mult * Rvis; L = 9 * off; k = 2.2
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

# ===== audit fix 2026-12-15: same-coordinate cruise + midpoint turn =====
# Segment boundaries sit at next-target approach entry (60R) / flyby entry,
# so position, velocity vector speed and aim are continuous across cuts.
# Cruise is a cubic Bezier in heliocentric coords (tangent out of arc,
# tangent into next approach), aim: lookback prev -> midpoint turn -> next.
RAU = dict(earth=1.0, mars=1.52, jupiter=5.2, saturn=9.58, uranus=19.2,
           neptune=30.1, pluto=29.7)
PRAD = dict(earth=6371, mars=3390, jupiter=69911, saturn=58232, uranus=25362,
            neptune=24622, pluto=1188)
PSIGN = dict(mars=1, jupiter=-1, saturn=1, uranus=-1, neptune=1, pluto=-1)
TAPP, TARC, TCR = 10.0, 16.0, 10.0

def helio(key):
    return -norm(S[key]) * RAU[key] * AU

def planet_geom(key):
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
    entry = Pe - te * 60 * R            # approach entry, local
    v_app0 = 1.2 * 60 * R / TAPP       # approach start speed (m0=1.2)
    return dict(s=s, u=u, n=n, R=R, Pe=Pe, Px=Px, te=te, tx=tx, arc_at=arc_at,
                v_in=v_in, v_out=v_out, entry=entry, v_app0=v_app0, H=helio(key))

_FRAC_CACHE = {}
def cruise_frac(x, m0, m1):
    # distance fraction, speed shape w=m0+(m1-m0)smootherstep+A sin^8(pi x)
    # (gentle accel/decel at ends); numeric integral, cached.
    key = (round(m0, 12), round(m1, 12))
    if key not in _FRAC_CACHE:
        A = (1 - (m0 + m1) / 2) / (35 / 128)
        xs = np.linspace(0, 1, 1001)
        w = m0 + (m1 - m0) * (xs**8 / (xs**8 + (1 - xs)**8 + 1e-300)) \
            + A * np.sin(math.pi * xs) ** 8
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(xs))])
        _FRAC_CACHE[key] = (xs, cum / cum[-1])
    xs, cum = _FRAC_CACHE[key]
    return float(np.interp(x, xs, cum))

def bezier_path(A, B, dirA, dirB, v0, v1, T):
    D = np.linalg.norm(B - A)
    C1, C2 = A + dirA * 0.25 * D, B - dirB * 0.25 * D
    pts = []
    for i in range(201):
        x = i / 200
        pts.append((1-x)**3*A + 3*(1-x)**2*x*C1 + 3*(1-x)*x*x*C2 + x**3*B)
    pts = np.array(pts)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    L = cum[-1]; m0, m1 = v0 * T / L, v1 * T / L
    def pos(t):
        x = t / T
        frac = cruise_frac(x, m0, m1) if 0 <= x <= 1 else (x * m0 if x < 0 else 1 + (x - 1) * m1)
        d = frac * L
        if d < 0:
            return pts[0] + norm(pts[1] - pts[0]) * d
        if d > L:
            return pts[-1] + norm(pts[-1] - pts[-2]) * (d - L)
        i = int(np.searchsorted(cum, d)); i = min(max(i, 1), 200)
        seg = cum[i] - cum[i-1] or 1
        return pts[i-1] + (pts[i] - pts[i-1]) * ((d - cum[i-1]) / seg)
    return pos, L

def lerp_dir(a, b, f):
    # true slerp: norm-lerp flips when a,b near-opposite (midpoint turn)
    f = min(max(f, 0.0), 1.0)
    cosang = max(-1.0, min(1.0, float(np.dot(a, b))))
    ang = math.acos(cosang)
    if ang < 1e-6: return norm(a)
    return norm((math.sin((1 - f) * ang) * a + math.sin(f * ang) * b) / math.sin(ang))

def earth_cruise_unit(mars_g, wps):
    T = 25.0; H = helio('earth')
    s, u, n = frame(S['earth'], 1)
    d = norm(-s + 0.45 * u)
    A = H + 3.0 * PRAD['earth'] * d
    B = mars_g['H'] + mars_g['entry']
    cruise, L = bezier_path(A, B, d, mars_g['te'], 744.0, mars_g['v_app0'], T)
    def pos(t):
        return cruise(t) - H
    a_start = -d; a_end = norm(mars_g['H'] - B)
    def aim(t, p):
        return lerp_dir(a_start, a_end, smooth((t / T - 0.15) / 0.75))
    def state(t):
        return '加速巡航' if t < 10 else ('转向巡航' if t < 17.5 else '减速接近')
    return Unit('earth', 'Earth', 'Sol', T, pos, aim, n, 'planet', wps,
                '地球', (0.0, 0.52 * AU / LY), state, 'solar')

def planet_cruise_unit(key, body, cn, g, nxt, wps, earth_ly):
    # nxt: dict(H=next centre helio, entry=next entry helio, te=next entry dir,
    #           v_end=cruise end speed, cn=next name) or None handled by caller
    T = TAPP + TARC + TCR; R = g['R']
    A = g['H'] + g['Px']; B = nxt['entry_h']
    cruise, L = bezier_path(A, B, g['tx'], nxt['te'], g['v_out'], nxt['v_end'], TCR)
    arc_end_aim = None
    def pos(t):
        if t < TAPP:
            x = t / TAPP
            m1 = -g['v_in'] * TAPP / (60 * R)
            dd = 60 * R * (1 - hermite_val(min(max(x, -0.8), 1.0), 1.2, -m1)) if x >= 0 \
                else 60 * R * (1 - x * 1.2)
            return g['Pe'] - g['te'] * max(dd, 0.0) if t >= 0 else \
                g['Pe'] - g['te'] * (60 * R - t * 1.2 * 60 * R / TAPP)
        if t < TAPP + TARC:
            return g['arc_at']((t - TAPP) / TARC)
        return cruise(t - TAPP - TARC) - g['H']
    def aim(t, p):
        if t < TAPP + TARC:
            jd = -p / np.linalg.norm(p)
            f = 0.40 * smooth((t - (TAPP + TARC * 0.45)) / (TARC * 0.55))
            return norm(jd * (1 - f) + g['s'] * f)
        x = (t - TAPP - TARC) / TCR
        jd = -g['Px'] / np.linalg.norm(g['Px'])
        a0 = norm(jd * 0.6 + g['s'] * 0.4)
        a1 = norm(nxt['H'] - B)
        return lerp_dir(a0, a1, smooth((x - 0.05) / 0.9))
    def state(t):
        if t < 2: return '加速接近'
        if t < TAPP: return '减速接近'
        if t < TAPP + TARC: return '切线绕行'
        x = (t - TAPP - TARC) / TCR
        return '加速巡航' if x < 0.35 else ('转向巡航' if x < 0.65 else '减速接近')
    return Unit(key, body, 'Sol', T, pos, aim, g['n'], 'planet', wps, cn,
                earth_ly, state, 'solar')

def recede2_unit(key, body, parent, Runit, r0, r1, T, earth_ly, target_cn,
                 labels, wps, nav, dirv, a_shape):
    # log-radius profile h(x)=a x+(1-a)x^2: v0 = a*r0*ln(r1/r0)/T (km/s if
    # r in km), vend = (2-a)*r1*ln(r1/r0)/T. a chosen for boundary continuity.
    d = norm(dirv)
    n = norm(np.cross(d, [0, 0, 1.0])) if abs(d[2]) < 0.9 else np.array([0., 1, 0])
    def pos(t):
        x = min(max(t / T, -0.05), 1.05)
        h = a_shape * x + (1 - a_shape) * x * x if x >= 0 else a_shape * x
        return r0 * (r1 / r0) ** h * Runit * d
    def aim(t, p):
        return -p / np.linalg.norm(p)
    v0 = a_shape * r0 * Runit * math.log(r1 / r0) / T
    vend = (2 - a_shape) * r1 * Runit * math.log(r1 / r0) / T
    un = Unit(key, body, parent, T, pos, aim, n, labels, wps, target_cn,
              earth_ly, lambda t: '远离回望', nav)
    un.v0, un.vend = v0, vend
    return un

def cruise_flyby_unit(key, body, Rvis, offset_mult, T, earth_ly, target_cn,
                      labels, wps, nav, D_cruise, v_start):
    # cruise (45% T) straight to flyby entry, aim prev(behind)->target at
    # cruise midpoint; flyby sinh profile (55% T), slowest at closest.
    a = ARB; b = norm(np.cross(a, [0, 0, 1.0])); n = norm(np.cross(a, b))
    off = offset_mult * Rvis; L = 9 * off; k = 2.2
    Tcr, Tfly = 0.45 * T, 0.55 * T
    v_fly = 2 * L * k * math.cosh(k) / math.sinh(k) / Tfly  # flyby entry/exit speed
    entry = -L * a + off * b
    m0, m1 = v_start * Tcr / D_cruise, v_fly * Tcr / D_cruise
    def pos(t):
        if t < Tcr:
            x = min(max(t / Tcr, -0.05), 1.0)
            frac = cruise_frac(x, m0, m1) if x >= 0 else x * m0
            return entry - a * D_cruise * (1 - frac)
        x = min(max((t - Tcr) / Tfly, 0), 1.2)
        z = L * math.sinh(k * (2 * x - 1)) / math.sinh(k)
        return z * a + off * b
    def aim(t, p):
        if t < Tcr:
            return lerp_dir(-a, -entry / np.linalg.norm(entry),
                            smooth((t / Tcr - 0.05) / 0.9))
        return -p / np.linalg.norm(p)
    def state(t):
        if t < Tcr:
            x = t / Tcr
            return '加速巡航' if x < 0.35 else ('转向巡航' if x < 0.65 else '减速接近')
        x = (t - Tcr) / Tfly
        return '减速接近' if x < 0.38 else ('飞掠' if x < 0.62 else '加速离开')
    un = Unit(key, body, 'Milky Way', T, pos, aim, n, labels, wps, target_cn,
              earth_ly, state, nav)
    un.v_end = v_fly
    return un

def build():
    G = '(0.6, 1.0, 0.6, 1.0)'
    geoms = {k: planet_geom(k) for k in PSIGN}
    units = [earth_cruise_unit(geoms['mars'],
             [('地球', 'Earth', '(0.6, 0.9, 1.0, 1.0)'),
              ('火星', 'Mars', '(1.0, 0.6, 0.4, 1.0)'),
              ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)')])]
    # solar lookback geometry first (pluto cruise target)
    se = norm(S['earth']); ue = norm(np.cross(se, [0, 0, 1.0]))
    sdir = norm(-se + 0.35 * ue)
    solar = recede2_unit('solar_lookback', 'Earth', 'Sol', 6371,
                         25 * AU / 6371, 1.6 * LY / 6371, 45,
                         (29.7 * AU / LY, 1.6), '太阳系', 'solar',
                         [('太阳系', 'Sol', '(0.6, 0.9, 1.0, 1.0)')],
                         'solar', sdir, a_shape=0.5)
    planets = [('mars', 'Mars', '火星', [('木星', 'Jupiter', G)]),
               ('jupiter', 'Jupiter', '木星',
                [('木卫一', 'Io', G), ('木卫二', 'Europa', G), ('木卫三', 'Ganymede', G),
                 ('木卫四', 'Callisto', G), ('土星', 'Saturn', G)]),
               ('saturn', 'Saturn', '土星', [('土卫六', 'Titan', G), ('天王星', 'Uranus', G)]),
               ('uranus', 'Uranus', '天王星', [('海王星', 'Neptune', G)]),
               ('neptune', 'Neptune', '海王星', [('冥王星', 'Pluto', G)]),
               ('pluto', 'Pluto', '冥王星', [('比邻星', 'Proxima', G)])]
    order = [p[0] for p in planets]
    for i, (key, body, cn, xwp) in enumerate(planets):
        g = geoms[key]
        if i + 1 < len(order):
            ng = geoms[order[i + 1]]
            nxt = dict(H=ng['H'], entry_h=ng['H'] + ng['entry'],
                       te=ng['te'], v_end=ng['v_app0'])
            ely = (RAU[key] * AU / LY, RAU[order[i + 1]] * AU / LY)
        else:
            nxt = dict(H=helio('earth'), entry_h=helio('earth') + 25 * AU * sdir,
                       te=sdir, v_end=solar.v0)
            ely = (RAU[key] * AU / LY, 25 * AU / LY)
        wps = [(cn, body, G), ('太阳', 'Sol', '(1.0, 0.9, 0.4, 1.0)')] + xwp
        units.append(planet_cruise_unit(key, body, cn, g, nxt, wps, ely))
    units.append(solar)
    # galaxy: cruise+flyby chained boundary speeds
    gal = [('proxima', 'Proxima', 107280, 60, 35, '比邻星', (1.6, 4.24), 'star',
            2.64 * LY, [('比邻星', 'Proxima', G), ('猎户座大星云', 'M 42', G)]),
           ('orion', 'M 42', 12 * LY, 2.0, 35, '猎户座大星云', (4.24, 1344), 'nebula',
            1340 * LY, [('猎户座大星云', 'M 42', G), ('马头星云', 'Horsehead Nebula', G)]),
           ('horsehead', 'Horsehead Nebula', 3.5 * LY, 2.2, 30, '马头星云', (1344, 1375), 'nebula',
            31 * LY, [('马头星云', 'Horsehead Nebula', G), ('礁湖星云', 'M 8', G)]),
           ('lagoon', 'M 8', 55 * LY, 1.6, 30, '礁湖星云', (1375, 4100), 'nebula',
            2725 * LY, [('礁湖星云', 'M 8', G), ('鹰状星云', 'M 16', G)]),
           ('eagle', 'M 16', 35 * LY, 1.8, 30, '鹰状星云', (4100, 7000), 'nebula',
            2900 * LY, [('鹰状星云', 'M 16', G), ('欧米伽星团', 'NGC 5139', G)]),
           ('omega', 'NGC 5139', 86 * LY, 1.6, 30, '欧米伽星团', (7000, 15800), 'nebula',
            8800 * LY, [('欧米伽星团', 'NGC 5139', G), ('银河系中心', 'Milky Way Central Black Hole', G)]),
           ('galcenter', 'Milky Way Central Black Hole', 50 * LY, 2.0, 35, '银河系中心',
            (15800, 26000), 'nebula', 10200 * LY,
            [('银河系中心', 'Milky Way Central Black Hole', G), ('银河系', 'Milky Way', G)])]
    v_start = solar.vend
    for key, body, Rvis, om, T, cn, ely, labels, Dcr, wps in gal:
        un = cruise_flyby_unit(key, body, Rvis, om, T, ely, cn, labels, wps,
                               'galaxy', Dcr, v_start)
        units.append(un); v_start = un.v_end
    mwdir = S.get('mw_dir', [0.25, 0.15, 0.957])
    # mw recede a_shape from galcenter exit speed continuity
    r0mw, r1mw = 1.05 * 50000 * LY, 11.0 * 50000 * LY
    a_mw = v_start * 60 / (r0mw * math.log(r1mw / r0mw))
    mw = recede2_unit('mw_recede', 'Milky Way', 'Milky Way', 1.0, r0mw, r1mw, 60,
                      (26000, 560000), '银河系', 'galaxy',
                      [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
                       ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
                       ('大麦哲伦云', 'LMC', G), ('小麦哲伦云', 'SMC', G)],
                      'galaxy', mwdir, a_shape=a_mw)
    units.append(mw)
    r0u, r1u = 11.0 * 50000 * LY, 60000.0 * 50000 * LY
    a_u = mw.vend * 75 / (r0u * math.log(r1u / r0u))
    units.append(recede2_unit('universe_recede', 'Milky Way', 'Milky Way', 1.0,
                              r0u, r1u, 75, (560000, 46.5e9), '可观测宇宙',
                              'galaxy', [('银河系', 'Milky Way', '(1.0, 0.9, 0.6, 1.0)')],
                              'off', mwdir, a_shape=a_u))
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
            if t <= 0: i0, i1 = i, i + 1
            elif t >= un.T: i0, i1 = i - 1, i
            else: i0, i1 = i - 1, i + 1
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
