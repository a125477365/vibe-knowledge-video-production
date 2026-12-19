#!/usr/bin/env python3
"""Full-film ONE SplinePath, Body Sol, FollowQuat identity, pos pc rel Sol
centre in location-export frame, measured centres for every target.
v25 = v23 + Voyager segment (total 1172 s = 19:32): Pluto flyby exit
tangent re-aimed at Voyager 1 (172.69 AU, ecliptic lat +35.16 deg; addon
state vectors converted ecliptic -> timeline frame, verified against
measured planet centres), continuous spline, no teleport:
 389-398 leave Pluto / turn to Voyager 1, 398-420 log approach,
 420-430 close slow arc flyby (arc 55 deg, closest 1.2 km; measured
 model 294.91 m wide -> ~14 deg at closest (probe2 at 6 km: ~2.8 deg,
 too small); approach log profile/seam speeds scale with radius,
 timing unchanged),
 430-439 leave, lookback bisector Voyager1+Sun then Sun,
 439-483 solar lookback 44 s from ~192 AU: planet+dwarf+ship orbits on
 439-463, waypoints Sun/Uranus/Neptune/Pluto/Voyager1/Voyager2
 (Jupiter dropped: 1.5 deg from Sun at lookback start, shrinking),
 path blends exit ray into radial log-recede to Proxima approach point,
 aim Sun centre, turn to Proxima at +24 s as v23.
ShowOrbitsShips on 398-463 (approach/flyby/leave/lookback: orbit line
locates the ship even if the model renders dark), off after.
Precision fix (probe 2026-12-19): Body-Sol spline pos at 172.69 AU
carries ~1e3 km absolute error in-game (float32-scale; orbit-line
endpoint triangulated ~25-35 deg off aim at 6 km flyby radius, offset
along -orbit-normal), so segments 395-437 use SplinePath Body
"Voyager 1" Parent "Sun" with pos rel ship centre (same timeline
pos/quat, centre subtracted); body switches at 395 (0.79 AU out) and
437 (3.13 AU out) where a ~1e3 km seam jump is sub-arcminute.
Solar-lookback waypoints drop Saturn too (probe t90 overlap with
Sun/Uranus labels; sep Saturn-Uranus 1.67 deg at 445 s shrinking).
Proxima onward = v23 shifted +50 s (universe 962-1172, stop 5500 Mpc,
GalaxyMagnLimit 15 universe segment only). RealTime guard in header.
English waypoint variant full_single25_en.se emitted alongside.
Labels/HUD: post overlays from timeline_full_single25.json."""

import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_v9
from gen_v9 import Straight9, LogApproach9, LogShape, ArcFlyby, norm, rotate, slerp, ang
import gen_v8 as v8
from gen_full_v3 import quat_from_aim
BASE = '.'
loc = json.load(open(f'{BASE}/loc_measurements_full.json'))
sol = np.array(loc['loc_sol_center']['pos_km'])
def C(k):
    key = 'loc_jup_center' if k == 'jupiter' else f'loc_{k}_center'
    return np.array(loc[key]['pos_km']) - sol
