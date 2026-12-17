#!/usr/bin/env python3
"""Universe flight v8 generator, A+B integrated (2026-12-15).

Integration (see design_v8_integrated.md): A global continuous trajectory
is authoritative. B label tiers / galaxy-density steps are applied by
slicing recording units at radius/time thresholds on that same trajectory
(solar_a/b/c, mw_a/b, uni_a/b/c; header-only changes, 0.5 s dissolve at
compose). Only the universe tail trajectory is redesigned per B: 140 s to
3.5 x 46.5 Gly with m1=0 (true stop), forward glance 72-91 s, lookback
from 106 s. Solar lookback compressed per user 2026-12-15: pluto_recede+solar_recede = 44 s
(B 60 s was against v7 45 s; A already exceeds it and its tier-2 readable
window is longer). Label sets / density extras are read from
v8_label_rules.json.

Root-cause fix vs v7 (see audit_v7_user_review.md / design_v8_core.md):
1. ONE global trajectory function G(t) per frame; recording segments are
   slices of it. Preroll/tail knots come from the neighbouring phases, so
   segment boundaries splice with zero jump in position, velocity vector,
   aim AND full camera quaternion (roll included). v7 audited aim only and
   had 116-173 deg quaternion (roll) jumps at planet boundaries.
2. Inter-target cruise is a true straight line Px_prev -> Pe_next in one
   coordinate frame. Flyby entry/exit tangents are exactly those chord
   directions (exit tangent points straight at the next target's entry
   point). v7 used fixed phi=155deg arc tangents (26-147 deg off the next
   target) plus a curved Bezier cruise that initially flew AWAY from the
   next target for uranus/neptune/pluto.
3. Camera: dynamic lookback at previous centre -> slow slerp turn
   (16-20 s, trap profile, peak <= ~13.5 deg/s) -> track next centre,
   whose point grows log-uniformly during the decelerating half of the
   straight cruise. Up vector slerps with the turn, so no roll jump.
4. Identical orbit/FOV/bulk-label settings in every .se (no v7 6:24-style
   orbit switch-on). Waypoint set / density extras / LabelsSize change
   ONLY at B tier sub-segment boundaries, dissolved 0.5 s at compose;
   trajectory itself is unchanged there.
5. Galaxy leg positions are a designed chain in one galactic frame
   (galactic_positions_v8.json). They MUST be replaced by SpaceEngine-
   calibrated relative positions before recording, otherwise the real
   background jumps at body switches (see design_v8_core.md).
"""
import math, json, os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g
import gen_v6 as v6
from gen_full_v3 import spline_lines, quat_from_aim

BASE = '.'
OUT = f'{BASE}/se_v8'; os.makedirs(OUT, exist_ok=True)
PC, AU, LY, C = g.PC, g.AU, g.LY, g.C
S = g.S; norm = g.norm; smooth = g.smooth
frame, helio = v6.frame, v6.helio
PRAD, PSIGN = v6.PRAD, v6.PSIGN

def ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(norm(a), norm(b)))))))

def slerp(a, b, f):
    a, b = norm(a), norm(b); f = min(max(f, 0.0), 1.0)
    c = max(-1.0, min(1.0, float(np.dot(a, b)))); th = math.acos(c)
    if th < 1e-9: return a.copy()
    return norm((math.sin((1 - f) * th) * a + math.sin(f * th) * b) / math.sin(th))

def rotate(v, axis, theta):
    axis = norm(axis)
    return norm(v * math.cos(theta) + np.cross(axis, v) * math.sin(theta) +
                axis * np.dot(axis, v) * (1 - math.cos(theta)))

def turn_axis(a0, a1, up0):
    # Fixed turn axis from FROZEN endpoints. Slerp between near-opposite
    # DYNAMIC lookback/forward dirs flips its plane and whips (v8 first
    # audit: quat rate up to 891 deg/s); frozen axis cannot. Exactly
    # opposite endpoints (Sun->Proxima) fall back to camera up (yaw).
    cr = np.cross(norm(a0), norm(a1))
    if np.linalg.norm(cr) > 0.05: return norm(cr)
    return norm(up0)

def turn_aim(a0, a1, up0, frac):
    total = math.radians(ang(a0, a1))
    if total < 1e-6: return norm(a0)
    axis = turn_axis(a0, a1, up0)
    sign = 1.0
    if ang(rotate(a0, axis, 0.05), a1) > ang(rotate(a0, axis, -0.05), a1):
        sign = -1.0
    return rotate(a0, axis, sign * total * frac)

# trap-profile turn fraction: peak rate = 1.18 x mean (ramp 0.15)
_TRAP = None
def trap_frac(x, ramp=0.06):  # peak/avg rate 1.064 (was 1.176): cruise turn peak <=8deg/s
    global _TRAP
    if _TRAP is None:
        xs = np.linspace(0, 1, 2001); r = ramp; P = 1.0 / (1.0 - r)
        vel = np.array([P * 0.5 * (1 - math.cos(math.pi * u / r)) if u < r else
                        P * 0.5 * (1 + math.cos(math.pi * (u - (1 - r)) / r)) if u > 1 - r
                        else P for u in xs])
        cum = np.concatenate([[0], np.cumsum((vel[1:] + vel[:-1]) / 2 * np.diff(xs))])
        _TRAP = (xs, cum / cum[-1])
    return float(np.interp(min(max(x, 0.0), 1.0), _TRAP[0], _TRAP[1]))

# ---------------- speed-profiled straight line ----------------
class Straight:
    """Straight segment A->B, speed v(t) log-bump IN TIME: v(0)=v0,
    v(T)=v1 exact, peak solved so distance integral = L. Distance from A
    grows near-exponentially early (lookback shrinks log-uniformly) and
    remaining distance decays near-exponentially late (next point grows
    log-uniformly). v7 Bezier cruise instead curved and could initially
    fly away from the next target."""
    def __init__(self, A, B, v0, v1, T):
        self.A, self.B, self.v0, self.v1, self.T = A, B, v0, v1, T
        self.d = norm(B - A); self.L = float(np.linalg.norm(B - A))
        ts = np.linspace(0, T, 1601)
        up = np.array([smooth(t / (0.45 * T)) for t in ts])
        dn = np.array([smooth((t - 0.55 * T) / (0.45 * T)) for t in ts])
        def build(lnvp):
            lnv = np.log(v0) * (1 - up) + lnvp * up * (1 - dn) + np.log(v1) * dn
            v = np.exp(lnv)
            s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))])
            return s, v
        lo, hi = math.log(min(v0, v1)) - 40, math.log(max(v0, v1)) + 60
        for _ in range(90):
            mid = (lo + hi) / 2
            if build(mid)[0][-1] < self.L: lo = mid
            else: hi = mid
        self.ss, self.vv = build((lo + hi) / 2)
        self.ts = ts; self.vpeak = float(self.vv.max())
    def pos(self, t):
        s = float(np.interp(min(max(t, 0.0), self.T), self.ts, self.ss))
        return self.A + self.d * s
    def speed(self, t):
        return float(np.interp(min(max(t, 0.0), self.T), self.ts, self.vv))

class LogRecede:
    """Straight ray A + d*s, s log-profile s0->s1, end speeds matched by
    quintic h (h'(0)=m0, h'(1)=m1 chosen from required v0/v1)."""
    def __init__(self, A, d, s0, s1, T, v0=None, v1=None):
        self.A, self.d, self.s0, self.s1, self.T = A, norm(d), s0, s1, T
        self.lnr = math.log(s1 / s0)
        self.m0 = v0 * T / (s0 * self.lnr) if v0 is not None else 0.6
        self.m1 = v1 * T / (s1 * self.lnr) if v1 is not None else 0.4
        m0, m1 = self.m0, self.m1
        A_ = np.array([[1, 1, 1], [3, 4, 5], [6, 12, 20]], float)
        self.c = np.linalg.solve(A_, np.array([1 - m0, m1 - m0, 0.0]))
    def h(self, x):
        x = min(max(x, 0.0), 1.0); c3, c4, c5 = self.c
        return self.m0 * x + c3 * x**3 + c4 * x**4 + c5 * x**5
    def s_of(self, t): return self.s0 * math.exp(self.lnr * self.h(t / self.T))
    def hp(self, x):
        x = min(max(x, 0.0), 1.0); c3, c4, c5 = self.c
        return self.m0 + 3 * c3 * x**2 + 4 * c4 * x**3 + 5 * c5 * x**4
    def dlnr_dt(self, t):
        # exact endpoints (float hp(1) error x huge s would fake a
        # residual end speed; analytically h'(0)=m0, h'(1)=m1)
        if t <= 0: return self.lnr * self.m0 / self.T
        if t >= self.T: return self.lnr * self.m1 / self.T
        return self.lnr * self.hp(t / self.T) / self.T
    def speed_exact(self, t): return self.s_of(t) * self.dlnr_dt(t)
    def pos(self, t): return self.A + self.d * self.s_of(t)
    def speed(self, t):
        dt = 0.01
        return abs(self.s_of(min(t + dt, self.T)) - self.s_of(max(t - dt, 0))) / \
            (min(t + dt, self.T) - max(t - dt, 0))