LY, PC, AU = gen_v9.LY, gen_v9.PC, gen_v9.AU
PLANETS = ['earth', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto']
CN = dict(earth='地球', mars='火星', jupiter='木星', saturn='土星',
          uranus='天王星', neptune='海王星', pluto='冥王星', proxima='比邻星',
          orion='猎户座大星云', horsehead='马头星云', lagoon='礁湖星云',
          eagle='鹰状星云', omega='欧米伽星团', galcenter='银河系中心',
          milkyway='银河系', sol='太阳', voyager1='旅行者1号', voyager2='旅行者2号')
GAL = [('proxima', 107280.0, 16.0), ('orion', 12 * LY, 16.0),
       ('horsehead', 3.5 * LY, 16.0), ('lagoon', 55 * LY, 16.0),
       ('eagle', 35 * LY, 16.0), ('omega', 86 * LY, 16.0),
       ('galcenter', 50 * LY, 16.0)]
H = {k: C(k) for k in PLANETS}
P = {k: C(k) for k, _, _ in GAL}
MW = C('milkyway')
E_OUT = norm(np.array([-0.0989, -0.7583, -0.6444]))
# Voyager 1/2 centres in timeline frame (km rel Sol). Addon state vectors
# are SE axes (X, Z, -Y) of Sun-centred ecliptic J2000, metres; ecliptic
# (x,y,z) -> timeline (cosE*y - sinE*z, sinE*y + cosE*z, x), the mapping
# verified exact (dot=1.0) against measured Earth/Mars/Jupiter/Pluto
# centres. V1 172.69 AU lat +35.16, V2 144.77 AU lat -38.55.
_eps = math.radians(23.4392811)
def _se_state_to_tl_km(se_m):
    x, y, z = se_m[0] / 1000.0, -se_m[2] / 1000.0, se_m[1] / 1000.0
    return np.array([math.cos(_eps) * y - math.sin(_eps) * z,
                     math.sin(_eps) * y + math.cos(_eps) * z, x])
V1 = _se_state_to_tl_km([-4.825645295723519e12, 1.487658234427538e13,
                         2.056157416730196e13])
V2 = _se_state_to_tl_km([5.996190616479791e12, -1.349666435974504e13,
                         1.584099441994527e13])
print('voyager centres AU', round(float(np.linalg.norm(V1)) / AU, 3),
      round(float(np.linalg.norm(V2)) / AU, 3),
      'pluto->V1 AU', round(float(np.linalg.norm(V1 - H['pluto'])) / AU, 2))
# v11: planets closer 1.5x (rf 4.60R -> 3.07R, angular ~36.1deg);
# Saturn only 1.15x (rings would clip).
RF_FACTOR = {k: (1.15 if k == 'saturn' else 1.5) for k in PLANETS}
RF = {k: gen_v9.RF_MULT * gen_v9.PRAD[k] / RF_FACTOR[k] for k in PLANETS}
K_APP, T_APP, T_CRUISE = 0.18, 22.0, 26.0  # v10: planet approach 22s var-k 0.18->entry omega late-weighted, cruise26 lookback9
FLY_T = dict(mars=8.0, jupiter=8.0, saturn=10.0, uranus=7.0, neptune=12.0, pluto=10.0)
def flyby_omega(arc_rad, t_target):
    # shape (1.15,0.92,1.45)*avg scaled so integral avg = arc/t_target exactly
    shape = (1.15, 0.92, 1.45)
    xs = np.linspace(0, 1, 801); vals = []
    for x in xs:
        if x < 0.5:
            f = gen_v9.smooth(x / 0.5)
            vals.append(math.exp(math.log(shape[0])*(1-f) + math.log(shape[1])*f))
        else:
            f = gen_v9.smooth((x - 0.5) / 0.5)
            vals.append(math.exp(math.log(shape[1])*(1-f) + math.log(shape[2])*f))
    avg_shape = float(np.trapz(vals, xs))
    scale = (abs(arc_rad) / t_target) / avg_shape
    return tuple(v * scale for v in shape)

class VarKApproach:
    """Approach with angular-growth rate k(t) easing k0 -> flyby entry omega (late-weighted).
    d(t)+rf = (D+rf)*exp(-int_0^t k), ln((D+rf)/rf)=int_0^T k.
    Start speed K_APP*(D+rf) (cruise end), end speed omega_entry*rf (flyby entry):
    both seams continuous, planet grows dot->disk over T=22s."""
    def __init__(self, Pe, te, rf, T, k0, k1):
        self.Pe, self.te, self.a, self.T, self.k0, self.k1 = Pe, norm(te), rf, T, k0, k1
        ts = np.linspace(0, T, 2201)
        f = np.array([gen_v9.smooth(x ** 2.2) for x in ts / T])  # v10 late-weighted: front-half angular growth slower
        ks = np.exp(math.log(k0) * (1 - f) + math.log(k1) * f)
        cum = np.concatenate([[0], np.cumsum((ks[1:] + ks[:-1]) / 2 * np.diff(ts))])
        self.ts, self.cum = ts, cum
        self.D = rf * (math.exp(cum[-1]) - 1.0)
        self.Q = Pe - self.te * self.D
        self.v_start = k0 * (self.D + rf); self.v_end = k1 * rf; self.k = k0
    def pos(self, t):
        I = float(np.interp(min(max(t, 0.0), self.T), self.ts, self.cum))
        d = (self.D + self.a) * math.exp(-I) - self.a
        return self.Pe - self.te * max(d, 0.0)

# ---- galactic entry/exit points (iterate with solar Pluto exit) ----
g_b, g_a = {}, {}
legs = {}
prev = np.zeros(3)
for k, Rvis, _ in GAL:
    legs[k] = float(np.linalg.norm(P[k] - prev)); prev = P[k]
for i, (k, Rvis, _) in enumerate(GAL):
    leg_out = legs[GAL[i + 1][0]] if i + 1 < len(GAL) else legs[k]
    g_b[k] = min((40.0 if k == 'proxima' else 1.8) * Rvis,
                 0.08 * min(legs[k], leg_out))
    g_a[k] = 2.2 * g_b[k]
eps = math.radians(23.4392811)
ECL_N = np.array([-math.sin(eps), math.cos(eps), 0.0])
def perp(h, side):
    r = norm(np.cross(h, ECL_N))
    if np.linalg.norm(r) < 0.1:
        r = norm(np.cross(h, [1.0, 0, 0]))
    return side * r
gPe = {k: P[k].copy() for k, _, _ in GAL}
gPx = {k: P[k].copy() for k, _, _ in GAL}
# ---- solar geometry ----
# earth incoming heading: maximise entry illumination, turn 35-95 deg
tx_e0 = norm(H['mars'] - H['earth']); s_e = norm(-H['earth']); best = None
for th in np.linspace(0, 2 * math.pi, 360, endpoint=False):
    for ph_ in np.linspace(0.05, math.pi - 0.05, 180):
        te = np.array([math.sin(ph_) * math.cos(th),
                       math.sin(ph_) * math.sin(th), math.cos(ph_)])
        turn = ang(te, tx_e0)
        if turn < 35 or turn > 95:
            continue
        m = norm(np.cross(te, tx_e0)); ne = np.cross(te, m)
        score = float(np.dot(ne, s_e)) - 0.002 * turn
        if best is None or score > best[0]:
            best = (score, te)
te_earth = best[1]
Pe = {k: H[k].copy() for k in PLANETS}; Px = {k: H[k].copy() for k in PLANETS}
geom = {}
for _ in range(40):
    for i, k in enumerate(PLANETS):
        te = te_earth if i == 0 else norm(Pe[k] - Px[PLANETS[i - 1]])
        tx = norm(V1 - Px[k]) if k == 'pluto' else \
            norm(Pe[PLANETS[i + 1]] - Px[k])
        s = norm(-H[k]); cand = []
        for sign in (1, -1):
            m = sign * norm(np.cross(te, tx))
            ne, nx = np.cross(te, m), np.cross(tx, m)
            phi = math.atan2(float(np.dot(np.cross(te, tx), m)),
                             float(np.dot(te, tx)))
            arc = phi if phi > 0 else phi + 2 * math.pi
            if arc > math.pi:  # never fly the long way round
                continue
            cand.append((1.4 * float(np.dot(ne, s)) - 0.5 * float(np.dot(nx, s)),
                         sign, m, ne, nx))
        cand.sort(key=lambda x: -x[0])
        _, sign, m, ne, nx = cand[0]
        geom[k] = dict(te=te, tx=tx, m=m, ne=ne, nx=nx, sign=sign, s=s)
        Pe[k] = H[k] + RF[k] * ne; Px[k] = H[k] + RF[k] * nx
    # galactic points
    prev_exit = V1  # v25: Proxima approach heading from Voyager 1 side
    for i, (k, Rvis, _) in enumerate(GAL):
        side = 1 if i % 2 == 0 else -1
        h_in = norm(gPe[k] - prev_exit) if np.linalg.norm(gPe[k] - prev_exit) > 0 \
            else norm(P[k] - prev_exit)
        if i + 1 < len(GAL):
            nk = GAL[i + 1][0]
            h_out = norm(gPe[nk] - gPx[k]) if np.linalg.norm(gPe[nk] - gPx[k]) > 0 \
                else norm(P[nk] - P[k])
        else:
            h_out = E_OUT
        gPe[k] = P[k] - h_in * g_a[k] + perp(h_in, side) * g_b[k]
        gPx[k] = P[k] + h_out * g_a[k] + perp(h_out, side) * g_b[k]
        prev_exit = gPx[k]
def signed_arc(gm):
    phi = math.atan2(float(np.dot(np.cross(gm['te'], gm['tx']), gm['m'])),
                     float(np.dot(gm['te'], gm['tx'])))
    return phi if phi > 0 else phi + 2 * math.pi
flies = {}; apps = {}; K_PLANET = {}
for k in PLANETS:
    arc = signed_arc(geom[k])
    if k == 'earth':
        flies[k] = ArcFlyby(H[k], geom[k]['ne'], geom[k]['te'], geom[k]['m'], RF[k], arc)
        D = RF[k] * (math.exp(0.24 * 12.0) - 1.0)
        apps[k] = LogApproach9(Pe[k], geom[k]['te'], D, RF[k], 12.0, 0.24)
        K_PLANET[k] = 0.24
    else:
        om = flyby_omega(arc, FLY_T[k]); K_PLANET[k] = K_APP  # cruise k_end = approach start k
        flies[k] = ArcFlyby(H[k], geom[k]['ne'], geom[k]['te'], geom[k]['m'], RF[k], arc, omega=om)
        apps[k] = VarKApproach(Pe[k], geom[k]['te'], RF[k], T_APP, K_APP, om[0])
# galactic flybys / approaches
gflies, gapps, gte, gtx = {}, {}, {}, {}
prev_exit = V1  # v25: Proxima approach heading from Voyager 1 side
for i, (k, Rvis, Tfly) in enumerate(GAL):
    te = norm(gPe[k] - prev_exit)
    tx = norm(gPe[GAL[i + 1][0]] - gPx[k]) if i + 1 < len(GAL) else E_OUT
    gte[k], gtx[k] = te, tx
    gflies[k] = v8.Flyby(gPe[k], gPx[k], te, tx, Tfly, P[k], alpha=0.35)
    k_leg = gflies[k].v_in / g_b[k]  # flyby entry angular rate; approach must end at this k
    chord = float(np.linalg.norm(gPe[k] - prev_exit))
    # v10: 16s var-k approach k0=0.18 -> k_leg; if D would exceed 0.45*chord
    # (horsehead/eagle short legs), bisect k0 down so D = 0.45*chord exactly.
    app = VarKApproach(gPe[k], te, g_b[k], 16.0, 0.18, k_leg)
    if app.D > 0.45 * chord:
        lo, hi = 1e-4, 0.18
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if VarKApproach(gPe[k], te, g_b[k], 16.0, mid, k_leg).D > 0.45 * chord:
                hi = mid
            else:
                lo = mid
        app = VarKApproach(gPe[k], te, g_b[k], 16.0, lo, k_leg)
    gapps[k] = app
    print('galactic approach', k, 'k0', round(app.k0,4), 'k1', round(k_leg,4),
          'D_ly', round(app.D/LY,3), 'chord_ly', round(chord/LY,1))
    prev_exit = gPx[k]

# ---- Voyager 1 flyby geometry ----
# te_v: arrival heading (Pluto -> V1, near-radially outward from Sun).
# tx_v: te_v rotated 55 deg toward Proxima direction: arc large enough
# for a readable slow flyby, exit still sunward-looking enough that
# Voyager 1 + Sun share the leave-phase frame (sep ~55 deg, bisector
# aim), and the solar-lookback path only bends the remaining ~30 deg.
RF_V, MODEL_V_KM, ARC_V = 1.2, 0.29491, math.radians(55.0)  # probe2: model 294.91 m, 2.8 deg at 6 km -> 1.2 km for ~14 deg
te_v = norm(V1 - Px['pluto'])
_dir_prox_v = norm(P['proxima'] - V1)
tx_v = rotate(te_v, norm(np.cross(te_v, _dir_prox_v)), ARC_V)
m_v = norm(np.cross(te_v, tx_v)); ne_v = np.cross(te_v, m_v)
nx_v = np.cross(tx_v, m_v)
om_v = flyby_omega(ARC_V, 10.0)
fly_v = ArcFlyby(V1, ne_v, te_v, m_v, RF_V, ARC_V, omega=om_v)
Pe_v, Px_v = V1 + RF_V * ne_v, V1 + RF_V * nx_v
app_v = VarKApproach(Pe_v, te_v, RF_V, 22.0, K_APP, om_v[0])
print('voyager flyby arc_deg', round(math.degrees(ARC_V), 1),
      'omega', [round(x, 4) for x in om_v], 'T', round(fly_v.T, 3),
      'approach D_km', round(app_v.D, 1), 'v_start', round(app_v.v_start, 2),
      'entry_illum_dot', round(float(np.dot(ne_v, norm(-V1))), 3),
      'te_vs_antisun_deg', round(ang(te_v, norm(V1)), 2),
      'tx_vs_proxima_deg', round(ang(tx_v, _dir_prox_v), 2))

# ---- phase list: (name, T, pos_fn, desired) desired=(kind, centre_or_vec, switch_offsets)
# desired schedule entries: (t_offset_in_phase, centre_key_or_None, vec_or_None, rate_limited)
PH = []
CRUISE_INFO = []
def add(name, T, pos, sched):
    PH.append(dict(name=name, T=T, pos=pos, sched=sched))
CENTRE = dict(H); CENTRE.update(P); CENTRE['sol'] = np.zeros(3)
CENTRE['milkyway'] = MW; CENTRE['voyager1'] = V1; CENTRE['voyager2'] = V2
START_SKIP = 8.0  # earth approach already 8 s in: opening large sunlit disk
for i, k in enumerate(PLANETS):
    app, fly = apps[k], flies[k]
    if k == 'earth':
        add('earth_approach', app.T - START_SKIP,
            lambda t, app=app: app.pos(t + START_SKIP), [(0, 'earth', None, False)])
    else:
        add(f'{k}_approach', app.T, app.pos, [(0, k, None, False)])
    add(f'{k}_flyby', fly.T, fly.pos, [(0, k, None, False)])
    if i + 1 < len(PLANETS):
        nk = PLANETS[i + 1]
        # v10: earth flyby is time-warped to 12s, so actual exit speed is
        # fly.v_out * fly.T/12 (~4871), not fly.v_out (~8792). Use actual;
        # dep_slope 0.42 (earth only) keeps Earth ~1deg at lookback end.
        v0_cruise = fly.v_out * fly.T / 12.0 if k == 'earth' else fly.v_out
        st = Straight9(Px[k], apps[nk].Q, v0_cruise, apps[nk].v_start,
                       T_CRUISE, t_dep=6.0,
                       dep_slope=0.42 if k == 'earth' else 0.32,
                       t_peak=11.0, k_end=K_PLANET[nk])
        CRUISE_INFO.append(dict(leg=f'{k}->{nk}', T=T_CRUISE, v0=round(st.v0,1),
            v1=float(f'{st.v1:.6g}'), vmin=float(f'{st.vmin:.6g}'),
            vpeak=float(f'{st.vpeak:.6g}'), dep_used=st.dep_used,
            t_dep=round(st.t_dep,2), slope_min=round(st.slope_min,3),
            slope_max=round(st.slope_max,3)))
        print('cruise', k, '->', nk, 'L_km', round(st.L), 'v0', round(st.v0),
              'v1', round(st.v1), 'vpeak', round(st.vpeak), 'vmin', round(st.vmin),
              'dep_used', st.dep_used, 't_dep', round(st.t_dep,2),
              'slope', round(st.slope_min,3), round(st.slope_max,3))
        add(f'{k}_cruise', T_CRUISE, st.pos,
            [(0, k, None, False), (9.0, nk, None, True)])  # lookback 9s: prev planet smaller but still visible before turn
class LogLeg:
    """Straight A->B with log-uniform scale change: k(t)=dln(scale)/dt
    bump shape (node values, intermediate multiplier bisected so the
    ln integral is exact), endpoint speeds exact via k0/k1.
    mode 'approach': remaining+a = (L+a)exp(-int k), v = k(remaining+a)
    mode 'leave':    travelled+a = a exp(int k),     v = k(travelled+a)
    For Pluto->Voyager (154 AU/9 s) and Voyager leave (30 AU/9 s),
    where endpoint speeds are tiny vs L/T: scale changes by a similar
    factor each second instead of one compressed rush."""
    def __init__(self, A, B, T, a, node_t, node_k, mode):
        self.A, self.B, self.T, self.a, self.mode = A, B, T, a, mode
        self.d = norm(B - A); self.L = float(np.linalg.norm(B - A))
        self.dep_used, self.t_dep = 0.0, 0.0
        ts = np.linspace(0, T, 4001)
        base = np.exp(np.interp(ts, node_t, np.log(node_k)))
        w = np.interp(ts, node_t, [0.0] + [1.0] * (len(node_t) - 2) + [0.0])
        target = math.log((self.L + a) / a)
        lo, hi = 0.01, 20.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            rates = base * mid ** w
            cum = np.concatenate([[0], np.cumsum((rates[1:] + rates[:-1]) / 2 * np.diff(ts))])
            if cum[-1] < target:
                lo = mid
            else:
                hi = mid
        self.mult = 0.5 * (lo + hi)
        self.ts, self.ks = ts, base * self.mult ** w
        self.cum = np.concatenate([[0], np.cumsum((self.ks[1:] + self.ks[:-1]) / 2 * np.diff(ts))])
        if mode == 'approach':
            rem = (self.L + a) * np.exp(-self.cum) - a
            self.ss = self.L - rem
            self.vv = self.ks * (rem + a)
        else:
            self.ss = a * np.exp(self.cum) - a
            self.vv = self.ks * (self.ss + a)
        self.v0, self.v1 = float(self.vv[0]), float(self.vv[-1])
        self.vpeak, self.vmin = float(self.vv.max()), float(self.vv.min())
        sl = np.gradient(np.log(self.vv), ts)
        self.slope_min, self.slope_max = float(sl.min()), float(sl.max())
    def pos(self, t):
        s_ = float(np.interp(min(max(t, 0.0), self.T), self.ts, self.ss))
        return self.A + self.d * s_
    def speed(self, t):
        return float(np.interp(min(max(t, 0.0), self.T), self.ts, self.vv))

# ---- Voyager segment + solar lookback (v25) ----
# 389-398 departure: straight Pluto exit -> Voyager approach start Q
# (154.6 AU in 9 s, ln-speed profile, seams = Pluto flyby exit /
# approach start speeds exactly). Aim Pluto 1.5 s then turn to V1.
_L_dep = float(np.linalg.norm(app_v.Q - Px['pluto']))
dep_v = LogLeg(Px['pluto'], app_v.Q, 9.0, app_v.D + RF_V,
               [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
               [flies['pluto'].v_out / (_L_dep + app_v.D + RF_V),
                2e-6, 2e-5, 0.001, 0.08, 1.2, 4.5, 4.5, 1.2, K_APP],
               'approach')
CRUISE_INFO.append(dict(leg='pluto->voyager1', T=9.0, v0=round(dep_v.v0, 1),
    v1=float(f'{dep_v.v1:.6g}'), vmin=float(f'{dep_v.vmin:.6g}'),
    vpeak=float(f'{dep_v.vpeak:.6g}'), dep_used=dep_v.dep_used,
    t_dep=round(dep_v.t_dep, 2), slope_min=round(dep_v.slope_min, 3),
    slope_max=round(dep_v.slope_max, 3)))
print('voyager departure L_AU', round(dep_v.L / AU, 2), 'v0', round(dep_v.v0),
      'v1', round(dep_v.v1, 1), 'vpeak', f'{dep_v.vpeak:.4g}',
      'slope', round(dep_v.slope_min, 3), round(dep_v.slope_max, 3))
add('voyager1_departure', 9.0, dep_v.pos,
    [(0, 'pluto', None, False), (1.0, 'voyager1', None, True)])
add('voyager1_approach', 22.0, app_v.pos, [(0, 'voyager1', None, False)])
add('voyager1_flyby', fly_v.T, fly_v.pos, [(0, 'voyager1', None, False)])
# solar lookback path: blend of exit ray (start, velocity along tx_v)
# into radial log-recede dir0->dir1 (end at Proxima approach Q with
# velocity along dir1 ~ approach tangent). R(t) log shape from
# R0=|p_sol0| (~192 AU) to R1=|Q|; lookback rates ~0.05/s keep orbits
# shrinking continuously (R ~600 AU at turn), turn/align rates raised
# so the ln integral is exact with shape multiplier ~1.
class SolarShape:
    def __init__(self, s0, s1, T, node_t, node_rate):
        self.s0, self.s1, self.T = s0, s1, T
        ts = np.linspace(0, T, 4001)
        base = np.exp(np.interp(ts, node_t, np.log(node_rate)))
        w = np.interp(ts, node_t, [0.0] + [1.0] * (len(node_t) - 2) + [0.0])
        target = math.log(s1 / s0)
        lo, hi = 0.01, 10.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            rates = base * mid ** w
            cum = np.concatenate([[0], np.cumsum((rates[1:] + rates[:-1]) / 2 * np.diff(ts))])
            if cum[-1] < target:
                lo = mid
            else:
                hi = mid
        self.mult = 0.5 * (lo + hi)
        self.ts = ts
        self.rates = base * self.mult ** w
        self.cum = np.concatenate([[0], np.cumsum((self.rates[1:] + self.rates[:-1]) / 2 * np.diff(ts))])
    def s_of(self, t):
        return self.s0 * math.exp(float(np.interp(min(max(t, 0.0), self.T), self.ts, self.cum)))
    def dlnr_dt(self, t):
        return float(np.interp(min(max(t, 0.0), self.T), self.ts, self.rates))
T_SOL = 44.0
L_LEAVE = 30.0 * AU
p_sol0 = Px_v + tx_v * L_LEAVE
q_prox = gapps['proxima'].Q
R0_sol, R1_sol = float(np.linalg.norm(p_sol0)), float(np.linalg.norm(q_prox))
dir0_sol, dir1_sol = p_sol0 / R0_sol, q_prox / R1_sol
THETA_sol = math.radians(ang(dir0_sol, dir1_sol))
axis_sol = norm(np.cross(dir0_sol, dir1_sol))
RATE0_SOL = 0.028
sol_shape = SolarShape(R0_sol, R1_sol, T_SOL,
                       [0, 5, 6, 8, 12, 16, 20, 24, 28, 31, 34, 36, 38, 40, 41.5, 42.5, 44],
                       [RATE0_SOL, 0.035, 0.045, 0.05, 0.052, 0.052,
                        0.05, 0.07, 0.30, 0.52, 0.60, 0.48, 0.24,
                        0.06, 0.003, 0.00003,
                        gapps['proxima'].v_start / R1_sol])
def sol_pos(t):
    R = sol_shape.s_of(t)
    ray = p_sol0 + tx_v * (R - R0_sol)
    u = gen_v9.smooth(min(max(t / 38.0, 0.0), 1.0))
    radial = R * rotate(dir0_sol, axis_sol, u * THETA_sol)
    w = gen_v9.smooth(min(max(t / 20.0, 0.0), 1.0))
    return ray * (1.0 - w) + radial * w
print('solar shape mult', round(sol_shape.mult, 4),
      'R0_AU', round(R0_sol / AU, 1), 'R24_AU', round(sol_shape.s_of(24) / AU, 1),
      'theta_deg', round(math.degrees(THETA_sol), 2),
      'rate0', round(sol_shape.dlnr_dt(0), 4), 'rate_end', sol_shape.dlnr_dt(T_SOL),
      'sol_pos_end_err_km', float(np.linalg.norm(sol_pos(T_SOL) - q_prox)))
# 430-439 leave: straight along tx_v, v1 = lookback start speed
# RATE0*R0 exactly; aim bisector(V1,Sun) 6 s (both in frame), then Sun.
leave_v = LogLeg(Px_v, p_sol0, 9.0, RF_V,
                 [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
                 [fly_v.v_out / RF_V, 0.2, 0.35, 0.8, 2.2, 4.5, 4.5, 2.2,
                  0.7, RATE0_SOL * R0_sol / (L_LEAVE + RF_V)],
                 'leave')
CRUISE_INFO.append(dict(leg='voyager1->solar_lookback', T=9.0,
    v0=float(f'{leave_v.v0:.6g}'), v1=float(f'{leave_v.v1:.6g}'),
    vmin=float(f'{leave_v.vmin:.6g}'), vpeak=float(f'{leave_v.vpeak:.6g}'),
    dep_used=leave_v.dep_used, t_dep=round(leave_v.t_dep, 2),
    slope_min=round(leave_v.slope_min, 3), slope_max=round(leave_v.slope_max, 3)))
print('voyager leave L_AU', round(leave_v.L / AU, 2), 'v0', round(leave_v.v0, 3),
      'v1', f'{leave_v.v1:.4g}', 'vpeak', f'{leave_v.vpeak:.4g}',
      'slope', round(leave_v.slope_min, 3), round(leave_v.slope_max, 3))
_p_leave_mid = leave_v.pos(3.0)
bis_v = norm(norm(V1 - _p_leave_mid) + norm(-_p_leave_mid))
add('voyager1_leave', 9.0, leave_v.pos,
    [(0, 'voyager1', bis_v, False), (5.0, 'sol', None, True)])
add('solar_lookback', T_SOL, sol_pos,
    [(0, 'sol', None, False), (24.0, 'proxima', None, True)])
prev_exit, v_prev = gPx['proxima'], None
for i, (k, Rvis, Tfly) in enumerate(GAL):
    if i > 0:
        pk = GAL[i - 1][0]
        turn = ang(gtx[pk], gte[k])
        T_cr = 30.0  # v10: lookback 10s + turn/align 20s at 12deg/s
        st = Straight9(gPx[pk], gapps[k].Q, gflies[pk].v_out,
                       gapps[k].v_start, T_cr, t_dep=5.0, dep_slope=0.30,
                       t_peak=11.0, k_end=gapps[k].k)
        CRUISE_INFO.append(dict(leg=f'{pk}->{k}', T=T_cr, v0=float(f'{st.v0:.6g}'),
            v1=float(f'{st.v1:.6g}'), vmin=float(f'{st.vmin:.6g}'),
            vpeak=float(f'{st.vpeak:.6g}'), dep_used=st.dep_used,
            t_dep=round(st.t_dep,2), slope_min=round(st.slope_min,3),
            slope_max=round(st.slope_max,3)))
        add(f'{k}_cruise', T_cr, st.pos,
            [(0, pk, None, False), (10.0, k, None, True)])
    add(f'{k}_approach', gapps[k].T, gapps[k].pos, [(0, k, None, False)])
    add(f'{k}_flyby', Tfly, gflies[k].pos, [(0, k, None, False)])
# MW recede + universe: one ray
T_MW, T_UNI = 55.0, 150.0
p_gal_exit = gPx['galcenter']
r_gal_exit = float(np.linalg.norm(p_gal_exit - MW))
mw_shape = LogShape(r_gal_exit, 3.0e6 * LY, T_MW,
                    [0, 8, 20, 35, 55],
                    [gflies['galcenter'].v_out / r_gal_exit, 0.16, 0.22, 0.14, 0.05])
u_mw_end = mw_shape.s_of(T_MW) - r_gal_exit
add('mw_recede', T_MW,
    lambda t: p_gal_exit + E_OUT * (mw_shape.s_of(t) - r_gal_exit),
    [(0, 'milkyway', None, False)])
R_STOP = 5500.0 * 3.0857e19  # km; ~179.4亿光年 from Milky Way; 15-mag lookback galaxy field still fills frame (465亿光年 lookback is black in-engine)
uni_shape = LogShape(3.0e6 * LY, R_STOP, T_UNI,
                     [0, 20, 50, 90, 120, 150],
                     [mw_shape.dlnr_dt(T_MW) * 0.84, 0.16, 0.11, 0.045, 0.01, 0.0])  # keep v21 entry-shape factor 0.84; larger ln-ratio raises entry dlnr/dt ~3.8%, closer to MW-recede seam speed; taper to 0
p_uni_start = p_gal_exit + E_OUT * u_mw_end
add('universe_recede', T_UNI,
    lambda t: p_uni_start + E_OUT * (uni_shape.s_of(t) - 3.0e6 * LY),
    [(0, 'milkyway', None, False)])  # aim target milkyway (v23 aim overridden below)
p_end = p_uni_start + E_OUT * (uni_shape.s_of(T_UNI) - 3.0e6 * LY)
add('universe_hold', 6.0, lambda t: p_end, [(0, 'milkyway', None, False)])
# ---分尺度时长表 time-warp---
# v10: galactic cruise30/approach16/flyby16 built directly, no warp.
# v13: solar lookback 44s built directly, no warp. MW/universe unchanged.
WARP={'earth_approach':10,'earth_flyby':12,'mw_recede':75,'universe_recede':180,'universe_hold':30}
for ph in PH:
    if ph['name'] in WARP:
        T0,T1=ph['T'],WARP[ph['name']]; f=ph['pos']
        ph['pos']=(lambda f,T0,T1: (lambda t: f(t*T0/T1)))(f,T0,T1)
        ph['sched']=[(off*T1/T0,k,v,rl) for off,k,v,rl in ph['sched']]
        ph['T']=T1
t_acc = 0.0
for ph in PH:
    ph['t0'] = t_acc; t_acc += ph['T']
TOTAL = t_acc
def pos_at(tg):
    for ph in PH:
        if tg < ph['t0'] + ph['T'] - 1e-9:
            return ph, ph['pos'](tg - ph['t0'])
    return PH[-1], PH[-1]['pos'](PH[-1]['T'])
# desired schedule global
sched = []
for ph in PH:
    for off, key, vec, rl in ph['sched']:
        sched.append((ph['t0'] + off, key, vec, rl, ph['name']))
sched.sort()
def desired_at(tg, p):
    cur = sched[0]
    for s in sched:
        if tg >= s[0] - 1e-9:
            cur = s
    _, key, vec, rl, _ = cur
    des = norm(vec) if vec is not None else norm(CENTRE[key] - p)
    return des, key, rl, vec
# ---- sample knots, global camera ----
DT = 0.1; MAX_RATE = math.radians(12.0)
def rotate_toward(a, b, max_ang):
    an = math.acos(max(-1, min(1, float(np.dot(a, b)))))
    if an < 1e-9 or an <= max_ang:
        return b.copy()
    axis = np.cross(a, b); n = np.linalg.norm(axis)
    axis = axis / n if n > 1e-9 else norm(np.cross(a, ECL_N))
    return rotate(a, axis, max_ang)
rows = []; aim = None; up = ECL_N.copy(); prev_q = None; prev_aim = None; cruise_turn=[False]; prev_key=[None]
n = int(round(TOTAL / DT))
for i in range(n + 1):
    tg = i * DT
    ph, p = pos_at(tg)
    des, key, rl, des_vec = desired_at(tg, p)
    if key!=prev_key[0] and rl: cruise_turn[0]=True
    prev_key[0]=key
    if aim is None: aim=des.copy()
    else:
        aim=rotate_toward(aim,des,(MAX_RATE if cruise_turn[0] else math.radians(40))*DT)
        if cruise_turn[0] and math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,des))))))<1: cruise_turn[0]=False
    if prev_aim is not None:
        # parallel transport up by aim rotation
        ax = np.cross(prev_aim, aim); an = np.linalg.norm(ax)
        if an > 1e-9:
            up = rotate(up, ax / an,
                        math.acos(max(-1, min(1, float(np.dot(prev_aim, aim))))))
    up = up - aim * float(np.dot(up, aim))
    if np.linalg.norm(up) < 1e-6:
        up = np.cross(aim, [1, 0, 0])
    up = norm(up)
    q = quat_from_aim(aim, up)
    if prev_q is not None and float(np.dot(prev_q, q)) < 0:
        q = -q
    prev_q = q.copy(); prev_aim = aim.copy()
    off = math.degrees(math.acos(max(-1, min(1, float(np.dot(aim, des))))))
    rows.append(dict(t=round(tg, 3), phase=ph['name'], target=key,
                     pos_km=p, pos_pc=(p / PC).tolist(),
                     quat=[float(x) for x in q], aim=aim, up=up,
                     offset_deg=off, rate_limited=rl, des_vec=des_vec))

# --- opening Earth-Moon prepend 24s (v10: Moon 0-8, turn 8-14, slow lock 14-24) ---
moon=np.array([-23959468.48693307,-10403829.868924007,-147038456.08585173])  # already rel Sol centre (v4 probe); do NOT subtract sol again
earth_c=H['earth']; sun_dir=norm(-earth_c); md=norm(moon-earth_c)
perp_sun=norm(sun_dir-md*float(np.dot(sun_dir,md)))
side=norm(np.cross(sun_dir,norm(H['mars']-earth_c)))
p0=rows[0]['pos_km'].copy()
v_app=(rows[1]['pos_km']-rows[0]['pos_km'])/DT
# Waypoints: W0 close to Moon (distM~43k, Moon ~4.7deg, Earth-Moon sep~14.6deg),
# W1 slow outward drift by t=8 (both bodies stay in frame, bisector aim),
# W2 mid-course, end at original Earth-approach entry p0 with approach velocity.
W0=earth_c+md*410000+perp_sun*12000
W1=earth_c+md*440000+perp_sun*30000
W2=W1+(p0-W1)*0.5+perp_sun*30000+side*15000
OW=[W0,W1,W2,p0]; OT=[0.0,8.0,15.0,24.0]
drift=norm(W1-W0)
OV=[drift*2500.0, drift*4500.0, norm(p0-W2)*16000.0, v_app]
def hermite(pa,va,pb,vb,T,u):
    return ((2*u**3-3*u**2+1)*pa + (u**3-2*u**2+u)*T*va
            + (-2*u**3+3*u**2)*pb + (u**3-u**2)*T*vb)