# ---------------- flyby (Hermite, tangents = chord directions) ----------------
class Flyby:
    """Cubic Hermite Pe->Px with end tangents te/tx (the straight cruise
    chords), tangent magnitude alpha*|Px-Pe|, arc-length reparam, speed
    dip at periapsis. Pe/Px keep v7 lighting geometry (phi 45 sunlit ->
    155 backlit-oblique, alternating side) for planets."""
    def __init__(self, Pe, Px, te, tx, T, centre, alpha=0.5, dip=0.35):
        self.Pe, self.Px, self.te, self.tx, self.T = Pe, Px, norm(te), norm(tx), T
        self.centre = centre
        L = np.linalg.norm(Px - Pe); m0, m1 = self.te * alpha * L, self.tx * alpha * L
        xs = np.linspace(0, 1, 801); pts = []
        for x in xs:
            pts.append((2*x**3-3*x**2+1)*Pe + (x**3-2*x**2+x)*m0 +
                       (-2*x**3+3*x**2)*Px + (x**3-x**2)*m1)
        self.pts = np.array(pts)
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.cum = np.concatenate([[0], np.cumsum(seg)]); self.arc = self.cum[-1]
        # speed shape over arc fraction, scale solved for time T
        xf = self.cum / self.arc
        shape = np.exp(-dip * np.sin(math.pi * xf) ** 2)
        tt = np.concatenate([[0], np.cumsum((1/shape[1:] + 1/shape[:-1]) / 2 *
                                            np.diff(self.cum))])
        self.scale = tt[-1] / T          # speed = shape * scale
        self.tt = tt / self.scale
        self.v_in = float(shape[0] * self.scale); self.v_out = float(shape[-1] * self.scale)
        r = np.linalg.norm(self.pts - centre, axis=1)
        self.r_min, self.r_max = float(r.min()), float(r.max())
    def pos(self, t):
        d = float(np.interp(min(max(t, 0.0), self.T), self.tt, self.cum))
        i = min(max(int(np.searchsorted(self.cum, d)), 1), len(self.cum) - 1)
        f = (d - self.cum[i-1]) / max(self.cum[i] - self.cum[i-1], 1e-30)
        return self.pts[i-1] + (self.pts[i] - self.pts[i-1]) * f
    def speed(self, t):
        dt = 0.01
        return float(np.linalg.norm(self.pos(min(t+dt, self.T)) -
                                    self.pos(max(t-dt, 0))) /
                     (min(t+dt, self.T) - max(t-dt, 0)))

class LogApproach:
    """Straight approach Q -> Pe along heading te (same line as cruise).
    Remaining distance d(t) = (D+a)exp(-ln((D+a)/a) h(x)) - a, quintic h:
    point grows log-uniformly, aim angular rate bounded near entry.
    Cruise alone decelerating to flyby speed at Pe whips the aim
    (26-80 deg/s in v8 audit) because speed stays >> dist/offset."""
    def __init__(self, Pe, te, D, a, T, v_end, m0=1.2):
        self.Pe, self.te, self.D, self.a, self.T = Pe, norm(te), D, a, T
        self.lnr = math.log((D + a) / a)
        self.m0 = m0; self.m1 = v_end * T / (a * self.lnr)
        A_ = np.array([[1, 1, 1], [3, 4, 5], [6, 12, 20]], float)
        self.c = np.linalg.solve(A_, np.array([1 - m0, self.m1 - m0, 0.0]))
        self.Q = Pe - self.te * D
        self.v_start = (D + a) * self.lnr * m0 / T
        self.v_end = v_end
    def pos(self, t):
        x = min(max(t / self.T, 0.0), 1.0); c3, c4, c5 = self.c
        h = self.m0 * x + c3 * x**3 + c4 * x**4 + c5 * x**5
        d = (self.D + self.a) * math.exp(-self.lnr * h) - self.a
        return self.Pe - self.te * max(d, 0.0)

def approach_phase(name, app, centre, cn, up_vec, frame_name, nav,
                   aim_start=None, up_start=None):
    def aim(t, p):
        d = norm(centre - p)
        if aim_start is None or t >= 3.0: return d
        return slerp(aim_start, d, smooth(t / 3.0))
    return add_phase(name=name, T=app.T, pos=app.pos, aim=aim,
                     up=lambda t: slerp(up_start, up_vec, trap_frac(t / app.T))
                     if up_start is not None else up_vec,
                     frame=frame_name, nav=nav,
                     state=lambda t: f'减速接近{cn}',
                     camera=lambda t: f'对准{cn}光点·逐渐变大',
                     hud_cn=cn, hud_centre=centre, prev_centre=centre,
                     prev_cn=cn, next_centre=centre, next_cn=cn, turn=None)

# ---------------- global phase list ----------------
# phase: dict(name,T,pos(t)->world,aim(t,pos),up(t),frame,state,camera,nav,
#             hud_target,hud_centre(world),next_centre,next_cn,turn info)
PHASES = []
def add_phase(**kw): PHASES.append(kw); return kw

def cruise_phase(name, straight, prev_centre, prev_cn, next_centre, next_cn,
                 up0, up1, frame_name, nav, t_hold=5.0, t_turn=16.0):
    T = straight.T
    p_hold = straight.pos(t_hold); p_end = straight.pos(min(t_hold + t_turn, T))
    a0 = norm(prev_centre - p_hold); a1 = norm(next_centre - p_end)
    axis = turn_axis(a0, a1, up0)
    total = math.radians(ang(a0, a1))
    sign = -1.0 if ang(rotate(a0, axis, 0.05), a1) > \
        ang(rotate(a0, axis, -0.05), a1) else 1.0
    up_turned = rotate(up0, axis, sign * total)
    def desired(t):
        p = straight.pos(t)
        if t < t_hold: return norm(prev_centre - p)
        if t < t_hold + t_turn:
            return rotate(a0, axis, sign * total * trap_frac((t - t_hold) / t_turn))
        return norm(next_centre - p)
    # Rate-limited camera: dynamic lookback direction whips up to
    # 92 deg/s in early cruise (parallax at 4.6R + exponential accel).
    # Aim chases desired dir at <=13 deg/s; planet drifts/shrinks in
    # frame during lookback, next point is centred by approach phase.
    dt_s = 0.02; ts_s = np.arange(0, T + dt_s, dt_s)
    aim_tab = [desired(0.0)]
    for t in ts_s[1:]:
        d = desired(t); a_prev = aim_tab[-1]
        th = math.radians(ang(a_prev, d))
        rate = min(math.radians(13.0), 1.5 * th)
        f = min(1.0, rate * dt_s / th) if th > 1e-9 else 1.0
        aim_tab.append(slerp(a_prev, d, f))
    def aim(t, p):
        x = min(max(t, 0.0), T) / dt_s; i = min(int(x), len(aim_tab) - 2)
        return slerp(aim_tab[i], aim_tab[i+1], x - i)
    # Up rotates rigidly with the ACTUAL (rate-limited) aim progress, so
    # camera rotation rate ~= aim rate; slerping up hint through
    # near-anti-parallel aim amplified roll to 28 deg/s. Roll blend to
    # next flyby up happens over the following approach phase.
    def _signed_angle(a):
        return math.atan2(float(np.dot(np.cross(aim_tab[0], a), axis)),
                          float(np.dot(aim_tab[0], a)))
    up_tab = [rotate(up0, axis, _signed_angle(a))
              if t_turn >= 2.0 else slerp(up0, up1, trap_frac(t / max(T, 0.1)))
              for t, a in zip(ts_s, aim_tab)]
    def up(t):
        x = min(max(t, 0.0), T) / dt_s; i = min(int(x), len(up_tab) - 2)
        return slerp(up_tab[i], up_tab[i+1], x - i)
    def state(t):
        return '回望离开' if t < t_hold else (
            f'缓慢转向{next_cn}' if t < t_hold + t_turn else f'跟踪{next_cn}光点')
    return add_phase(name=name, T=T, pos=straight.pos, aim=aim, up=up,
                     frame=frame_name, nav=nav, state=state,
                     camera=lambda t: state(t), hud_cn=next_cn,
                     hud_centre=next_centre, prev_centre=prev_centre,
                     prev_cn=prev_cn, next_centre=next_centre, next_cn=next_cn,
                     turn=dict(t_hold=t_hold, t_turn=t_turn,
                               peak_deg_s=None), up_end=up_tab[-1])