def opening_pos(t):
    for j in range(3):
        if t<=OT[j+1] or j==2:
            u=min(max((t-OT[j])/(OT[j+1]-OT[j]),0.0),1.0)
            return hermite(OW[j],OV[j],OW[j+1],OV[j+1],OT[j+1]-OT[j],u)
def opening_des(t,p):
    # bisector 0-8, ease-out smoothstep blend to Earth 8-14, Earth locked after
    uu=min(1,max(0,(t-8)/6)); uu=uu*uu*(3-2*uu); uu=uu*(2-uu)
    bis=norm(norm(earth_c-p)+norm(moon-p))
    return norm(bis*(1-uu)+norm(earth_c-p)*uu)
open_rows=[]; full_up=rows[0]['up'].copy(); prev_qo=None
aim_prev=None; up_prev=None; aim_prev_before=None
for i in range(240):
    t=i*0.1; p=opening_pos(t); des_o=opening_des(t,p)
    aim_o=des_o if aim_prev is None else rotate_toward(aim_prev,des_o,math.radians(12)*0.1)
    aim_prev=aim_o.copy()
    if up_prev is None:
        up_o=norm(ECL_N-aim_o*float(np.dot(ECL_N,aim_o)))
    else:
        ax=np.cross(aim_prev_before,aim_o); an=np.linalg.norm(ax)
        up_o=rotate(up_prev,ax/an,math.acos(max(-1,min(1,float(np.dot(aim_prev_before,aim_o)))))) if an>1e-9 else up_prev
        up_o=norm(up_o-aim_o*float(np.dot(up_o,aim_o)))
    # blend up to main-timeline up over last 6 s to avoid roll jump at join
    bu=min(1,max(0,(t-18)/6)); bu=bu*bu*(3-2*bu)
    up_t=norm(full_up-aim_o*float(np.dot(full_up,aim_o)))
    if np.linalg.norm(up_t)>0.5:
        up_o=norm(up_o*(1-bu)+up_t*bu); up_o=norm(up_o-aim_o*float(np.dot(up_o,aim_o)))
    aim_prev_before=aim_o.copy(); up_prev=up_o.copy(); q=quat_from_aim(aim_o,up_o)
    if prev_qo is not None and float(np.dot(prev_qo,q))<0:q=-q
    prev_qo=q.copy()
    open_rows.append(dict(t=t,phase='opening_earthmoon',target='earth',pos_km=p,pos_pc=(p/PC).tolist(),quat=[float(x) for x in q],aim=aim_o,up=up_o,offset_deg=0,rate_limited=False))
for r in rows: r['t']=round(r['t']+24,3)
rows=open_rows+rows; TOTAL+=24
for a,b in zip(rows,rows[1:]):
    if float(np.dot(a['quat'],b['quat']))<0: b['quat']=[-x for x in b['quat']]
CENTRE['moon']=moon
# --- global camera recompute across opening+main (continuous aim/up) ---
aim=None; up=ECL_N.copy(); prev_aim=None; prev_q=None; turning=False; prev_tgt=None
for r in rows:
    p=r['pos_km']; t=r['t']
    if t<24:
        des=opening_des(t,p); rl=False
    elif r['phase'] == 'voyager1_leave' and t < 435.0:
        # live bisector(Voyager1, Sun), blended from V1 centre over 5 s
        _bis = norm(norm(CENTRE['voyager1'] - p) + norm(-p))
        _u = gen_v9.smooth(min(max((t - 430.0) / 5.0, 0.0), 1.0))
        des = norm(norm(CENTRE['voyager1'] - p) * (1 - _u) + _bis * _u)
        rl = r['rate_limited']
    elif r.get('des_vec') is not None:
        des=norm(r['des_vec']); rl=r['rate_limited']
    elif r['target'] is None:
        des=E_OUT.copy(); rl=True
    else:
        des=norm(CENTRE[r['target']]-p); rl=r['rate_limited']
    if r['target']!=prev_tgt and rl: turning=True
    prev_tgt=r['target']
    if aim is None: aim=des.copy()
    else:
        if t < 24:
            lim_deg = 12
        elif r['phase'] == 'voyager1_departure':
            lim_deg = 18  # Pluto lookback -> Voyager 1 turn inside 9 s
        elif r['phase'] == 'voyager1_leave':
            lim_deg = 16  # bisector -> Sun
        elif r['phase'] == 'solar_lookback':
            # v13: lookback aim cap 16 (departure bearing swings fast);
            # turn to Proxima cap 20 so 176 deg completes inside 24-34 s
            lim_deg = 20 if r['target'] == 'proxima' else 16
        elif turning and r['phase'].endswith('_cruise') and r['phase'].split('_')[0] in PLANETS:
            lim_deg = 16
        else:
            lim_deg = 12 if turning else 40
        lim=math.radians(lim_deg)
        aim=rotate_toward(aim,des,lim*DT)
        if turning and math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,des))))))<1: turning=False
    if prev_aim is not None:
        ax=np.cross(prev_aim,aim); an=np.linalg.norm(ax)
        if an>1e-9: up=rotate(up,ax/an,math.acos(max(-1,min(1,float(np.dot(prev_aim,aim))))))
    up=up-aim*float(np.dot(up,aim))
    if np.linalg.norm(up)<1e-6: up=np.cross(aim,[1,0,0])
    up=norm(up); q=quat_from_aim(aim,up)
    if prev_q is not None and float(np.dot(prev_q,q))<0:q=-q
    prev_q=q.copy(); prev_aim=aim.copy()
    r['aim']=aim.copy(); r['up']=up.copy(); r['quat']=[float(x) for x in q]
    r['offset_deg']=math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,des))))))

# --- v25 universe aim (v23 + 50 s): turn 962-982 smoothstep slerp lookback->velocity,
# forward 982-1142, stop, 1142-1160 smoothstep slerp velocity->lookback
# (Milky Way), 1160-1172 stationary lookback over whole flown universe.
# Positions/timing unchanged. Up parallel-transported from t=962 state.
def _slerp_dir(a, b, u, ref=None):
    # rotate a toward b about fixed axis; antipodal-safe (slerp formula
    # flips plane at midpoint when a ~ -b, as in universe turns)
    a, b = norm(a), norm(b)
    d = float(np.clip(np.dot(a, b), -1, 1)); an = math.acos(d)
    if an < 1e-9: return a.copy()
    ax = np.cross(a, b)
    if np.linalg.norm(ax) < 1e-6:
        ax = np.cross(a, ref if ref is not None else np.array([0.0, 0.0, 1.0]))
        if np.linalg.norm(ax) < 1e-9: ax = np.cross(a, np.array([0.0, 1.0, 0.0]))
    return rotate(a, norm(ax), u * an)
_pos_by_t = {round(r['t'],3): r['pos_km'] for r in rows}
def _vel_dir(t):
    a = _pos_by_t[round(max(962.0, t-2.0),3)]
    b = _pos_by_t[round(min(1142.0, t+2.0),3)]
    if np.linalg.norm(b-a) == 0:
        a, b = _pos_by_t[1140.0], _pos_by_t[1142.0]
    return norm(b-a)
_r912 = [r for r in rows if abs(r['t']-962.0) < 1e-9][0]
_up_u = _r912['up'].copy(); _prev_aim_u = _r912['aim'].copy(); _prev_q_u = np.array(_r912['quat'], float)
for r in rows:
    if r['t'] <= 962.0: continue
    look = norm(CENTRE['milkyway'] - r['pos_km']); fwd = _vel_dir(r['t'])
    if r['t'] >= 1160.0:
        aim_u = look
    elif r['t'] >= 1142.0:
        u = (r['t']-1142.0)/18.0; u = u*u*(3-2*u)
        aim_u = _slerp_dir(fwd, look, u, _r912['up'])
    elif r['t'] >= 982.0:
        aim_u = fwd
    else:
        u = (r['t']-962.0)/20.0; u = u*u*(3-2*u)
        aim_u = _slerp_dir(look, fwd, u, _r912['up'])
    ax = np.cross(_prev_aim_u, aim_u); an = np.linalg.norm(ax)
    if an > 1e-9:
        _up_u = rotate(_up_u, ax/an, math.acos(max(-1,min(1,float(np.dot(_prev_aim_u, aim_u))))))
    _up_u = norm(_up_u - aim_u*float(np.dot(_up_u, aim_u)))
    q_u = quat_from_aim(aim_u, _up_u)
    if float(np.dot(_prev_q_u, q_u)) < 0: q_u = -q_u
    _prev_q_u = q_u.copy(); _prev_aim_u = aim_u.copy()
    r['aim'] = aim_u.copy(); r['up'] = _up_u.copy()
    r['quat'] = [float(x) for x in q_u]
    r['offset_deg'] = math.degrees(math.acos(max(-1,min(1,float(np.dot(aim_u, fwd))))))
# speeds / rates audit
for a, b in zip(rows, rows[1:]):
    a['speed_km_s'] = float(np.linalg.norm(b['pos_km'] - a['pos_km']) / DT)
    a['quat_rate'] = math.degrees(2 * math.acos(min(1, abs(float(np.dot(a['quat'], b['quat'])))))) / DT
rows[-1]['speed_km_s'] = rows[-2]['speed_km_s']; rows[-1]['quat_rate'] = 0.0
# per-phase audit
phase_audit = []
for ph in PH:
    rs = [r for r in rows if ph['t0'] + 24 - 1e-9 <= r['t'] < ph['t0'] + 24 + ph['T'] - 1e-9]
    if not rs:
        continue
    cruise = 'cruise' in ph['name'] or ph['name'] in ('solar_lookback',)
    phase_audit.append(dict(
        name=ph['name'], t0=round(ph['t0'] + 24, 1), T=round(ph['T'], 1),
        max_offset_deg=round(max(r['offset_deg'] for r in rs), 2),
        end_offset_deg=round(rs[-1]['offset_deg'], 3),
        max_quat_rate=round(max(r['quat_rate'] for r in rs), 2),
        min_speed_km_s=float(f"{min(r['speed_km_s'] for r in rs):.4g}"),
        max_speed_km_s=float(f"{max(r['speed_km_s'] for r in rs):.4g}")))
solar_audit = []
for k in PLANETS:
    gm = geom[k]
    solar_audit.append(dict(
        planet=k, arc_deg=round(math.degrees(flies[k].arc), 1),
        turn_deg=round(ang(gm['te'], gm['tx']), 1),
        entry_illum_pct=round(50 * (1 + float(np.dot(gm['ne'], gm['s']))), 1),
        exit_sun_dot=round(float(np.dot(gm['nx'], gm['s'])), 3),
        flyby_T=round(flies[k].T, 1)))
gal_audit = []
for i, (k, Rvis, Tfly) in enumerate(GAL):
    gal_audit.append(dict(
        target=k, leg_ly=round(legs[k] / LY, 1),
        turn_deg=round(ang(gte[k], gtx[k]), 1),
        flyby_offset_ly=round(g_b[k] / LY, 3),
        r_min_ly=round(gflies[k].r_min / LY, 3),
        approach_T=round(gapps[k].T, 1)))
turn_mono = True; worst = 0.0
for a, b in zip(rows, rows[1:]):
    if b['rate_limited'] and a['target'] == b['target']:
        worst = max(worst, b['offset_deg'] - a['offset_deg'])
        if b['offset_deg'] > a['offset_deg'] + 0.05:
            turn_mono = False
sol_ph = [p for p in PH if p['name'] == 'solar_lookback'][0]
sol_dist = {str(s_): round(float(np.linalg.norm(
    [r for r in rows if abs(r['t'] - (sol_ph['t0'] + 24 + s_)) < 0.051][0]['pos_km'])) / AU, 1)
    for s_ in (0, 6, 12, 18, 24, 34, 44)}
# ---- v13 checks ----
def row_at(tt):
    return min(rows, key=lambda r: abs(r['t'] - tt))
def ang_diam(radius, dist):
    return round(math.degrees(2 * math.atan(radius / dist)), 3)
def aim_off(r, centre):
    return round(math.degrees(math.acos(max(-1, min(1, float(np.dot(
        r['aim'], norm(centre - r['pos_km']))))))), 2)
opening_check = []
for tt in (0, 4, 6, 8, 12, 14, 18, 24):
    r = row_at(tt); p = r['pos_km']
    opening_check.append(dict(t=tt,
        distE_km=round(float(np.linalg.norm(p - earth_c))),
        distM_km=round(float(np.linalg.norm(p - moon))),
        moon_ang_deg=ang_diam(1737.4, float(np.linalg.norm(p - moon))),
        earth_ang_deg=ang_diam(gen_v9.PRAD['earth'], float(np.linalg.norm(p - earth_c))),
        earth_off_deg=aim_off(r, earth_c), moon_off_deg=aim_off(r, moon),
        speed_km_s=round(r['speed_km_s'], 1)))
seam_check = {}
for nm in ('earth_flyby', 'earth_cruise', 'mars_approach', 'mars_flyby',
           'pluto_flyby', 'voyager1_departure', 'voyager1_approach',
           'voyager1_flyby', 'voyager1_leave', 'solar_lookback',
           'proxima_approach', 'proxima_flyby', 'orion_cruise', 'orion_approach',
           'orion_flyby', 'horsehead_cruise', 'horsehead_approach', 'horsehead_flyby',
           'lagoon_cruise', 'lagoon_approach', 'lagoon_flyby', 'eagle_cruise',
           'eagle_approach', 'eagle_flyby', 'omega_cruise', 'omega_approach',
           'omega_flyby', 'galcenter_cruise', 'galcenter_approach', 'galcenter_flyby'):
    ph = [x for x in PH if x['name'] == nm][0]
    tb = ph['t0'] + 24 + ph['T']
    va, vb = row_at(tb - 0.1)['speed_km_s'], row_at(tb)['speed_km_s']
    seam_check[nm + '_exit'] = dict(t=round(tb, 1),
        v_before=float(f'{va:.6g}'), v_after=float(f'{vb:.6g}'),
        ratio=round(vb / va, 3))
planet_app_ang = {}
for k in PLANETS[1:]:
    ph = [x for x in PH if x['name'] == f'{k}_approach'][0]
    for lab, tt in (('start', ph['t0'] + 24), ('mid', ph['t0'] + 24 + 11),
                    ('end', ph['t0'] + 24 + 22)):
        r = row_at(tt)
        planet_app_ang.setdefault(k, {})[lab] = ang_diam(
            gen_v9.PRAD[k], float(np.linalg.norm(r['pos_km'] - H[k])))