def flyby_phase(name, fly, centre, cn, up_vec, frame_name, nav):
    return add_phase(name=name, T=fly.T, pos=fly.pos,
                     aim=lambda t, p: norm(centre - p), up=lambda t: up_vec,
                     frame=frame_name, nav=nav,
                     state=lambda t: f'切线绕行{cn}', camera=lambda t: f'对准{cn}中心',
                     hud_cn=cn, hud_centre=centre, prev_centre=centre,
                     prev_cn=cn, next_centre=centre, next_cn=cn, turn=None)

PLANETS = [('earth', 'Earth', '地球'), ('mars', 'Mars', '火星'),
           ('jupiter', 'Jupiter', '木星'), ('saturn', 'Saturn', '土星'),
           ('uranus', 'Uranus', '天王星'), ('neptune', 'Neptune', '海王星'),
           ('pluto', 'Pluto', '冥王星')]
TFLY, TCR, TAPP = 14.0, 22.0, 12.0  # cruise: hold3+turn13+track6

def build():
    PHASES.clear()
    # --- solar frame geometry: Pe/Px fixed lighting points, chords exact ---
    H = {k: helio(k) for k, _, _ in PLANETS}
    Pe, Px, NV = {}, {}, {}
    prev_n = None
    for k, _, _ in PLANETS:
        sgn = 1 if k == 'earth' else PSIGN[k]
        s, u, n = frame(S[k], sgn)
        # camera-up sign chain-aligned (trajectory side unchanged): an
        # anti-aligned up forces a 180deg roll blend through the aim dir
        if prev_n is not None and np.dot(n, prev_n) < 0: n = -n
        NV[k] = n; prev_n = n
        phi0 = math.radians(35 if k == 'earth' else 45)
        phi1 = math.radians(155)
        Pe[k] = H[k] + 4.6 * PRAD[k] * (math.cos(phi0) * s + math.sin(phi0) * u)
        Px[k] = H[k] + 4.6 * PRAD[k] * (math.cos(phi1) * s + math.sin(phi1) * u)
    # pluto exit: straight outward away from Sun (solar lookback ray)
    d_out = norm(Px['pluto'] - np.zeros(3))
    up_solar = norm(np.cross(d_out, [0, 0, 1.0]))
    if np.dot(up_solar, NV['pluto']) < 0: up_solar = -up_solar
    flies = {}
    for i, (k, body, cn) in enumerate(PLANETS):
        if i == 0:
            s, u, n = frame(S[k], 1)
            te = norm(-math.sin(math.radians(35)) * s + math.cos(math.radians(35)) * u)
        else:
            te = norm(Pe[k] - Px[PLANETS[i-1][0]])
        if i + 1 < len(PLANETS):
            tx = norm(Pe[PLANETS[i+1][0]] - Px[k])
        else:
            tx = d_out
        flies[k] = Flyby(Pe[k], Px[k], te, tx, TFLY, H[k])
    # approach entries Q on the same straight chord, 800R before Pe
    apps = {}
    for i, (k, body, cn) in enumerate(PLANETS):
        if i == 0: continue
        te = flies[k].te
        apps[k] = LogApproach(Pe[k], te, 800 * PRAD[k], 4.6 * PRAD[k],
                              TAPP, flies[k].v_in)
    for i, (k, body, cn) in enumerate(PLANETS):
        if i > 0:
            approach_phase(f'{k}_approach', apps[k], H[k], cn, NV[k],
                           'solar', 'solar',
                           up_start=PHASES[-1].get('up_end'))
        flyby_phase(f'{k}_flyby', flies[k], H[k], cn, NV[k], 'solar', 'solar')
        if i + 1 < len(PLANETS):
            nk, _, ncn = PLANETS[i+1]
            st = Straight(Px[k], apps[nk].Q, flies[k].v_out,
                          apps[nk].v_start, TCR)
            cruise_phase(f'{k}_cruise', st, H[k], cn, H[nk], ncn,
                         NV[k], NV[nk], 'solar', 'solar',
                         t_hold=3.0, t_turn=13.0)
    # pluto recede ray: Px -> 80 AU from Sun, camera Pluto -> Sun slow turn
    rec1 = Straight(Px['pluto'], d_out * 80 * AU, flies['pluto'].v_out,
                    3.0 * np.linalg.norm(d_out * 80 * AU - Px['pluto']) / 20.0, 20.0)
    a0_rec1 = norm(H['pluto'] - rec1.pos(4.0))
    def aim_rec1(t, p):
        if t < 4: return norm(H['pluto'] - p)
        if t < 18: return turn_aim(a0_rec1, -d_out, NV['pluto'],
                                   trap_frac((t - 4) / 14.0))
        return norm(-p)
    add_phase(name='pluto_recede', T=20.0, pos=rec1.pos, aim=aim_rec1,
              up=lambda t: slerp(NV['pluto'], up_solar, trap_frac((t - 4) / 14.0)),
              frame='solar', nav='solar',
              state=lambda t: '回望冥王星' if t < 4 else ('缓慢转向太阳系' if t < 18 else '回望太阳系'),
              camera=lambda t: '回望冥王星·缓慢转向太阳系' if t < 18 else '对准太阳·太阳系全貌',
              hud_cn='太阳系', hud_centre=np.zeros(3), prev_centre=H['pluto'],
              prev_cn='冥王星', next_centre=np.zeros(3), next_cn='太阳系',
              turn=dict(t_hold=4.0, t_turn=14.0, peak_deg_s=None))
    # solar recede 80 AU -> 3.5 ly same ray; last 14 s turn Sun -> Proxima (compressed)
    rec2 = Straight(d_out * 80 * AU, d_out * 3.5 * LY, rec1.v1,
                    2.0 * (3.5 * LY - 80 * AU) / 24.0, 24.0)
    solar_end = rec2.pos(24.0)     # heliocentric; galactic Sun at origin too
    # --- galactic designed chain (calibrate before recording) ---
    gal_defs = [  # key, body, cn, Rvis_km, leg_km from prev target, turn_deg
        ('proxima', 'Proxima', '比邻星', 107280.0, 4.24 * LY, 0),
        ('orion', 'M 42', '猎户座大星云', 12 * LY, 1340 * LY, 25),
        ('horsehead', 'Horsehead Nebula', '马头星云', 3.5 * LY, 31 * LY, 20),
        ('lagoon', 'M 8', '礁湖星云', 55 * LY, 2725 * LY, 30),
        ('eagle', 'M 16', '鹰状星云', 35 * LY, 2900 * LY, 25),
        ('omega', 'NGC 5139', '欧米伽星团', 86 * LY, 8800 * LY, 30),
        ('galcenter', 'Milky Way Central Black Hole', '银河系中心', 50 * LY, 10200 * LY, 35),
    ]
    axes = [np.array([0., 0, 1]), np.array([1., 0, 0]), np.array([0., 1, 0])]
    P = {}; headings = {}; h = d_out.copy(); prev_P = np.zeros(3)  # Sun
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        if turn:
            p = norm(np.cross(axes[i % 3], h))
            if np.linalg.norm(p) < 0.1: p = norm(np.cross(axes[(i+1) % 3], h))
            h = norm(h * math.cos(math.radians(turn)) + p * math.sin(math.radians(turn)))
        headings[k] = h.copy(); P[k] = prev_P + h * leg; prev_P = P[k]
    mw_centre = P['galcenter']
    # flyby entry/exit points per galactic target
    gPe, gPx, gNV, gflies = {}, {}, {}, {}
    off_mult = dict(proxima=40.0)
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        leg_out = gal_defs[i+1][4] if i + 1 < len(gal_defs) else leg
        b = min(off_mult.get(k, 1.8) * Rvis, 0.08 * min(leg, leg_out))
        a = 2.2 * b
        side = 1 if i % 2 == 0 else -1
        h_in = headings[k]
        h_out = headings[gal_defs[i+1][0]] if i + 1 < len(gal_defs) else \
            slerp(h_in, norm(S.get('mw_dir', [0.25, 0.15, 0.957])), 0.55)
        off_in = side * norm(np.cross(h_in, [0, 0, 1.0]))
        off_out = side * norm(np.cross(h_out, [0, 0, 1.0]))
        gPe[k] = P[k] - h_in * a + off_in * b
        gPx[k] = P[k] + h_out * a + off_out * b
        # up = flyby plane normal: aim (to centre) stays in plane, so up
        # never parallels aim (quat flip in first v8 audit)
        n = norm(np.cross(gPe[k] - P[k], gPx[k] - P[k]))
        gNV[k] = n
    _prev = up_solar
    for k, *_ in gal_defs:
        if np.dot(gNV[k], _prev) < 0: gNV[k] = -gNV[k]
        _prev = gNV[k]
    # solar phase aim turn needs proxima centre (galactic coords, Sun origin)
    def aim_rec2(t, p):
        if t < 10: return norm(-p)
        if t < 24:
            return turn_aim(-d_out, d_out, up_solar, trap_frac((t - 10) / 14.0))
        return norm(P['proxima'] - p)
    add_phase(name='solar_recede', T=24.0, pos=rec2.pos, aim=aim_rec2,
              up=lambda t: up_solar,
              frame='solar', nav='solar',
              state=lambda t: '远离回望太阳系' if t < 10 else '缓慢转向比邻星',
              camera=lambda t: '回望太阳系' if t < 10 else '缓慢转向比邻星光点',
              hud_cn='太阳系', hud_centre=np.zeros(3), prev_centre=np.zeros(3),
              prev_cn='太阳系', next_centre=P['proxima'], next_cn='比邻星',
              turn=dict(t_hold=10.0, t_turn=14.0, peak_deg_s=None))
    # galactic cruise -> approach -> flyby; first cruise starts at solar_end
    prev_exit, prev_centre, prev_cn, prev_up = solar_end, np.zeros(3), '太阳系', up_solar
    v_prev = rec2.v1
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        te = norm(gPe[k] - prev_exit)
        if i + 1 < len(gal_defs):
            tx = norm(gPe[gal_defs[i+1][0]] - gPx[k])  # = direction to next Q
        else:
            tx = slerp(headings[k], norm(S.get('mw_dir', [0.25, 0.15, 0.957])), 0.55)
        gflies[k] = Flyby(gPe[k], gPx[k], te, tx, 28.0 if k=='horsehead' else 20.0, P[k], alpha=0.35)
        leg_out = gal_defs[i+1][4] if i + 1 < len(gal_defs) else leg
        b = min(off_mult.get(k, 1.8) * Rvis, 0.08 * min(leg, leg_out))
        D_app = min(40.0 * b, 0.15 * leg)
        app = LogApproach(gPe[k], te, D_app, b, 7.0, gflies[k].v_in)
        L_chord = np.linalg.norm(app.Q - prev_exit)
        T_cr = min(max(L_chord / (0.7 * math.sqrt(v_prev * app.v_start)), 18.0), 22.0)
        st = Straight(prev_exit, app.Q, v_prev, app.v_start, T_cr)
        if i == 0:
            # camera already facing proxima (turn done in solar phase)
            cruise_phase(f'{k}_cruise', st, prev_centre, prev_cn, P[k], cn,
                         prev_up, gNV[k], 'galactic', 'galaxy',
                         t_hold=0.0, t_turn=0.5)
            PHASES[-1]['aim'] = lambda t, p: norm(P['proxima'] - p)
            PHASES[-1]['state'] = lambda t: '跟踪比邻星光点'
            PHASES[-1]['camera'] = lambda t: '对准比邻星光点'
            PHASES[-1]['turn'] = None
        else:
            cruise_phase(f'{k}_cruise', st, prev_centre, prev_cn, P[k], cn,
                         prev_up, gNV[k], 'galactic', 'galaxy',
                         t_hold=3.0, t_turn=14.0)
        approach_phase(f'{k}_approach', app, P[k], cn, gNV[k],
                       'galactic', 'galaxy',
                       aim_start=PHASES[-1]['aim'](st.T, app.Q),
                       up_start=PHASES[-1].get('up_end'))
        flyby_phase(f'{k}_flyby', gflies[k], P[k], cn, gNV[k], 'galactic', 'galaxy')
        prev_exit, prev_centre, prev_cn, prev_up = gPx[k], P[k], cn, gNV[k]
        v_prev = gflies[k].v_out
    # MW recede: starts exactly at galcenter exit point heading along its
    # exit tangent tx_gal; direction slerps tx_gal -> mwdir over 30 s with
    # zero initial angular rate, radius log-profile. (v7 teleported from
    # 396 ly to 10000 ly at this boundary.)
    mwdir = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    tx_gal = gflies['galcenter'].tx
    r0 = float(np.linalg.norm(prev_exit - mw_centre)); r1 = 650000 * LY
    up_mw = norm(np.cross(mwdir, [0, 0, 1.0]))
    if np.dot(up_mw, prev_up) < 0: up_mw = -up_mw
    Tmw = 70.0
    rec_mw = LogRecede(np.zeros(3), tx_gal, r0, r1, Tmw, v0=v_prev, v1=None)
    mw_start = prev_exit.copy()
    def mw_pos(t):
        d = slerp(tx_gal, mwdir, trap_frac(t / 30.0))
        return mw_start + d * rec_mw.s_of(t) - tx_gal * r0
    mw_end = mw_pos(Tmw)
    add_phase(name='mw_recede', T=Tmw, pos=mw_pos,
              aim=lambda t, p: norm(mw_centre - p),
              up=lambda t: slerp(prev_up, up_mw, trap_frac(t / 30.0)),
              frame='galactic', nav='galaxy',
              state=lambda t: '远离回望银河系', camera=lambda t: '回望银河系',
              hud_cn='银河系', hud_centre=mw_centre, prev_centre=mw_centre,
              prev_cn='银河系', next_centre=mw_centre, next_cn='银河系', turn=None)
    # universe recede (B tail): continues from mw_end along mwdir, log
    # radius 650k ly -> 3.5 x 46.5 Gly in 140 s, v0 matched to mw exit,
    # v1 = 0 true stop (v7/A ended at 46.5 Gly still moving, sphere
    # angular diameter >=180 deg there, cannot fit in frame; at 3.5R it
    # is 33.2 deg, a region inside the 45 deg vertical FOV).
    Tu = 140.0
    R_OBS = 46.5e9 * LY
    rec_u = LogRecede(np.zeros(3), mwdir, r1, 3.5 * R_OBS, Tu,
                      v0=rec_mw.speed(Tmw), v1=0.0)
    def uni_pos(t):
        return mw_end + mwdir * (rec_u.s_of(t) - r1)
    perp = norm(np.cross(mwdir, up_mw))
    def uni_aim(t, p):
        # B schedule: lookback 0-72, turn forward 72-87, hold 87-91
        # (dark glance only), turn back 91-106, lookback decelerating
        # 106-140. Trap turns peak 180/15*1.18 = 14.2 deg/s.
        back = norm(mw_centre - p); fwd = -back
        if t < 72: return back
        if t < 87:
            f = trap_frac((t - 72) / 15.0) * math.pi
            return norm(back * math.cos(f) + perp * math.sin(f))
        if t < 91: return fwd
        if t < 106:
            f = trap_frac((t - 91) / 15.0) * math.pi
            return norm(fwd * math.cos(f) - perp * math.sin(f))
        return back
    add_phase(name='universe_recede', T=Tu, pos=uni_pos, aim=uni_aim,
              up=lambda t: up_mw, frame='galactic', nav='off',
              state=lambda t: '远离回望银河系' if t < 72 else ('转向前方' if t < 87 else
                              ('前方变暗·越过可观测宇宙边缘' if t < 91 else
                               ('回眸' if t < 106 else '回望减速·整宇宙成区域'))),
              camera=lambda t: '回望银河系' if t < 72 else ('转向前方' if t < 87 else
                               ('面向宇宙边缘' if t < 91 else
                                ('回眸转向' if t < 106 else '回望整宇宙区域'))),
              hud_cn='可观测宇宙边缘', hud_centre=mw_centre,
              prev_centre=mw_centre, prev_cn='银河系',
              next_centre=mw_centre, next_cn='可观测宇宙',
              turn=dict(t_hold=72.0, t_turn=15.0, peak_deg_s=None))
    # global start times
    t = 0.0
    for ph in PHASES:
        ph['t0'] = t; t += ph['T']
    meta = dict(H=H, Pe=Pe, Px=Px, flies=flies, P=P, gPe=gPe, gPx=gPx,
                gflies=gflies, d_out=d_out, mw_centre=mw_centre, total=t,
                rec_mw=rec_mw, rec_u=rec_u, mw_r1=r1)
    return PHASES, meta