sol_t0 = sol_ph['t0'] + 24  # 439 in v25
solar_check = dict(
    t0=sol_t0, T=T_SOL, aim_switch_offsets=dict(sol=0.0, proxima=24.0),
    shape_mult=round(sol_shape.mult, 4),
    dist_from_sun_AU={str(s_): round(float(np.linalg.norm(row_at(sol_t0 + s_)['pos_km'])) / AU, 3)
                      for s_ in (0, 6, 12, 18, 24, 34, 44)},
    # Solar System angular extent: Neptune orbit diameter (60.2 AU) as seen from ship
    neptune_orbit_ang_deg={str(s_): round(math.degrees(2 * math.atan(
        30.1 * AU / float(np.linalg.norm(row_at(sol_t0 + s_)['pos_km'])))), 4)
        for s_ in (0, 6, 12, 18, 24, 34, 44)},
    offset_to_proxima_deg={str(s_): round(row_at(sol_t0 + s_)['offset_deg'], 3)
                           for s_ in (24, 29, 34, 39, 44)},
    max_quat_rate_turn_24_34=round(max(r['quat_rate'] for r in rows
                                       if sol_t0 + 24 <= r['t'] < sol_t0 + 34), 2),
    max_quat_rate_lookback_0_24=round(max(r['quat_rate'] for r in rows
                                          if sol_t0 <= r['t'] < sol_t0 + 24), 2),
    max_quat_rate_align_34_44=round(max(r['quat_rate'] for r in rows
                                        if sol_t0 + 34 <= r['t'] < sol_t0 + 44), 2),
    max_quat_rate_solar_segment=round(max(r['quat_rate'] for r in rows
                                          if sol_t0 <= r['t'] < sol_t0 + 44), 2),
    orbit_commands=dict(
        ships_on_at_full_t=398.0, on_at_full_t=sol_t0, off_at_full_t=sol_t0 + 24.0,
        ships_on=['Set ShowOrbitsShips true', 'Show Orbits'],
        on=['Set ShowOrbitsPlanets true', 'Set ShowOrbitsDwarfPlanets true', 'Show Orbits'],
        off=['Hide Orbits', 'Set ShowOrbitsPlanets false',
             'Set ShowOrbitsDwarfPlanets false', 'Set ShowOrbitsShips false'],
        note='ship orbits 398-463 (approach/flyby/leave/lookback), planet+dwarf orbits 439-463 only; moons/asteroid orbit classes stay false'))
v25_checks = dict(
    solar=solar_check,
    planet_rf={k: dict(rf_km=round(RF[k],1), rf_over_R=round(RF[k]/gen_v9.PRAD[k],3),
                       factor=RF_FACTOR[k],
                       ang_deg=ang_diam(gen_v9.PRAD[k], RF[k])) for k in PLANETS},
    opening=opening_check,
    opening_max_quat_rate=round(max(r['quat_rate'] for r in rows if r['t'] < 24), 2),
    opening_join_speed_ratio=round(row_at(24)['speed_km_s'] / row_at(23.9)['speed_km_s'], 3),
    earth_at_turn_start_55=dict(
        dist_km=round(float(np.linalg.norm(row_at(55)['pos_km'] - earth_c))),
        ang_deg=ang_diam(gen_v9.PRAD['earth'],
                         float(np.linalg.norm(row_at(55)['pos_km'] - earth_c)))),
    earth_flyby_ang_deg=ang_diam(gen_v9.PRAD['earth'], RF['earth']),
    planet_approach_ang_deg=planet_app_ang,
    seams=seam_check, cruises=CRUISE_INFO,
    galactic_approach_k={k: dict(k0=round(gapps[k].k0, 4),
                                 k1=round(gapps[k].k1, 4),
                                 D_ly=round(gapps[k].D / LY, 3)) for k, _, _ in GAL})

v25_checks['universe_forward'] = dict(
    turn_window_s=[962.0, 982.0],
    forward_window_s=[982.0, 1142.0],
    turnback_window_s=[1142.0, 1160.0],
    lookback_hold_s=[1160.0, 1172.0],
    aim_vs_velocity_deg={str(tt): round(math.degrees(math.acos(max(-1,min(1,float(np.dot(row_at(tt)['aim'], _vel_dir(tt))))))), 2)
                         for tt in (962, 970, 972, 980, 982, 1050, 1142, 1151, 1160, 1172)},
    aim_vs_milkyway_deg={str(tt): round(math.degrees(math.acos(max(-1,min(1,float(np.dot(row_at(tt)['aim'], norm(CENTRE['milkyway'] - row_at(tt)['pos_km']))))))), 2)
                         for tt in (982, 1142, 1151, 1160, 1172)},
    max_quat_rate_turn_deg_s=round(max(r['quat_rate'] for r in rows
                                       if 962 <= r['t'] < 982), 2),
    max_quat_rate_turnback_deg_s=round(max(r['quat_rate'] for r in rows
                                           if 1142 <= r['t'] < 1160), 2),
    galaxy_brightness=dict(header='GalaxyMagnLimit 10 / AutoGalaxyMagnitude true',
                           from_962s='GalaxyMagnLimit 15 / AutoGalaxyMagnitude false',
                           note='universe segment only; other segments unchanged'),
    endpoint=dict(dist_mpc=round(float(np.linalg.norm(rows[-1]['pos_km'] - CENTRE['milkyway'])) / 3.0857e19, 1),
                  dist_yi_ly=round(float(np.linalg.norm(rows[-1]['pos_km'] - CENTRE['milkyway'])) / LY / 1e8, 1),
                  frac_observable_radius=round(float(np.linalg.norm(rows[-1]['pos_km'] - CENTRE['milkyway'])) / LY / 465e8, 3),
                  observable_radius_yi_ly=465.0,
                  ending_waypoint=None,
                  note='stop at 5500 Mpc (~179.4亿光年) so 15-mag lookback galaxy field fills frame; 465亿光年 is observable radius, not the stop point',
                  speed_1142_km_s=row_at(1142)['speed_km_s']),
    omega_name='欧米伽星团')
# ---- v25 voyager audit ----
def _sep(p, a, b):
    return round(math.degrees(math.acos(max(-1, min(1, float(np.dot(
        norm(a - p), norm(b - p))))))), 2)
_label_centres = dict(sol=np.zeros(3), jupiter=H['jupiter'], saturn=H['saturn'],
                      uranus=H['uranus'], neptune=H['neptune'], pluto=H['pluto'],
                      voyager1=V1, voyager2=V2)
label_sep = {}
for tt in (439, 445, 451, 457, 463):
    r = row_at(tt); p = r['pos_km']
    pairs = sorted((_sep(p, _label_centres[a], _label_centres[b]), a, b)
                   for i, a in enumerate(_label_centres)
                   for b in list(_label_centres)[i + 1:])
    label_sep[str(tt)] = dict(
        dist_sun_AU=round(float(np.linalg.norm(p)) / AU, 1),
        sep_from_sun_deg={k: _sep(p, v, np.zeros(3))
                          for k, v in _label_centres.items() if k != 'sol'},
        min_pairs=[list(x) for x in pairs[:4]],
        aim_off_voyager1_deg=aim_off(r, V1), aim_off_voyager2_deg=aim_off(r, V2))
v25_checks['voyager'] = dict(
    centres_km=dict(voyager1=V1.tolist(), voyager2=V2.tolist()),
    dist_sun_AU=dict(voyager1=round(float(np.linalg.norm(V1)) / AU, 3),
                     voyager2=round(float(np.linalg.norm(V2)) / AU, 3)),
    pluto_to_voyager1_AU=round(float(np.linalg.norm(V1 - H['pluto'])) / AU, 2),
    flyby=dict(closest_km=RF_V, arc_deg=round(math.degrees(ARC_V), 1), T_s=10.0,
               omega_rad_s=[round(x, 4) for x in om_v],
               model_measured_km=MODEL_V_KM,
               model_ang_deg_closest=ang_diam(MODEL_V_KM / 2, RF_V),
               model_ang_deg_approach_start=ang_diam(MODEL_V_KM / 2, app_v.D + RF_V),
               approach_D_km=round(app_v.D, 1),
               approach_v_start_km_s=round(app_v.v_start, 2),
               entry_illum_dot=round(float(np.dot(ne_v, norm(-V1))), 3),
               note='model measured 294.91 m (probe2); closest 1.2 km -> ~14 deg; ring was waypoint Circle default RadiusKm 1 (probe3), Voyager waypoints RadiusKm 0.001; Set ShowMarkersShips false 389-439 kept as belt-and-braces'),
    departure=dict(T_s=9.0, L_AU=round(dep_v.L / AU, 2),
                   vpeak_km_s=float(f'{dep_v.vpeak:.6g}'),
                   slope_min=round(dep_v.slope_min, 3),
                   slope_max=round(dep_v.slope_max, 3)),
    leave=dict(T_s=9.0, L_AU=round(leave_v.L / AU, 2),
               v1_km_s=float(f'{leave_v.v1:.6g}'),
               voyager1_sun_sep_deg_at_mid=_sep(_p_leave_mid, V1, np.zeros(3))),
    solar_lookback=dict(dist_start_AU=round(R0_sol / AU, 1),
                        dist_turn24_AU=round(float(np.linalg.norm(row_at(463)['pos_km'])) / AU, 1),
                        dist_end_AU=round(R1_sol / AU, 1),
                        shape_mult=round(sol_shape.mult, 4),
                        path_bend_deg=round(math.degrees(THETA_sol), 2),
                        dist_monotonic=bool(all(
                            np.linalg.norm(row_at(t + 1)['pos_km']) >=
                            np.linalg.norm(row_at(t)['pos_km']) - 1e-6
                            for t in range(439, 483)))),
    label_angular_separations=label_sep,
    waypoint_note='Jupiter+Saturn dropped from solar-lookback waypoints (Jupiter sep from Sun 1.5 deg at start; Saturn label overlapped Sun/Uranus in probe, sep to Uranus 1.67 deg at 445 s)',
    body_switch=dict(body='Voyager 1', parent='Sun', t_in=395.0, t_out=437.0,
                     dist_in_AU=round(float(np.linalg.norm(
                         row_at(395)['pos_km'] - V1)) / AU, 3),
                     dist_out_AU=round(float(np.linalg.norm(
                         row_at(437)['pos_km'] - V1)) / AU, 3),
                     reason='Body-Sol spline absolute pos error ~1e3 km at 172.69 AU (probe orbit endpoint 25-35 deg off aim at 6 km radius, offset along -orbit-normal); pos rel ship centre for 395-437 s'))
print(json.dumps(v25_checks, indent=1))
audit = dict(total_s=round(TOTAL, 1), knots=len(rows), v25_checks=v25_checks,
             turn_offset_monotonic=turn_mono,
             turn_offset_worst_increase_deg=round(worst, 3),
             solar_lookback_dist_AU=sol_dist,
             min_adjacent_quat_dot=round(min(float(np.dot(a['quat'], b['quat']))
                                             for a, b in zip(rows, rows[1:])), 6),
             max_quat_rate_deg_s=round(max(r['quat_rate'] for r in rows), 2),
             max_cruise_offset_end_deg=max(p['end_offset_deg'] for p in phase_audit
                                           if 'cruise' in p['name']),
             opening_earth_dist_R=round(float(np.linalg.norm(rows[0]['pos_km'] - H['earth']))
                                        / gen_v9.PRAD['earth'], 2),
             opening_earth_illum_pct=round(50 * (1 + float(np.dot(
                 norm(rows[0]['pos_km'] - H['earth']), norm(-H['earth'])))), 1),
             e_out=E_OUT.tolist(), solar=solar_audit, galactic=gal_audit,
             phases=phase_audit)
print(json.dumps({k: audit[k] for k in
                  ('total_s', 'knots', 'min_adjacent_quat_dot',
                   'max_quat_rate_deg_s', 'max_cruise_offset_end_deg',
                   'opening_earth_dist_R', 'opening_earth_illum_pct')}, indent=1))
print(json.dumps(solar_audit, indent=1)); print(json.dumps(gal_audit, indent=1))
for p in phase_audit:
    print(p)
json.dump(audit, open(f'{BASE}/audit_full_single25.json', 'w'), indent=1)
# timeline for post labels/HUD (1 s); centres include voyager1/voyager2
tl = []
for r in rows[::10]:
    p = r['pos_km']
    tl.append(dict(t=r['t'], phase=r['phase'], target=r['target'],
                   pos_pc=r['pos_pc'], aim=r['aim'].tolist(), up=r['up'].tolist(),
                   speed_km_s=r['speed_km_s'],
                   dist_earth_km=float(np.linalg.norm(p - H['earth'])),
                   dist_target_km=float(np.linalg.norm(
                       CENTRE[r['target']] - p)) if r['target'] else None))
json.dump(dict(total_s=TOTAL, centres_km={k: v.tolist() for k, v in CENTRE.items()},
               rows=[dict(t=r['t'], phase=r['phase'], target=r['target'],
                          pos_km=r['pos_km'].tolist(), aim=r['aim'].tolist(),
                          up=r['up'].tolist()) for r in rows],
               centres_pc={k: (v / PC).tolist()
                                          for k, v in CENTRE.items()},
               timeline=tl),
          open(f'{BASE}/timeline_full_single25.json', 'w'))
# ---- .se ----
# RealTime guard first (from pipeline build): with RealTime off (default)
# script time advances by a fixed step per frame, so the flight runs many
# times too fast on high-FPS systems. Enabling it only takes effect on
# the next run, so prompt and abort.
REALTIME_GUARD = [
    '// The flight timing needs RealTime mode. With RealTime off, script time',
    '// advances by a fixed step per rendered frame, so on high-FPS systems the',
    '// flight would run many times too fast. Enabling RealTime only takes',
    '// effect from the next script run, so ask the user to run it again.',
    'if { RealTime == false }',
    'SetForce RealTime true',
    'WaitMessage "RealTime mode has been enabled for correct flight speed. '
    'Please open the console again and run this script once more."',
    'Break',
    'endif',
    '',
]
HEADER = REALTIME_GUARD + ['Date "1982.03.31 00:00:00"', 'StopTime', 'PauseMusic', 'FOV 45',
          'HideAllDialogs', 'HideAllToolbars', 'Hide SelPointer', 'Hide Vectors',
          'Show Markers', 'Show Labels', 'Set LabelsSize 2.0', 'Set MarkersSize 1.2']
# In-game names on (user rule): planets/dwarf/moons/stars (Proxima)/
# nebulae/galaxies/clusters. Overlap: only key/main names matter;
# Suns/Asteroids/Comets/Barycenters/DwarfMoons/constellations off.
for k in ['Planets', 'DwarfPlanets']:
    HEADER.append(f'Set ShowLabels{k} true')
for k in ['Moons', 'Stars', 'Nebulae', 'Galaxies', 'Clusters',
          'Suns', 'Asteroids', 'Comets', 'Barycenters', 'DwarfMoons', 'Ships']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets', 'Moons', 'DwarfPlanets', 'Asteroids', 'Comets', 'Suns',
          'Barycenters', 'DwarfMoons', 'Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER += ['Set ShowMarkersShips true', 'Set ExposureComp 0', 'Set DSOBrightness 1', 'Set GalaxyMagnLimit 10',
           'Set NebulaMagnLimit 10', 'Set ClusterMagnLimit 10',
           'Set StarMagnLimit 8', 'Hide Orbits', 'Set ShowLabelsWaypoints true', 'ClearWaypoints',
           'Set GlowMagnLimit 7', 'Set AutoGalaxyMagnitude true', 'Wait 8']
os.makedirs(f'{BASE}/se_v9x', exist_ok=True)
def spline_segment(name, sel_rows, duration, pre_commands=(), body=None):
    """One spline segment; knots already time-offset to 0. Default Body
    Sol / Parent Milky Way, pos pc rel Sol centre. body='voyager1':
    Body "Voyager 1" / Parent "Sun", pos pc rel ship centre (timeline
    pos minus V1 centre) so the 1.2 km flyby is not swamped by the
    ~1e3 km absolute-position error at 172.69 AU. Quat unchanged
    (spline pos frame = location frame for every Body, SyncRot false).
    Splitting keeps pos/quat knots identical to the single global
    timeline (only segment-end Catmull-Rom tangents differ)."""
    if body == 'voyager1':
        body_name, parent_name, centre = 'Voyager 1', 'Sun', V1
    else:
        body_name, parent_name, centre = 'Sol', 'Milky Way', None
    ls = list(pre_commands) + ['ClearSplinePaths', f'SplinePath "{name}" {{',
                        f'Body "{body_name}"', f'Parent "{parent_name}"',
                        'SyncRot false',
                        f'Duration {duration:.4f}', 'PosSpline "Catmull-Rom"',
                        'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"',
                        'FollowQuat (1, 0, 0, 0)', 'SplineData {']
    for r in sel_rows:
        if centre is None:
            x, y, z = r['pos_pc']
        else:
            x, y, z = (r['pos_km'] - centre) / PC
        q = r['quat']
        ls.append(f"({r['t']:.3f}, {x:.16e}, {y:.16e}, {z:.16e}, "
                  f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
    ls += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }',
           f'PlaySplinePath "{name}"', f'Wait {duration:.4f}']
    return ls
def slice_rows(t_lo, t_hi):
    return [dict(r, t=round(r['t'] - t_lo, 3)) for r in rows
            if t_lo - 1e-9 <= r['t'] <= t_hi + 1e-9]
ORBIT_ON = ['Set ShowOrbitsPlanets true', 'Set ShowOrbitsDwarfPlanets true', 'Show Orbits']
ORBIT_OFF = ['Hide Orbits', 'Set ShowOrbitsPlanets false',
             'Set ShowOrbitsDwarfPlanets false', 'Set ShowOrbitsShips false']
SHIPS_ON = ['Set ShowOrbitsShips true', 'Show Orbits']
# probe2: large white ship marker ring (~18 deg at 6 km, catalog-radius
# marker) around Voyager 1. Hide ship markers only for the voyager
# segment (389-439); planet markers/labels and waypoint labels
# (ShowLabelsWaypoints) untouched. Restore at solar lookback.
MARKERS_SHIPS_OFF = ['Set ShowMarkersShips false']
MARKERS_SHIPS_ON = ['Set ShowMarkersShips true']
# v23: user rule 远离太阳系只显示太阳、远离银河系只显示银河系;
# waypoint sets switched per target, only main names when overlapping.
def wp(cn, parent, color, radius_km=None):
    # probe3: ring was the waypoint Circle itself (default RadiusKm 1:
    # 18.9 deg diam at 6 km, 79 deg at 1.2 km, label pushed to ring
    # edge/off-screen). Set ShowMarkersShips false does not affect it.
    # Voyager waypoints get RadiusKm 0.001: circle invisible, label
    # stays next to the ship. Other waypoints unchanged (1 km circle
    # is sub-pixel at planet/nebula distances).
    r = f' RadiusKm {radius_km}' if radius_km is not None else ''
    return (f'Waypoint "{cn}" {{ Parent "{parent}" Pos (0, 0, 0) '
            f'Label true Visible true{r} LabelColor {color} }}')
MOON_C = '(0.9, 0.9, 0.9, 1.0)'; NEB_C = '(0.7, 0.9, 1.0, 1.0)'
KEY_C = '(1.0, 0.9, 0.4, 1.0)'
WP_DEF = {
 '月球': wp('月球','Moon',MOON_C),
 '木卫一': wp('木卫一','Io',MOON_C), '木卫二': wp('木卫二','Europa',MOON_C),
 '木卫三': wp('木卫三','Ganymede',MOON_C), '木卫四': wp('木卫四','Callisto',MOON_C),
 '土卫二': wp('土卫二','Enceladus',MOON_C), '土卫五': wp('土卫五','Rhea',MOON_C),
 '土卫六': wp('土卫六','Titan',MOON_C), '土卫八': wp('土卫八','Iapetus',MOON_C),
 '天卫三': wp('天卫三','Titania',MOON_C), '天卫四': wp('天卫四','Oberon',MOON_C),
 '海卫一': wp('海卫一','Triton',MOON_C), '冥卫一': wp('冥卫一','Charon',MOON_C),
 '木星': wp('木星','Jupiter',MOON_C),
 '天王星': wp('天王星','Uranus',MOON_C),
 '旅行者1号': wp('旅行者1号','Voyager 1','(1.0, 0.85, 0.4, 1.0)', radius_km=0.001),
 '旅行者2号': wp('旅行者2号','Voyager 2','(0.5, 0.85, 1.0, 1.0)', radius_km=0.001),
 '土星': wp('土星','Saturn',MOON_C), '海王星': wp('海王星','Neptune',MOON_C),
 '冥王星': wp('冥王星','Pluto',MOON_C), '太阳': wp('太阳','Sol',KEY_C),
 '比邻星': wp('比邻星','Proxima','(1.0, 0.8, 0.6, 1.0)'),
 '猎户座星云': wp('猎户座星云','Orion Nebula',NEB_C),
 '马头星云': wp('马头星云','Horsehead Nebula',NEB_C),
 '礁湖星云': wp('礁湖星云','Lagoon',NEB_C),
 '鹰状星云': wp('鹰状星云','Eagle Nebula',NEB_C),
 '欧米伽星团': wp('欧米伽星团','OME Cen',NEB_C),
 '银河系中心': wp('银河系中心','Sagittarius A*',KEY_C),
 '银河系': wp('银河系','Milky Way',KEY_C),
 '仙女座星系': wp('仙女座星系','Andromeda',NEB_C),
 '大麦哲伦云': wp('大麦哲伦云','Large Magellanic Cloud',NEB_C),
 '小麦哲伦云': wp('小麦哲伦云','Small Magellanic Cloud',NEB_C),
}
WP_EN_NAME = {'月球': 'Moon', '木卫一': 'Io', '木卫二': 'Europa',
 '木卫三': 'Ganymede', '木卫四': 'Callisto', '土卫二': 'Enceladus',
 '土卫五': 'Rhea', '土卫六': 'Titan', '土卫八': 'Iapetus',
 '天卫三': 'Titania', '天卫四': 'Oberon', '海卫一': 'Triton',
 '冥卫一': 'Charon', '木星': 'Jupiter', '土星': 'Saturn',
 '天王星': 'Uranus', '海王星': 'Neptune', '冥王星': 'Pluto',
 '太阳': 'Sun', '旅行者1号': 'Voyager 1', '旅行者2号': 'Voyager 2',
 '比邻星': 'Proxima Centauri', '猎户座星云': 'Orion Nebula',
 '马头星云': 'Horsehead Nebula', '礁湖星云': 'Lagoon Nebula',
 '鹰状星云': 'Eagle Nebula', '欧米伽星团': 'Omega Centauri',
 '银河系中心': 'Galactic Center', '银河系': 'Milky Way',
 '仙女座星系': 'Andromeda Galaxy', '大麦哲伦云': 'Large Magellanic Cloud',
 '小麦哲伦云': 'Small Magellanic Cloud'}