def global_state(phases, tg):
    """pos/aim/up at global time, clamped to ends (preroll/tail use the
    neighbouring phase because tg simply falls in it)."""
    tg = min(max(tg, 0.0), phases[-1]['t0'] + phases[-1]['T'])
    for ph in phases:
        if tg < ph['t0'] + ph['T'] - 1e-9:  # exact boundary -> next phase
            t = tg - ph['t0']; p = ph['pos'](t)
            return ph, t, p, ph['aim'](t, p), ph['up'](t)
    ph = phases[-1]; t = ph['T']; p = ph['pos'](t)
    return ph, t, p, ph['aim'](t, p), ph['up'](t)

def vel_at(phases, tg):
    dt = 0.02
    _, _, p1, _, _ = global_state(phases, tg + dt)
    _, _, p0, _, _ = global_state(phases, tg - dt)
    # frame change solar->galactic at solar/proxima boundary: positions are
    # both Sun-origin coords, so finite difference is still meaningful
    return (p1 - p0) / (2 * dt)

# ---- B label rules (v8_label_rules.json): waypoint tiers + density ----
LABEL_RULES = json.load(open(f'{BASE}/v8_label_rules.json'))
BASE_EXTRAS = ['Set LensFlareBright 0.7', 'Set PseudoFlareBright 0.7',
               'Set PointFlareBright 1.0', 'Set BloomBright 0.3',
               'Set ExposureComp -0.4', 'Set DSOBrightness 1.0',
               'Set GalaxyMagnLimit 7', 'Set NebulaMagnLimit 7',
               'Set ClusterMagnLimit 7', 'Set StarMagnLimit 7',
               'Set PointOverbright 0.9']