def wpset(names, lang='cn'):
    if lang == 'en':
        return ['ClearWaypoints'] + [
            WP_DEF[n].replace(f'Waypoint "{n}"', f'Waypoint "{WP_EN_NAME[n]}"')
            for n in names]
    return ['ClearWaypoints'] + [WP_DEF[n] for n in names]
def ft(name):  # full-film start time of a phase
    return [x for x in PH if x['name'] == name][0]['t0'] + 24
MW_T0 = ft('mw_recede'); UNI_T0 = ft('universe_recede')
assert (sol_t0, MW_T0, UNI_T0) == (439.0, 887.0, 962.0), (sol_t0, MW_T0, UNI_T0)
LABELS_OFF = ['Set ShowLabelsPlanets false', 'Set ShowLabelsDwarfPlanets false']
# (t_lo, t_hi, label, waypoint names, extra pre-commands)
SEG_SPEC = [
 (0.0, ft('mars_approach'), 'earth', ['月球'], []),
 (ft('mars_approach'), ft('jupiter_approach'), 'mars', [], []),
 (ft('jupiter_approach'), ft('saturn_approach'), 'jupiter',
  ['木卫一','木卫二','木卫三','木卫四'], []),
 (ft('saturn_approach'), ft('uranus_approach'), 'saturn',
  ['土卫二','土卫五','土卫六','土卫八'], []),
 (ft('uranus_approach'), ft('neptune_approach'), 'uranus',
  ['天卫三','天卫四'], []),
 (ft('neptune_approach'), ft('pluto_approach'), 'neptune', ['海卫一'], []),
 (ft('pluto_approach'), ft('voyager1_departure'), 'pluto', ['冥卫一'], []),
 # Voyager segment: V1 name from departure through leave; ship orbits
 # on from approach (line locates ship if model dark), planet orbits off
 (ft('voyager1_departure'), 395.0, 'voyager_departure',
  ['冥卫一','旅行者1号'], MARKERS_SHIPS_OFF),
 # Body switch to Voyager 1 at 395 s (0.79 AU from ship) through
 # 437 s (3.13 AU out on leave): see docstring precision fix.
 (395.0, ft('voyager1_approach'), 'voyager_departure_body',
  ['冥卫一','旅行者1号'], []),
 (ft('voyager1_approach'), ft('voyager1_flyby'), 'voyager_approach',
  ['旅行者1号'], SHIPS_ON),
 (ft('voyager1_flyby'), ft('voyager1_leave'), 'voyager_flyby',
  ['旅行者1号'], []),
 (ft('voyager1_leave'), 437.0, 'voyager_leave',
  ['旅行者1号','太阳'], []),
 (437.0, sol_t0, 'voyager_leave_sol',
  ['旅行者1号','太阳'], []),
 # solar lookback: inner planet object labels stack at Sun -> off;
 # waypoints key outer planets + 太阳 + both Voyagers (木星 dropped:
 # 1.5 deg from Sun at start; 土星 dropped after probe: label overlapped
 # 太阳/天王星 at lookback, sep to Uranus 1.67 deg at 445 s shrinking)
 (sol_t0, sol_t0 + 24.0, 'solar',
  ['太阳','天王星','海王星','冥王星','旅行者1号','旅行者2号'],
  MARKERS_SHIPS_ON + LABELS_OFF + ORBIT_ON),
 # leaving solar system: only 太阳 (lookback) + 比邻星 (next target);
 # all orbits off incl. ships; 太阳 removed from orion segment onward
 (sol_t0 + 24.0, ft('orion_cruise'), 'proxima',
  ['太阳','比邻星'], ORBIT_OFF),
 (ft('orion_cruise'), ft('horsehead_cruise'), 'orion',
  ['比邻星','猎户座星云'], []),
 (ft('horsehead_cruise'), ft('lagoon_cruise'), 'horsehead',
  ['猎户座星云','马头星云'], []),
 (ft('lagoon_cruise'), ft('eagle_cruise'), 'lagoon',
  ['马头星云','礁湖星云'], []),
 (ft('eagle_cruise'), ft('omega_cruise'), 'eagle',
  ['礁湖星云','鹰状星云'], []),
 (ft('omega_cruise'), ft('galcenter_cruise'), 'omega',
  ['鹰状星云','欧米伽星团'], []),
 (ft('galcenter_cruise'), MW_T0, 'galcenter',
  ['欧米伽星团','银河系中心'], []),
 (MW_T0, UNI_T0, 'mw',
  ['银河系','仙女座星系','大麦哲伦云','小麦哲伦云'], []),
 (UNI_T0, TOTAL, 'universe', [], ['Set GalaxyMagnLimit 15',
   'Set AutoGalaxyMagnitude false']),  # forward flight + turn-back lookback, no ending waypoint; galaxy brightness only here
]
assert SEG_SPEC[0][0] == 0.0 and SEG_SPEC[-1][1] == TOTAL
for a, b in zip(SEG_SPEC, SEG_SPEC[1:]):
    assert a[1] == b[0], (a, b)
print('SEGMENT WAYPOINT TABLE (full t, label, names)')
for lo, hi, lab, names, extra in SEG_SPEC:
    print(f'  {lo:7.1f}-{hi:7.1f} {lab:10s} {names} extra={extra}')
VOY_BODY_LABELS = {'voyager_departure_body', 'voyager_approach',
                   'voyager_flyby', 'voyager_leave'}
def emit(path, segments, header=None):
    ls = list(HEADER if header is None else header)
    for name, seg_rows, dur, pre, body in segments:
        ls += spline_segment(name, seg_rows, dur, pre, body=body)
        print('segment', name, 'knots', len(seg_rows), 'dur', round(dur, 1))
    open(path, 'w').write('\n'.join(ls) + '\n')
    txt = open(path).read()
    print(path, os.path.getsize(path), 'SplinePath x', txt.count('SplinePath "'),
          'Waypoint x', txt.count('Waypoint "'), 'ClearWaypoints x', txt.count('ClearWaypoints'))
    return txt
def build_segments(prefix, t_lo, t_hi, lang='cn'):
    """Clip SEG_SPEC to [t_lo,t_hi]; pre-commands of the first clipped
    segment kept only if it starts exactly at t_lo (else header/state
    must already match, handled by caller header choice)."""
    segs = []
    for lo, hi, lab, names, extra in SEG_SPEC:
        a, b = max(lo, t_lo), min(hi, t_hi)
        if b <= a:
            continue
        pre = (extra if lo >= t_lo - 1e-9 else []) + wpset(names, lang)
        segs.append((f'{prefix}_{lab}', slice_rows(a, b), b - a, pre,
                     'voyager1' if lab in VOY_BODY_LABELS else None))
    return segs
# header variant for probes starting after solar lookback (planet labels off)
HEADER_NOPLANET = [l.replace('Set ShowLabelsPlanets true',
                              'Set ShowLabelsPlanets false')
                     .replace('Set ShowLabelsDwarfPlanets true',
                              'Set ShowLabelsDwarfPlanets false')
                   for l in HEADER]
emit(f'{BASE}/se_v9x/full_single25.se', build_segments('full_single25', 0.0, TOTAL))
emit(f'{BASE}/se_v9x/full_single25_en.se',
     build_segments('full_single25', 0.0, TOTAL, lang='en'))
# probe slice: Pluto approach start -> solar lookback end (357-483 s,
# 126 s; record 126*24 + 192 warmup = 3216 frames at 24 fps)
emit(f'{BASE}/se_v9x/probe_voyager_segment.se',
     build_segments('probe_voyager', 357.0, 483.0))
for nm, lo, hi in (('probe_voyager', 357.0, 483.0), ('full25', 0.0, TOTAL)):
    pr = slice_rows(lo, hi)
    print(nm, 'knots', len(pr), 'dur', round(hi - lo, 1), 'min_quat_dot',
          round(min(float(np.dot(a['quat'], b['quat'])) for a, b in zip(pr, pr[1:])), 6))
# ending audit
end_r = rows[-1]; dist_mw = float(np.linalg.norm(end_r['pos_km'] - MW))
print('ENDING total', TOTAL, 'dist_Mpc', round(dist_mw / 3.0857e19, 1),
      'dist_亿ly', round(dist_mw / LY / 1e8, 1),
      'frac_Robs', round(dist_mw / LY / 465e8, 3),
      'aim_off_mw_deg', aim_off(end_r, MW))
for tt in (TOTAL - 50, TOTAL - 40, TOTAL - 30, TOTAL - 20, TOTAL - 10, TOTAL - 1):
    r = row_at(tt)
    print('end speed t', tt, 'phase', r['phase'], 'c_mult',
          float(f"{r['speed_km_s'] / 299792.458:.4g}"),
          'dist_Mpc', round(float(np.linalg.norm(r['pos_km'] - MW)) / 3.0857e19, 1))