G_, Y_ = '(0.6, 1.0, 0.6, 1.0)', '(1.0, 0.9, 0.4, 1.0)'
SOLAR_WPS = [('太阳', 'Sol', Y_), ('地球', 'Earth', G_), ('火星', 'Mars', G_),
             ('木星', 'Jupiter', G_), ('土星', 'Saturn', G_),
             ('天王星', 'Uranus', G_), ('海王星', 'Neptune', G_),
             ('冥王星', 'Pluto', G_)]
GAL_WPS = [('太阳系', 'Sol', G_), ('比邻星', 'Proxima', G_),
           ('猎户座大星云', 'M 42', G_), ('马头星云', 'Horsehead Nebula', G_),
           ('礁湖星云', 'M 8', G_), ('鹰状星云', 'M 16', G_),
           ('欧米伽星团', 'NGC 5139', G_),
           ('银河系中心', 'Milky Way Central Black Hole', G_),
           ('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
           ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
           ('大麦哲伦云', 'LMC', G_), ('小麦哲伦云', 'SMC', G_)]
_WP_COLOR = {(n, p): c for n, p, c in SOLAR_WPS + GAL_WPS}
def rule_wps(pairs):
    return [(n, p, _WP_COLOR.get((n, p), G_)) for n, p in pairs]
def rule_phase(section, pid):
    return [x for x in LABEL_RULES[section]['phases'] if x['id'] == pid][0]
DENSITY = {}
for _step in LABEL_RULES['galaxy_density_extras']['steps']:
    for _seg in _step['segments']:
        DENSITY[_seg] = _step['extras']
LS = LABEL_RULES['bulk_labels']['labels_size']

def header_v8(wps, extras_override=None, labels_size=None):
    extras = list(BASE_EXTRAS)
    if extras_override:
        for k, v in extras_override.items():
            extras.append(f'Set {k} {v:g}' if isinstance(v, float) else f'Set {k} {v}')
    if labels_size is not None:
        extras.append(f'Set LabelsSize {labels_size:g}')
    L = g.header('solar', wps, extras)
    L = ['TimeScale 0' if x == 'TimeScale 1' else x for x in L]
    L = [re.sub(r'^(Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets)) true$',
                r'\1 false', x) for x in L]
    # identical orbit settings every segment (no 6:24-style switch-on);
    # only waypoint set / density extras / LabelsSize change at B tiers
    L = [re.sub(r'^Set ShowOrbits(Planets|Moons|DwarfPlanets) (true|false)$',
                r'Set ShowOrbits\1 true', x) for x in L]
    L = ['Show Orbits' if x in ('Show Orbits', 'Hide Orbits') else x for x in L]
    if 'Set ShowOrbitsDwarfPlanets true' not in L:
        L.append('Set ShowOrbitsDwarfPlanets true')
    return L

def _crossing(phases, phase_name, centre, r_target):
    """Global time when |pos-centre| crosses r_target inside a phase
    (monotonic there), frame-aligned to 1/24 s for recording."""
    ph = [p for p in phases if p['name'] == phase_name][0]
    lo, hi = 0.0, ph['T']
    for _ in range(80):
        mid = (lo + hi) / 2
        if np.linalg.norm(ph['pos'](mid) - centre) < r_target: lo = mid
        else: hi = mid
    return round((ph['t0'] + (lo + hi) / 2) * 24) / 24

# recording units: slices [t_start, t_end) of the ONE global trajectory.
# Sub-segment boundaries (solar_a/b/c, mw_a/b, uni_a/b/c) change only the
# .se header (waypoints / density extras / LabelsSize); pos/vel/aim/quat
# are the same global function on both sides. Compose dissolves 0.5 s at
# header-change boundaries (manifest dissolve_next_s).
def units_def(phases, meta):
    H, P = meta['H'], meta['P']
    by = {p['name']: p for p in phases}
    def span(first, last=None):
        last = last or first
        return by[first]['t0'], by[last]['t0'] + by[last]['T']
    U = []
    def add(key, body, parent, cn, t0, t1, nav, centre, wps,
            extras=None, labels_size=None):
        U.append(dict(key=key, body=body, parent=parent, cn=cn,
                      t_start=t0, t_end=t1, duration=t1 - t0, nav=nav,
                      centre=centre, wps=wps, extras=extras or {},
                      labels_size=labels_size))
    t0, t1 = span('earth_flyby', 'earth_cruise')
    add('earth', 'Earth', 'Sol', '地球', t0, t1, 'solar', H['earth'], SOLAR_WPS)
    for k, body, cn in PLANETS[1:]:
        t0, t1 = span(f'{k}_approach', f'{k}_cruise' if k != 'pluto' else 'pluto_flyby')
        add(k, body, 'Sol', cn, t0, t1, 'solar', H[k], SOLAR_WPS)
    # solar lookback tiers by heliocentric radius (B thresholds on A traj):
    # solar_a r<55AU sun+outer five, solar_b 55-220AU +earth/mars,
    # solar_c >220AU only 太阳系. Spans pluto_recede+solar_recede (44 s compressed).
    t_rec0, t_rec1 = span('pluto_recede', 'solar_recede')
    t_55 = _crossing(phases, 'pluto_recede', np.zeros(3), 55 * AU)
    t_220 = _crossing(phases, 'solar_recede', np.zeros(3), 220 * AU)
    for key, ta, tb in [('solar_a', t_rec0, t_55), ('solar_b', t_55, t_220),
                        ('solar_c', t_220, t_rec1)]:
        add(key, 'Earth', 'Sol', '太阳系', ta, tb, 'solar', H['earth'],
            rule_wps(rule_phase('solar_lookback', key)['waypoints']),
            labels_size=LS['solar_lookback'])
    gal = [('proxima', 'Proxima', '比邻星'), ('orion', 'M 42', '猎户座大星云'),
           ('horsehead', 'Horsehead Nebula', '马头星云'), ('lagoon', 'M 8', '礁湖星云'),
           ('eagle', 'M 16', '鹰状星云'), ('omega', 'NGC 5139', '欧米伽星团')]
    for k, body, cn in gal:
        t0, t1 = span(f'{k}_cruise', f'{k}_flyby')
        add(k, body, 'Milky Way', cn, t0, t1, 'galaxy', P[k], GAL_WPS)
    # galcenter trimmed per B: only omega + galactic centre
    t0, t1 = span('galcenter_cruise', 'galcenter_flyby')
    add('galcenter', 'Milky Way Central Black Hole', 'Milky Way', '银河系中心',
        t0, t1, 'galaxy', P['galcenter'],
        rule_wps(LABEL_RULES['galcenter_waypoints_trim']['keep']))
    # mw tiers: drop 银河系中心 at r=180k ly from MW centre (B radius;
    # A profile reaches it later than B's v7-based 44.3 s)
    t_mw0, t_mw1 = span('mw_recede')
    t_180k = _crossing(phases, 'mw_recede', meta['mw_centre'], 180000 * LY)
    for key, ta, tb in [('mw_a', t_mw0, t_180k), ('mw_b', t_180k, t_mw1)]:
        add(key, 'Milky Way', 'Milky Way', '银河系', ta, tb, 'galaxy',
            meta['mw_centre'],
            rule_wps(rule_phase('mw_recede', key)['waypoints']),
            extras=DENSITY[key], labels_size=LS['mw_universe'])
    # universe tiers: uni_a 0-20 s three-galaxy labels, uni_b/c only
    # 银河系; uni_c from 89 s raises density during the forward hold
    t_u0, t_u1 = span('universe_recede')
    for key, ta, tb in [('uni_a', t_u0, t_u0 + 20.0),
                        ('uni_b', t_u0 + 20.0, t_u0 + 89.0),
                        ('uni_c', t_u0 + 89.0, t_u1)]:
        add(key, 'Milky Way', 'Milky Way', '可观测宇宙', ta, tb, 'off',
            meta['mw_centre'],
            rule_wps(rule_phase('universe_recede', key)['waypoints']),
            extras=DENSITY[key], labels_size=LS['mw_universe'])
    # dissolve where header (wps/extras/labels_size) changes
    for i, u in enumerate(U):
        nxt = U[i + 1] if i + 1 < len(U) else None
        u['dissolve_next_s'] = 0.5 if nxt and (
            [w[0] for w in u['wps']] != [w[0] for w in nxt['wps']] or
            u['extras'] != nxt['extras'] or
            u['labels_size'] != nxt['labels_size']) else 0.0
    return U

def audit(phases, meta):
    rows = []
    for ph in phases:
        ts = np.linspace(0, ph['T'], int(ph['T'] * 5) + 1)
        aims = [ph['aim'](t, ph['pos'](t)) for t in ts]
        ups = [ph['up'](t) for t in ts]
        quats = [quat_from_aim(a, u) for a, u in zip(aims, ups)]
        aim_rate = max(ang(aims[i], aims[i+1]) / (ts[i+1] - ts[i])
                       for i in range(len(ts) - 1))
        quat_rate = max(math.degrees(2 * math.acos(min(1, abs(float(
            np.dot(quats[i], quats[i+1])))))) / (ts[i+1] - ts[i])
            for i in range(len(ts) - 1))
        speeds = [np.linalg.norm(vel_at(phases, ph['t0'] + t)) for t in ts[2:-2]]
        row = dict(phase=ph['name'], t0=round(ph['t0'], 1), T=ph['T'],
                   aim_rate_max=round(aim_rate, 2),
                   quat_rate_max=round(quat_rate, 2),
                   v_min=float(f'{min(speeds):.4g}'),
                   v_max=float(f'{max(speeds):.4g}'))
        if ph['turn']:
            row['turn'] = ph['turn']
        rows.append(row); print(row)
    print('== phase boundaries (global trajectory) ==')
    bounds = []
    for i, ph in enumerate(phases[:-1]):
        tg = ph['t0'] + ph['T']; nx = phases[i+1]
        p, p2 = ph['pos'](ph['T']), nx['pos'](0)
        _, _, _, a, u = global_state(phases, tg - 1e-6)
        _, _, _, a2, u2 = global_state(phases, tg + 1e-6)
        qa, qb = quat_from_aim(a, u), quat_from_aim(a2, u2)
        va, vb = vel_at(phases, tg - 0.02), vel_at(phases, tg + 0.02)
        b = dict(at_s=round(tg, 1), boundary=f"{ph['name']}->{nx['name']}",
                 pos_jump_km=float(f'{np.linalg.norm(p2-p):.4g}'),
                 aim_jump_deg=round(ang(a, a2), 3),
                 quat_jump_deg=round(math.degrees(2 * math.acos(
                     min(1, abs(float(np.dot(qa, qb)))))), 3),
                 vel_dir_jump_deg=round(ang(va, vb), 3),
                 speed_ratio=round(float(np.linalg.norm(vb) / np.linalg.norm(va)), 4),
                 frame=f"{ph['frame']}->{nx['frame']}")
        bounds.append(b); print(b)
    print('== exit tangent vs next entry / heading vs next centre ==')
    tang = []
    for k, _, cn in PLANETS:
        fl = meta['flies'][k]
        tang.append(dict(key=k, r_min_R=round(fl.r_min / PRAD[k], 2),
                         r_max_R=round(fl.r_max / PRAD[k], 2),
                         v_in_km_s=round(fl.v_in, 1), v_out_km_s=round(fl.v_out, 1)))
        print(tang[-1])
    for k in meta['gflies']:
        fl = meta['gflies'][k]
        print(k, 'r_min_ly', round(fl.r_min / LY, 3), 'r_max_ly',
              round(fl.r_max / LY, 3), 'v_in_c', round(fl.v_in / C, 4),
              'v_out_c', round(fl.v_out / C, 4))
    # cruise heading/aim vs next centre samples
    for ph in phases:
        if 'cruise' in ph['name'] or ph['name'] in ('pluto_recede', 'solar_recede'):
            samp = []
            for t in [0, 5, 13, 21, ph['T']]:
                if t > ph['T']: continue
                p = ph['pos'](t); d = ph['next_centre'] - p
                v = vel_at(phases, ph['t0'] + t)
                samp.append(f"t{t:g}:head2next={ang(v, d):.1f} "
                            f"aim2next={ang(ph['aim'](t, p), d):.1f} "
                            f"dist={np.linalg.norm(d):.3g}km")
            print(ph['name'], ' | '.join(samp))
    print('total', meta['total'], 'phases', len(phases))
    # ---- A+B integration checks: unit slices, tiers, universe tail ----
    units = units_def(phases, meta)
    unit_bounds = []
    for u, nxt in zip(units, units[1:]):
        tg = u['t_end']
        _, _, p, a, uu = global_state(phases, tg - 1e-6)
        _, _, p2, a2, u2 = global_state(phases, tg + 1e-6)
        qa, qb = quat_from_aim(a, uu), quat_from_aim(a2, u2)
        # one-sided velocities, dt=1ms: at these speeds |p(t+e)-p(t-e)|
        # is real motion, not a jump; residual after subtracting v*2e
        # is the discontinuity (zero: both sides are the same function)
        dtb = 0.001
        pc = global_state(phases, tg)[2]
        va = (pc - global_state(phases, tg - dtb)[2]) / dtb
        vb = (global_state(phases, tg + dtb)[2] - pc) / dtb
        unit_bounds.append(dict(
            at_s=round(tg, 3), boundary=f"{u['key']}->{nxt['key']}",
            pos_jump_km=float(f'{np.linalg.norm((p2-p) - va*2e-6):.4g}'),
            pos_jump_rel=float(f'{np.linalg.norm((p2-p) - va*2e-6) / max(np.linalg.norm(pc), 1.0):.3g}'),
            aim_jump_deg=round(ang(a, a2), 3),
            quat_jump_deg=round(math.degrees(2 * math.acos(
                min(1, abs(float(np.dot(qa, qb)))))), 3),
            vel_dir_jump_deg=round(ang(va, vb), 3),
            speed_ratio=round(float(np.linalg.norm(vb) / np.linalg.norm(va)), 4),
            dissolve_next_s=u['dissolve_next_s']))
    for b in unit_bounds: print('unit', b)
    def r_at(tg, centre):
        return float(np.linalg.norm(global_state(phases, tg)[2] - centre))
    by_key = {u['key']: u for u in units}
    tiers = dict(
        solar_a=dict(t=[by_key['solar_a']['t_start'], by_key['solar_a']['t_end']],
                     r_au=[r_at(by_key['solar_a']['t_start'], np.zeros(3)) / AU,
                           r_at(by_key['solar_a']['t_end'], np.zeros(3)) / AU],
                     waypoints=[w[0] for w in by_key['solar_a']['wps']]),
        solar_b=dict(t=[by_key['solar_b']['t_start'], by_key['solar_b']['t_end']],
                     r_au=[r_at(by_key['solar_b']['t_start'], np.zeros(3)) / AU,
                           r_at(by_key['solar_b']['t_end'], np.zeros(3)) / AU],
                     waypoints=[w[0] for w in by_key['solar_b']['wps']]),
        solar_c=dict(t=[by_key['solar_c']['t_start'], by_key['solar_c']['t_end']],
                     r_au=[r_at(by_key['solar_c']['t_start'], np.zeros(3)) / AU,
                           r_at(by_key['solar_c']['t_end'], np.zeros(3)) / AU],
                     waypoints=[w[0] for w in by_key['solar_c']['wps']]),
        mw_a=dict(t=[by_key['mw_a']['t_start'], by_key['mw_a']['t_end']],
                  r_ly=[r_at(by_key['mw_a']['t_start'], meta['mw_centre']) / LY,
                        r_at(by_key['mw_a']['t_end'], meta['mw_centre']) / LY],
                  waypoints=[w[0] for w in by_key['mw_a']['wps']],
                  extras=by_key['mw_a']['extras']),
        mw_b=dict(t=[by_key['mw_b']['t_start'], by_key['mw_b']['t_end']],
                  r_ly=[r_at(by_key['mw_b']['t_start'], meta['mw_centre']) / LY,
                        r_at(by_key['mw_b']['t_end'], meta['mw_centre']) / LY],
                  waypoints=[w[0] for w in by_key['mw_b']['wps']],
                  extras=by_key['mw_b']['extras']),
        uni_a=dict(t=[by_key['uni_a']['t_start'], by_key['uni_a']['t_end']],
                   r_ly=[r_at(by_key['uni_a']['t_start'], meta['mw_centre']) / LY,
                         r_at(by_key['uni_a']['t_end'], meta['mw_centre']) / LY],
                   waypoints=[w[0] for w in by_key['uni_a']['wps']],
                   extras=by_key['uni_a']['extras']),
        uni_b=dict(t=[by_key['uni_b']['t_start'], by_key['uni_b']['t_end']],
                   waypoints=[w[0] for w in by_key['uni_b']['wps']],
                   extras=by_key['uni_b']['extras']),
        uni_c=dict(t=[by_key['uni_c']['t_start'], by_key['uni_c']['t_end']],
                   waypoints=[w[0] for w in by_key['uni_c']['wps']],
                   extras=by_key['uni_c']['extras']),
        galcenter_waypoints=[w[0] for w in by_key['galcenter']['wps']])
    rec_u = meta['rec_u']
    uni_samples = {}
    for t in [0, 20, 60, 72, 87, 91, 102, 106, 118, 119, 125, 132, 140]:
        r_ly = rec_u.s_of(t) / LY
        uni_samples[str(t)] = dict(
            r_ly=float(f'{r_ly:.6g}'), dlnr_dt=round(rec_u.dlnr_dt(t), 4),
            v_c=float(f'{rec_u.speed_exact(t) / C:.6g}'),
            sphere_deg=(round(2 * math.degrees(math.asin(46.5e9 / r_ly)), 2)
                        if r_ly > 46.5e9 else None))
    # crossing times inside universe phase (bisection on s_of)
    def uni_cross(r_ly):
        lo, hi = 0.0, 140.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if rec_u.s_of(mid) / LY < r_ly: lo = mid
            else: hi = mid
        return round((lo + hi) / 2, 2)
    ts = np.linspace(0, 140, 2801)
    dlnr = [rec_u.dlnr_dt(t) for t in ts]
    i_pk = int(np.argmax(dlnr))
    universe = dict(
        T=140.0, r0_ly=meta['mw_r1'] / LY, r1_ly=rec_u.s_of(140) / LY,
        r1_over_Robs=rec_u.s_of(140) / (46.5e9 * LY),
        v_start_c=float(f'{rec_u.speed_exact(0) / C:.6g}'),
        v_end_c=rec_u.speed_exact(140) / C,
        m0=round(rec_u.m0, 4), m1=rec_u.m1,
        dlnr_dt_peak=round(dlnr[i_pk], 4), dlnr_dt_peak_t=float(ts[i_pk]),
        dlnr_dt_min=float(f'{min(dlnr):.3g}'),
        t_cross_Robs=uni_cross(46.5e9),
        t_sphere_fits_45deg=uni_cross(46.5e9 / math.sin(math.radians(22.5))),
        sphere_deg_end=round(2 * math.degrees(math.asin(1 / 3.5)), 2),
        samples=uni_samples)
    print('tiers', json.dumps(tiers, ensure_ascii=False))
    print('universe', json.dumps(universe, ensure_ascii=False))
    # .se header verification against manifest units (run gen first)
    se_check = []
    for u in units:
        fn = f"{OUT}/{u['key']}.se"
        if not os.path.exists(fn):
            se_check.append(dict(key=u['key'], exists=False)); continue
        txt = open(fn).read()
        wps = re.findall(r'^Waypoint "([^"]+)"', txt, re.M)
        magn = re.findall(r'^Set GalaxyMagnLimit ([\d.]+)$', txt, re.M)
        ls = re.findall(r'^Set LabelsSize ([\d.]+)$', txt, re.M)
        bulk_on = re.findall(r'^Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets) true$', txt, re.M)
        se_check.append(dict(key=u['key'], exists=True,
                             waypoints=wps,
                             waypoints_match=wps == [w[0] for w in u['wps']],
                             galaxy_magn_limit_last=float(magn[-1]) if magn else None,
                             labels_size_last=float(ls[-1]) if ls else None,
                             bulk_labels_on=bulk_on))
    extra_se = sorted(fn for fn in os.listdir(OUT) if fn.endswith('.se')
                      and fn[:-3] not in by_key)
    print('se_check ok', all(c.get('waypoints_match') for c in se_check),
          'extra_se', extra_se)
    return dict(phases=rows, boundaries=bounds, planet_flyby=tang,
                total_s=meta['total'], units=[dict(
                    key=u['key'], start=round(u['t_start'], 4),
                    end=round(u['t_end'], 4), duration=round(u['duration'], 4),
                    waypoints=[w[0] for w in u['wps']], extras=u['extras'],
                    labels_size=u['labels_size'],
                    dissolve_next_s=u['dissolve_next_s']) for u in units],
                unit_boundaries=unit_bounds, tiers=tiers,
                universe=universe, se_check=se_check, extra_se=extra_se)

if __name__ == '__main__':
    phases, meta = build()
    if len(sys.argv) > 1 and sys.argv[1] == 'audit':
        res = audit(phases, meta)
        json.dump(res, open(f'{BASE}/audit_v8_numeric.json', 'w'),
                  ensure_ascii=False, indent=1)
        sys.exit(0)
    units = units_def(phases, meta)
    # se_v8 must contain exactly the manifest set (drop A-era
    # solar_lookback/mw_recede/universe_recede .se)
    for fn in os.listdir(OUT):
        if fn.endswith('.se'):
            os.remove(os.path.join(OUT, fn))
    manifest = []
    for u in units:
        key, t_start, T = u['key'], u['t_start'], u['duration']
        centre = u['centre']
        preroll, tail = 8.0, 4.0
        lines = ['ClearSplinePaths', f'SplinePath "v8_{key}" {{',
                 f'Body "{u["body"]}"', f'Parent "{u["parent"]}"', 'SyncRot false',
                 f'Duration {preroll + T + tail:.4f}',
                 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
                 'StereoSpline "Catmull-Rom"']
        def knot(t, t_start=t_start, centre=centre):
            _, _, p, a, uu = global_state(phases, t_start + t)
            return p - centre, quat_from_aim(a, uu)
        p0, q0 = knot(-preroll)
        lines.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
        lines.append('SplineData {'); pq = None
        n = math.ceil((preroll + T + tail) / 0.2)
        for i in range(n + 1):
            tt = min(i * 0.2, preroll + T + tail); t = tt - preroll
            p, q = knot(t)
            if pq is not None and np.dot(q, pq) < 0: q = -q
            pq = q; pp = p / PC
            lines.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, '
                         f'{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
        lines += ['}', '}', f'Select "v8_{key}"', 'Goto { Time 0 }',
                  f'PlaySplinePath "v8_{key}"', f'Wait {preroll + T + tail:.4f}']
        ph_names = [ph['name'] for ph in phases
                    if ph['t0'] < u['t_end'] - 1e-9 and
                    ph['t0'] + ph['T'] > t_start + 1e-9]
        meta_lines = [f'// v8 {key} start={t_start:.3f}s duration={T:.3f}s '
                      f'preroll={preroll}s tail={tail}s spline=v8_{key} '
                      f'waypoints={",".join(w[0] for w in u["wps"])} '
                      f'extras={u["extras"]} labels_size={u["labels_size"]} '
                      f'dissolve_next={u["dissolve_next_s"]}s']
        for n_ in ph_names:
            ph = [p for p in phases if p['name'] == n_][0]
            v0 = np.linalg.norm(vel_at(phases, ph['t0'] + 0.05))
            v1 = np.linalg.norm(vel_at(phases, ph['t0'] + ph['T'] - 0.05))
            turn = ph['turn']
            turn_s = (f"turn hold={turn['t_hold']}s dur={turn['t_turn']}s "
                      f"trap" if turn else 'no turn, track centre')
            meta_lines.append(
                f"// phase {n_} t=[{ph['t0']:.1f},{ph['t0']+ph['T']:.1f}]s "
                f"T={ph['T']:.1f}s frame={ph['frame']} "
                f"v_start={v0:.6g}km/s v_end={v1:.6g}km/s {turn_s} "
                f"prev={ph['prev_cn']} next={ph['next_cn']}")
        meta_lines.append('// slice of one global trajectory; boundary '
                          'pos/vel/aim/quat continuous '
                          '(audit_v8_numeric.json)')
        L = meta_lines + header_v8(u['wps'], u['extras'], u['labels_size']) + [''] + lines
        open(f'{OUT}/{key}.se', 'w').write('\n'.join(L) + '\n')
        manifest.append(dict(key=key, file=f'{key}.se',
                             duration=round(T, 4), record_dur=round(T + 4, 4),
                             start=round(t_start, 4), end=round(u['t_end'], 4),
                             nav=u['nav'], target=u['cn'], phases=ph_names,
                             body=u['body'], parent=u['parent'],
                             waypoints=[w[0] for w in u['wps']],
                             extras=u['extras'],
                             labels_size=u['labels_size'],
                             dissolve_next_s=u['dissolve_next_s']))
        print(key, round(T, 3), 'cum', round(u['t_end'], 3),
              'wps', len(u['wps']), 'dissolve_next', u['dissolve_next_s'])
    # timeline: one row per global second (HUD reads by t; segment is the
    # recording unit containing that second)
    timeline = []
    for sec in range(int(meta['total']) + 1):
        tg = float(sec)
        ph, t, p, a, uu = global_state(phases, tg)
        unit = [u for u in units if u['t_start'] <= tg < u['t_end']] or [units[-1]]
        unit = unit[0]
        v = 0.0 if tg >= meta['total'] else np.linalg.norm(vel_at(phases, tg))
        nav_t = ph['nav']
        r_mw = np.linalg.norm(p - meta['mw_centre']) if ph['frame'] == 'galactic' else None
        if ph['name'] == 'mw_recede' and r_mw > 200000 * LY:
            nav_t = 'off'
        if ph['name'] in ('pluto_recede', 'solar_recede') and np.linalg.norm(p) > 0.3 * LY:
            nav_t = 'galaxy'
        target = ph['hud_cn']
        sphere_deg, annot_alpha = None, 0.0
        if ph['name'] == 'universe_recede':
            r_ly = r_mw / LY
            if r_ly > 46.5e9:
                target = '可观测宇宙全貌'
                sphere_deg = round(2 * math.degrees(math.asin(46.5e9 / r_ly)), 2)
            annot_alpha = round(min(max((t - 119.0) / 7.0, 0.0), 1.0), 3)
        dist_t = np.linalg.norm(ph['hud_centre'] - p)
        timeline.append(dict(
            t=tg, segment=unit['key'], phase=ph['name'],
            target=target, state=ph['state'](t), nav=nav_t,
            camera=ph['camera'](t), speed_km_s=float(f'{v:.6g}'),
            c_multiple=float(f'{v / C:.6g}'),
            dist_target_km=float(f'{dist_t:.6g}'),
            dist_earth_ly=float(f"{np.linalg.norm(p - (meta['H']['earth'] if ph['frame']=='solar' else np.zeros(3))) / LY:.6g}"),
            dist_sun_au=float(f'{np.linalg.norm(p) / AU:.6g}'),
            dist_mw_ly=(float(f'{r_mw / LY:.6g}') if r_mw is not None else None),
            shrink_rate_per_s=float(f'{v / dist_t:.6g}') if dist_t > 0 else 0.0,
            observable_sphere_deg=sphere_deg,
            annotation_alpha=annot_alpha,
            waypoints=[w[0] for w in unit['wps']],
            galaxy_magn_limit=unit['extras'].get('GalaxyMagnLimit', 7),
            aim_to_next_deg=round(ang(a, ph['next_centre'] - p), 2)
            if np.linalg.norm(ph['next_centre'] - p) > 0 else 0.0,
            head_to_next_deg=(180.0 if tg >= meta['total'] else
                              round(ang(vel_at(phases, tg),
                                        ph['next_centre'] - p), 2))
            if np.linalg.norm(ph['next_centre'] - p) > 0 else 0.0))
    json.dump(manifest, open(f'{BASE}/manifest_v8.json', 'w'),
              ensure_ascii=False, indent=1)
    json.dump(timeline, open(f'{BASE}/timeline_v8.json', 'w'),
              ensure_ascii=False)
    gal_pos = {k: (v / LY).tolist() for k, v in meta['P'].items()}
    json.dump(dict(note='designed chain, Sun at origin, units ly; MUST replace '
                        'with SpaceEngine-calibrated relative positions before '
                        'recording', positions_ly=gal_pos),
              open(f'{BASE}/galactic_positions_v8.json', 'w'),
              ensure_ascii=False, indent=1)
    print('total', meta['total'], 'units', len(units))
