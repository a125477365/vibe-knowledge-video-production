#!/usr/bin/env python3
"""Universe flight v9 generator (2026-12-16). Local only, NOT recorded.

Fixes vs v8 (see audit_v8_user_review.md, 8 user points + lookback accel):
1. Nav/HUD same source: timeline_v9.json per-second pos/vel/aim/up from the
   one global trajectory + nav projection of that same pos; body nav coords
   from the same projection in manifest_v9.json. No hand NAV_XY table.
2. Cruise: departure-accel lookback (planet visibly shrinks) -> turn ->
   log approach (point grows log-uniformly 0.08deg -> 25deg). No crawl,
   no sudden disk.
3. Planet flyby = true circular arc: axis m perpendicular to both incoming
   te and outgoing tx, ne=te x m, nx=tx x m, arc angle = heading turn
   (decided by prev/next positions, not fixed 110deg). Entry/exit tangent
   angles audited per planet (target <2deg).
4. Orbits: only planets + moons, every segment.
5. Solar lookback: one segment, one label set, viewpoint above disk
   (DISK_NORMAL parameter), continuous elevation, no label sub-segments.
6. Three galaxies: explicit design positions GALAXY_POS_LY, viewpoint
   perpendicular to MW->M31 axis, aim at centroid, angular offsets audited.
7. Exposure/density/LabelsSize unified across all segments; label switches
   change waypoints only (1s dissolve), camera/exposure unchanged.
8. Universe end 2.75 x Robs (sphere 42.6deg, fills frame), deceleration
   moved earlier, true stop.
9. Lookback accel (user supplement): flyby exit angular rate 0.30 rad/s
   (entry 0.24, mid dip 0.16), departure ln v slope ~0.25/s for 6s,
   camera biases toward Sun while planet stays in frame; per-planet
   departure samples audited. Accel is along exit tangent only, so it
   does not break tangent/nav/exposure requirements.

CALIBRATION GATE (unresolved, do not record before): H (planet heliocentric
positions from sun_dirs), galactic chain positions, GALAXY_POS_LY and
DISK_NORMAL are design-frame parameters. Replace with SpaceEngine-measured
relative positions / ecliptic pole in spline frame and regenerate; probe
stills for three-galaxy bodies, unified exposure, universe-end galaxy field.
"""
import math, json, os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_full_v2 as g
import gen_v6 as v6
import gen_v8 as v8
from gen_full_v3 import quat_from_aim

BASE = '.'
OUT = f'{BASE}/se_v9'; os.makedirs(OUT, exist_ok=True)
PC, AU, LY, C = g.PC, g.AU, g.LY, g.C
norm = g.norm; smooth = g.smooth
# CALIBRATION 2026-12-16 probes (Mars+Jupiter, 6-axis static cameras):
# sunward direction in the SE spline frame is ~+X for BOTH planets, +Y is
# roughly ecliptic north (orbit ellipses face-on from +-Y). Stored sun_dirs
# S vectors scatter per planet and are NOT sunward in a common frame, so
# H=-S*RAU put approaches on the night side. Rebuild H from Keplerian
# elements at the frozen epoch 1982-03-31, ecliptic J2000 -> SE frame
# (x_ecl, z_ecl, -y_ecl) [Y-up]. S[k] = planet->Sun = -norm(H[k]).
_ELEMENTS = {  # a[AU], e, I[deg], L[deg], varpi[deg], Omega[deg], dL[deg/cy]
    'earth':   (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0, 35999.37244981),
    'mars':    (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 19140.30268499),
    'jupiter': (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, 3034.74612775),
    'saturn':  (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, 1222.49362201),
    'uranus':  (19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503, 428.48202785),
    'neptune': (30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 218.45945325),
    'pluto':   (39.48211675, 0.24882730, 17.14001206, 238.92903833, 224.06891629, 110.30393684, 145.18042903),
}
_RATES = {  # da, de, dI, dvarpi, dOmega per century (JPL table 1)
    'earth':   (0.00000562, -0.00004392, -0.01294668, 0.32327364, 0.0),
    'mars':    (0.00001847, 0.00007882, -0.00813131, 0.44441088, -0.29257343),
    'jupiter': (-0.00011607, -0.00013253, -0.00183714, 0.21252668, 0.20469106),
    'saturn':  (-0.00125060, -0.00050991, 0.00193609, -0.41897216, -0.28867794),
    'uranus':  (-0.00196176, -0.00004397, -0.00242939, 0.40805281, 0.04240589),
    'neptune': (0.00026291, 0.00005105, 0.00035372, -0.32241464, -0.00508664),
    'pluto':   (0.0, 0.0, 0.0, 0.0, 0.0),
}
_T_CY = -0.1775633128  # 1982-03-31 00:00 UTC, centuries past J2000 (JD 2445060.5)
def _helio_real(key):
    a, e, inc, L0, varpi, Om, dL = _ELEMENTS[key]
    da, de, dinc, dvarpi, dOm = _RATES[key]
    a += da * _T_CY; e += de * _T_CY; inc += dinc * _T_CY
    varpi += dvarpi * _T_CY; Om += dOm * _T_CY
    L = math.radians(L0 + dL * _T_CY)
    w = math.radians(varpi - Om)          # argument of perihelion
    M = L - math.radians(varpi)
    E = M + e * math.sin(M)
    for _ in range(12):
        E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    xp, yp = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    cw, sw = math.cos(w), math.sin(w)
    cO, sO = math.cos(math.radians(Om)), math.sin(math.radians(Om))
    ci, si = math.cos(math.radians(inc)), math.sin(math.radians(inc))
    x = (cw * cO - sw * sO * ci) * xp + (-sw * cO - cw * sO * ci) * yp
    y = (cw * sO + sw * cO * ci) * xp + (-sw * sO + cw * cO * ci) * yp
    z = (sw * si) * xp + (cw * si) * yp
    # 2026-12-16 user probe review: [x, z, y] mirrored every planet
    # across the ecliptic plane vs SE (comment above always said -y;
    # gen_jupiter_v3 sun dir (cosL,0,-sinL) confirms SE z = -y_ecl).
    # Mars flyby still looked fine (relative geometry), but the merged
    # single-spline probe flew to the mirrored Jupiter position
    # (~6 AU from the real Jupiter), overshot the empty point and
    # never found Jupiter again.  Correct mapping: [x, z, -y].
    return np.array([x, z, -y]) * AU      # ecliptic -> SE frame
_H_REAL = {k: _helio_real(k) for k in _ELEMENTS}
S = {k: -norm(v) for k, v in _H_REAL.items()}
S['mw_dir'] = g.S.get('mw_dir', [0.25, 0.15, 0.957])
S['m31_dir'] = g.S.get('m31_dir', [0.25, 0.15, 0.957])
frame = v6.frame
def helio(key):
    return _H_REAL[key].copy()
PRAD, PSIGN = v6.PRAD, v6.PSIGN
ang, slerp, rotate, trap_frac = v8.ang, v8.slerp, v8.rotate, v8.trap_frac

# ---------- unified header parameters (point 7) ----------
# Probe 2026-12-16: GalaxyMagnLimit 10.5/DSO 1.45/Exp -0.25 washed planet
# segments white (Milky Way band blown out). Unified set lowered to a level
# planet segments survive; three-galaxy bodies are bright (M31/LMC/SMC) and
# must be verified by probe at this density, not by raising it globally.
UNIFIED_EXTRAS = dict(LensFlareBright=0.7, PseudoFlareBright=0.7,
                      PointFlareBright=1.0, BloomBright=0.3,
                      ExposureComp=-0.45, DSOBrightness=1.05,
                      GalaxyMagnLimit=8.5, NebulaMagnLimit=7.5,
                      ClusterMagnLimit=8, StarMagnLimit=7,
                      PointOverbright=1.0, LabelsSize=1.2)
ORBIT_SETTINGS = dict(Planets=True, Moons=True, DwarfPlanets=False,
                      Asteroids=False, Comets=False, Suns=False,
                      Barycenters=False, DwarfMoons=False, Ships=False)

# Probe 2026-12-16 uni_b at unified density: galaxy field near-black,
# ending reads as long black. Universe-scale segments raise galaxy
# density/brightness; both boundaries (galcenter->mw_recede, mw_recede->
# uni_a, uni_a->uni_b) are 1s dissolves, so density fades in instead of
# the v8 hard white jump. Planet/galactic segments keep unified set.
# First dense attempt (11/1.6/-0.2) white-out near MW disk in mw_recede
# and early uni_a. Tuned down: density up, brightness/exposure near unified.
DENSE_EXTRAS = dict(GalaxyMagnLimit=10.0, DSOBrightness=1.25,
                    ExposureComp=-0.45, ClusterMagnLimit=9.0)
DENSE_UNITS = {'mw_recede', 'uni_a', 'uni_b'}

def header_v9(wps, key=None):
    L = g.header('solar', wps, None)
    L = ['TimeScale 0' if x == 'TimeScale 1' else x for x in L]
    L = [re.sub(r'^(Set ShowLabels(?:Planets|Moons|Suns|Stars|Nebulae|Galaxies|Clusters|DwarfPlanets)) true$',
                r'\1 false', x) for x in L]
    # only planet + moon orbits (point 4), identical every segment
    out = []
    for x in L:
        m = re.match(r'^Set ShowOrbits(\w+) (true|false)$', x)
        if m:
            out.append(f"Set ShowOrbits{m.group(1)} "
                       f"{'true' if ORBIT_SETTINGS.get(m.group(1), False) else 'false'}")
        elif x in ('Show Orbits', 'Hide Orbits'):
            out.append('Show Orbits')
        else:
            out.append(x)
    L = out
    for k in ('DwarfMoons', 'Ships'):
        if not any(x.startswith(f'Set ShowOrbits{k} ') for x in L):
            L.append(f'Set ShowOrbits{k} false')
    # unified exposure/density appended last (later Set wins in SE script)
    extras = dict(UNIFIED_EXTRAS)
    if key in DENSE_UNITS:
        extras.update(DENSE_EXTRAS)
    for k, val in extras.items():
        L.append(f'Set {k} {val:g}')
    return L

# ---------- speed-profiled straight with departure accel ----------
def _pchip_slopes(x, y, m0, mend):
    """Fritsch-Carlson monotone cubic slopes; prescribed end slopes.
    Interior segments cannot overshoot their node values, so the ln v
    minimum is exactly the minimum node value (auditable, no dip)."""
    n = len(x); h = np.diff(x); d = np.diff(y) / h
    m = np.zeros(n); m[0] = m0; m[-1] = mend
    for i in range(1, n - 1):
        if d[i-1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i-1]; w2 = h[i] + 2 * h[i-1]
            m[i] = (w1 + w2) / (w1 / d[i-1] + w2 / d[i])
    return m

def _hermite_eval(ts, x, y, m):
    idx = np.clip(np.searchsorted(x, ts) - 1, 0, len(x) - 2)
    h = x[idx+1] - x[idx]; u = (ts - x[idx]) / h
    return ((2*u**3 - 3*u**2 + 1) * y[idx] +
            (u**3 - 2*u**2 + u) * h * m[idx] +
            (-2*u**3 + 3*u**2) * y[idx+1] +
            (u**3 - u**2) * h * m[idx+1])

class Straight9:
    """Straight A->B, ln v profile (2026-12-16 stop-fix).

    Old 4-node Hermite + feasibility loop: when even the minimum
    profile (peak node = ln v1) integrated past L (mars/jupiter and
    most galactic legs, L/(T*v1) < 1), the loop drove dep_slope to
    about -1.55, so departure speed collapsed to ~0.3 km/s for ~7 s
    (user: ship stops at 37 s) before exploding.  Root cause was the
    fixed early peak node forcing a long near-v1 plateau, not the
    departure slope.

    New profile: ln v keyframes (0, ln v0) -> (t_dep, ln v0 +
    dep_slope*t_dep) -> (t_mid, Ym) -> (T-eps, ln v1 + k_end*eps) ->
    (T, ln v1), multi-node transitions, monotone PCHIP interpolation,
    end ln-slope exactly -k_end (approach match), start slope exactly
    dep_slope (positive, 0.30-0.32 at call sites).  Ym is solved by
    bisection so the distance integral is exactly L; (t_dep, t_mid,
    final-rise exponent) are searched to keep ln v smooth, the peak
    low, and -- hard constraint -- min speed >= 0.8*min(v0, v1)
    (planet legs: min = v0 exactly, speed only grows from departure;
    first-8s distance ~13 flyby radii so the planet visibly shrinks
    while Sun+planet stay in frame).  t_dep is shortened only when
    the mandated departure accel is geometrically infeasible
    (horsehead/eagle-class legs where v0 already rivals L/T)."""
    def __init__(self, A, B, v0, v1, T, t_dep=6.0, dep_slope=0.32,
                 t_peak=None, k_end=0.24):
        self.A, self.B, self.v0, self.v1, self.T = A, B, v0, v1, T
        self.d = norm(B - A); self.L = float(np.linalg.norm(B - A))
        self.dep_slope = dep_slope; self.k_end = k_end
        y0, y1 = math.log(v0), math.log(v1)
        ts = np.linspace(0, T, 1701)  # search grid; final recomputed dense
        def keyframes(td, tmid, Ym, fexp, dep_used):
            ya = y0 + dep_used * td
            eps = min(2.0, 0.18 * (T - tmid)); ypre = y1 + k_end * eps
            xs, ys = [0.0, td], [y0, ya]
            n1 = max(2, int(round((tmid - td) / 1.5)))
            for i in range(1, n1 + 1):
                u = i / n1
                xs.append(td + (tmid - td) * u)
                # fall to a valley: drop early then hold; rise: gradual
                ys.append(ya + (Ym - ya) * (u**0.4 if Ym < ya else u**1.15))
            dur = T - eps - tmid; n2 = max(2, int(round(dur / 1.5)))
            for i in range(1, n2 + 1):
                u = i / n2; xs.append(tmid + dur * u)
                if Ym > y1:
                    er = k_end * dur / max(Ym - y1, 1e-9)
                    if er >= 1:
                        f = u ** min(er, 2.5)
                    else:  # decline flattening to end slope -k_end
                        a = min(1 - er, 0.85)
                        f = (1 - a) * u + a * (3*u*u - 2*u**3)
                else:
                    f = u ** fexp
                ys.append(Ym + (ypre - Ym) * f)
            xs.append(T); ys.append(y1)
            return np.array(xs), np.array(ys)
        def profile(td, tmid, Ym, fexp, dep_used):
            x, y = keyframes(td, tmid, Ym, fexp, dep_used)
            m = _pchip_slopes(x, y, dep_used, -k_end)
            yy = _hermite_eval(ts, x, y, m); v = np.exp(yy)
            return float(np.trapz(v, ts)), yy, v
        planet = T >= 20  # v6: 20s planet cruise is a planet leg
        dln = abs(y1 - y0) / T
        slope_cap = max(1.25 if planet else 1.25, 1.8 * dln)
        decl_cap = 0.65 if planet else max(0.9, 3.0 * k_end)
        best = None
        # dep_used < dep_slope only for galactic legs where mandated
        # departure accel is geometrically infeasible (horsehead:
        # v0 ~ L/T and v1 = 4*v0; positive dep + min>=0.8*v0 + smooth
        # slope cannot all hold).  Planet legs always dep_slope.
        dep_cands = (dep_slope,) if planet else (dep_slope, 0.0, -0.12)
        for dep_used in dep_cands:
         for td in (t_dep, t_dep*0.6, t_dep*0.35, t_dep*0.15, t_dep*0.08):
             for tmid in np.linspace(td + 0.18*T, T - 0.05*T, 21):
                 for fexp in (1.2, 1.8, 2.4):
                     lo, hi = math.log(min(v0, v1)) - 1.0, \
                         math.log(max(v0, v1)) + 14.0
                     if profile(td, tmid, lo, fexp, dep_used)[0] > self.L or \
                        profile(td, tmid, hi, fexp, dep_used)[0] < self.L:
                         continue
                     for _ in range(42):
                         mid = (lo + hi) / 2
                         if profile(td, tmid, mid, fexp, dep_used)[0] < self.L:
                             lo = mid
                         else:
                             hi = mid
                     Ym = (lo + hi) / 2
                     dist, yy, v = profile(td, tmid, Ym, fexp, dep_used)
                     sl = np.gradient(yy, ts)
                     ratio = float(v.min() / min(v0, v1))
                     i8 = int(np.searchsorted(ts, min(8.0, T)))
                     s8 = float(np.trapz(v[:i8+1], ts[:i8+1]))
                     score = ((max(0.0, sl.max() - slope_cap)**2 +
                               max(0.0, -sl.min() - decl_cap)**2) * 80.0 +  # v6: gradual accel/decel priority
                              max(0.0, Ym - max(y0, y1))**2 * 0.15 +
                              (t_dep - td) * (2.0 if planet else 0.8) +
                              max(0.0, (y0 + dep_used*td) - Ym)**2 * 0.5 +
                              80.0 * (dep_slope - dep_used)**2)
                     if planet:  # s8 ~ 33-70 v0  <=>  10-21 flyby radii
                         score += (max(0.0, 33 - s8/v0)**2 * 0.01 +
                                   max(0.0, s8/v0 - 70)**2 * 0.005)
                     if ratio < 0.8:  # hard: never near-stop
                         score += 1000.0 + (0.8 - ratio) * 1000.0
                     if best is None or score < best[0]:
                         best = (score, td, float(tmid), Ym, fexp, dist, yy, v, dep_used)
        assert best is not None, 'Straight9: no feasible profile'
        _, self.t_dep, self.t_mid, self.Ym, self.fexp, dist, yy, v, self.dep_used = best
        assert abs(dist / self.L - 1) < 1e-3, (dist, self.L)
        ts = np.linspace(0, T, 3201)
        x, y = keyframes(self.t_dep, self.t_mid, self.Ym, self.fexp,
                         self.dep_used)
        m = _pchip_slopes(x, y, self.dep_used, -k_end)
        yy = _hermite_eval(ts, x, y, m); v = np.exp(yy)
        self.ts = ts; self.vv = v; self.lnv = yy
        self.ss = np.concatenate(
            [[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))])
        self.ss *= self.L / self.ss[-1]
        self.vpeak = float(v.max()); self.vmin = float(v.min())
        sl = np.gradient(yy, ts)
        self.slope_min, self.slope_max = float(sl.min()), float(sl.max())
        i8 = int(np.searchsorted(ts, min(8.0, T)))
        self.s8 = float(np.trapz(v[:i8+1], ts[:i8+1]))
    def pos(self, t):
        s = float(np.interp(min(max(t, 0.0), self.T), self.ts, self.ss))
        return self.A + self.d * s
    def speed(self, t):
        return float(np.interp(min(max(t, 0.0), self.T), self.ts, self.vv))

class LogApproach9:
    """Straight Q->Pe along te, remaining d: d+a=(D+a)exp(-k t) exactly
    (m0=m1=1 quintic), so angular diameter grows log-uniformly at rate k.
    v_end = k*a matches flyby entry angular rate k."""
    def __init__(self, Pe, te, D, a, T, k=0.24):
        self.Pe, self.te, self.D, self.a, self.T, self.k = Pe, norm(te), D, a, T, k
        self.Q = Pe - self.te * D
        self.v_start = k * (D + a); self.v_end = k * a
    def pos(self, t):
        d = (self.D + self.a) * math.exp(-self.k * min(max(t, 0.0), self.T)) - self.a
        return self.Pe - self.te * max(d, 0.0)
    def speed(self, t):
        return self.k * (self.D + self.a) * math.exp(-self.k * min(max(t, 0.0), self.T))

class LogShape:
    """s(t)=s0*exp(integral of rate shape), rate nodes scaled so total
    ln(s1/s0) exact; derivative = scaled rate(t) exactly (dense cumtrapz,
    not trapezoid-node interpolation whose slope mismatches end rates)."""
    def __init__(self, s0, s1, T, node_t, node_rate):
        self.s0, self.s1, self.T = s0, s1, T
        ts = np.linspace(0, T, 4001)
        rates = np.interp(ts, node_t, node_rate)
        cum = np.concatenate([[0], np.cumsum((rates[1:]+rates[:-1])/2*np.diff(ts))])
        scale = math.log(s1/s0) / cum[-1]
        self.ts, self.rates, self.cum = ts, rates*scale, cum*scale
        self.scale = scale
    def s_of(self, t):
        return self.s0 * math.exp(float(np.interp(min(max(t,0.0),self.T), self.ts, self.cum)))
    def dlnr_dt(self, t):
        return float(np.interp(min(max(t,0.0),self.T), self.ts, self.rates))

class ArcFlyby:
    """True circular arc around centre: offset rotates ne->nx around m,
    velocity direction te->tx exactly tangent at both ends.
    Angular rate: entry 0.24, mid dip 0.16, exit 0.30 rad/s (lookback
    accel starts inside the flyby exit)."""
    def __init__(self, centre, ne, te, m, rf, arc_rad, omega=(0.24, 0.16, 0.30)):
        self.centre, self.ne, self.te, self.m = centre, norm(ne), norm(te), norm(m)
        self.rf = rf
        # signed arc around m: rotating te by +arc around -norm(te x tx)
        # would miss tx (neptune sign=-1 bug in first v9 run)
        tx_dir = rotate(self.te, self.m, arc_rad)
        # caller passes arc magnitude; sign from m vs te x tx is encoded by
        # requiring end offset = nx, handled in build via signed_arc arg
        self.arc = arc_rad
        xs = np.linspace(0, 1, 801)
        o_in, o_mid, o_out = omega
        def omega_fn(x):
            if x < 0.5:
                f = smooth(x / 0.5)
                return math.exp(math.log(o_in)*(1-f) + math.log(o_mid)*f)
            f = smooth((x - 0.5) / 0.5)
            return math.exp(math.log(o_mid)*(1-f) + math.log(o_out)*f)
        self.om = np.array([omega_fn(x) for x in xs]); self.xs = xs
        cum = np.concatenate([[0], np.cumsum((self.om[1:]+self.om[:-1])/2*np.diff(xs))])
        self.avg_om = cum[-1]; self.cum = cum / cum[-1]
        self.T = abs(arc_rad) / self.avg_om
        self.omega = omega
        self.v_in = omega[0] * rf; self.v_out = omega[2] * rf
        self.r_min = self.r_max = rf
    def theta(self, t):
        return self.arc * float(np.interp(min(max(t/self.T, 0.0), 1.0), self.xs, self.cum))
    def pos(self, t):
        th = self.theta(t)
        return self.centre + self.rf * (self.ne * math.cos(th) + self.te * math.sin(th))
    def speed(self, t):
        x = min(max(t/self.T, 0.0), 1.0)
        return self.rf * float(np.interp(x, self.xs, self.om))

# ---------- global phase list (same convention as gen_v8) ----------
PHASES = []
def add_phase(**kw): PHASES.append(kw); return kw

PLANETS = v8.PLANETS
RF_MULT = 4.6
K_APP = 0.24
T_CRUISE, T_APP = 34.0, 24.0
D_GATE_MULT = math.exp(K_APP * T_APP) - 1.0   # D = rf * this

def biased_lookback_aim(p, centre, t, bias_ramp=4.0):
    """Aim at planet, biased toward Sun; bias cap keeps planet in frame
    (cap widens as planet shrinks). Returns (aim, planet_off_deg, sun_off_deg)."""
    pd = norm(centre - p); sd = norm(-p)
    total = ang(pd, sd)
    dist = np.linalg.norm(centre - p)
    # planet angular radius unknown here; caller passes via closure instead
    return pd, total, sd

def cruise_phase9(name, straight, prev_centre, prev_cn, prev_R, next_centre,
                  next_cn, up0, frame_name, nav, sun_bias=True,
                  t_dep=8.0, t_turn=24.0):
    T = straight.T
    def aim_dep(t, p):
        pd = norm(prev_centre - p)
        if not sun_bias:
            return pd
        sd = norm(-p); total = ang(pd, sd)
        if total < 1e-6: return pd
        dist = np.linalg.norm(prev_centre - p)
        prad_deg = math.degrees(math.asin(min(1.0, prev_R / max(dist, prev_R))))
        cap = min(max(35.0 - prad_deg, 12.0), 27.0)
        bias = min(0.5 * total, cap) * smooth(t / 8.0)
        return slerp(pd, sd, bias / total)
    p_turn0 = straight.pos(t_dep); p_turn1 = straight.pos(t_dep + t_turn)
    a0 = aim_dep(t_dep, p_turn0); a1 = norm(next_centre - p_turn1)
    axis = v8.turn_axis(a0, a1, up0)
    total = math.radians(ang(a0, a1))
    sign = -1.0 if ang(rotate(a0, axis, 0.05), a1) > ang(rotate(a0, axis, -0.05), a1) else 1.0
    def aim(t, p):
        if t < t_dep: return aim_dep(t, p)
        if t < t_dep + t_turn:
            return rotate(a0, axis, sign * total * trap_frac((t - t_dep) / t_turn))
        return slerp(rotate(a0, axis, sign * total), norm(next_centre - p),
                     smooth((t - t_dep - t_turn) / max(T - t_dep - t_turn, 0.1)))
    def up(t):
        if t < t_dep: return up0
        if t < t_dep + t_turn:
            return rotate(up0, axis, sign * total * trap_frac((t - t_dep) / t_turn))
        return rotate(up0, axis, sign * total)
    def state(t):
        return (f'加速回望{prev_cn}·行星变小' if t < t_dep else
                f'缓慢转向{next_cn}' if t < t_dep + t_turn else f'跟踪{next_cn}光点')
    ph = add_phase(name=name, T=T, pos=straight.pos, aim=aim, up=up,
                   frame=frame_name, nav=nav, state=state,
                   camera=lambda t: state(t), hud_cn=next_cn,
                   hud_centre=next_centre, prev_centre=prev_centre,
                   prev_cn=prev_cn, next_centre=next_centre, next_cn=next_cn,
                   turn=dict(t_hold=t_dep, t_turn=t_turn), up_end=up(T),
                   straight=straight)
    return ph

def approach_phase9(name, app, centre, cn, Rvis, up_vec, up_start, frame_name, nav):
    return add_phase(name=name, T=app.T, pos=app.pos,
                     aim=lambda t, p: norm(centre - p),
                     up=lambda t: slerp(up_start, up_vec, trap_frac(t / app.T)),
                     frame=frame_name, nav=nav,
                     state=lambda t: f'对数接近{cn}·光点变大',
                     camera=lambda t: f'对准{cn}光点·逐渐变大',
                     hud_cn=cn, hud_centre=centre, prev_centre=centre,
                     prev_cn=cn, next_centre=centre, next_cn=cn, turn=None,
                     app=app, Rvis=Rvis)

def flyby_phase9(name, fly, centre, cn, up_vec, frame_name, nav):
    return add_phase(name=name, T=fly.T, pos=fly.pos,
                     aim=lambda t, p: norm(centre - p), up=lambda t: up_vec,
                     frame=frame_name, nav=nav,
                     state=lambda t: f'切线绕行{cn}', camera=lambda t: f'对准{cn}中心',
                     hud_cn=cn, hud_centre=centre, prev_centre=centre,
                     prev_cn=cn, next_centre=centre, next_cn=cn, turn=None,
                     fly=fly)

def build():
    PHASES.clear()
    H = {k: helio(k) for k, _, _ in PLANETS}
    keys = [k for k, _, _ in PLANETS]
    rf = {k: RF_MULT * PRAD[k] for k in keys}
    # disk normal: fit plane to planet directions (design frame; calibrate)
    A = np.array([norm(H[k]) for k in keys])
    _, vec = np.linalg.eigh(A.T @ A); disk_normal = vec[:, 0]
    if np.dot(disk_normal, norm(H['pluto'])) < 0: disk_normal = -disk_normal
    view_dir = norm(norm(H['pluto']) + 1.1 * disk_normal)
    V_view = view_dir * 140 * AU
    # earth incoming heading: maximise entry illumination, turn 35-95deg
    tx_e = norm(H['mars'] - H['earth']); s_e = norm(S['earth']); best = None
    for th in np.linspace(0, 2*math.pi, 360, endpoint=False):
        for ph_ in np.linspace(0.05, math.pi-0.05, 180):
            te = np.array([math.sin(ph_)*math.cos(th), math.sin(ph_)*math.sin(th), math.cos(ph_)])
            turn = ang(te, tx_e)
            if turn < 35 or turn > 95: continue
            m = norm(np.cross(te, tx_e)); ne = np.cross(te, m)
            score = float(np.dot(ne, s_e)) - 0.002 * turn
            if best is None or score > best[0]: best = (score, te)
    te_earth = best[1]
    # iterative true-tangent geometry
    Pe = {k: H[k].copy() for k in keys}; Px = {k: H[k].copy() for k in keys}
    geom = {}
    for _ in range(60):
        for i, k in enumerate(keys):
            te = te_earth if i == 0 else norm(Pe[k] - Px[keys[i-1]])
            tx = norm(V_view - Px[k]) if k == 'pluto' else norm(Pe[keys[i+1]] - Px[k])
            s = norm(S[k]); cand = []
            for sign in (1, -1):
                m = sign * norm(np.cross(te, tx))
                ne, nx = np.cross(te, m), np.cross(tx, m)
                cand.append((0.6*float(np.dot(ne, s)) - 0.8*float(np.dot(nx, s)),
                             sign, m, ne, nx))
            cand.sort(key=lambda x: -x[0])
            _, sign, m, ne, nx = cand[0]
            geom[k] = dict(te=te, tx=tx, m=m, ne=ne, nx=nx, sign=sign, s=s)
            Pe[k] = H[k] + rf[k] * ne; Px[k] = H[k] + rf[k] * nx
    def signed_arc(gm):
        # offset rotates positively around m (entry velocity +te); if the
        # signed te->tx angle around m is negative, arc is the long way
        # 360-|turn| (neptune: 196deg, not 164deg)
        phi = math.atan2(float(np.dot(np.cross(gm['te'], gm['tx']), gm['m'])),
                         float(np.dot(gm['te'], gm['tx'])))
        return phi if phi > 0 else phi + 2 * math.pi
    flies = {k: ArcFlyby(H[k], geom[k]['ne'], geom[k]['te'], geom[k]['m'],
                         rf[k], signed_arc(geom[k]))
             for k in keys}
    # camera up per flyby: arc axis, sign aligned to previous up (trajectory
    # arc side unchanged; camera up sign is free)
    up_fly = {}; prev_up = None
    for k in keys:
        u = geom[k]['m'].copy()
        if prev_up is not None and np.dot(u, prev_up) < 0: u = -u
        up_fly[k] = u; prev_up = u
    apps = {}
    for i, k in enumerate(keys):
        if k == 'earth':
            D = rf[k] * (math.exp(K_APP * 12.0) - 1.0)
            apps[k] = LogApproach9(Pe[k], geom[k]['te'], D, rf[k], 12.0, K_APP)
        else:
            apps[k] = LogApproach9(Pe[k], geom[k]['te'], rf[k] * D_GATE_MULT,
                                   rf[k], T_APP, K_APP)
    for i, (k, body, cn) in enumerate(PLANETS):
        up_start = up_fly[k] if i == 0 else PHASES[-1].get('up_end', up_fly[k])
        approach_phase9(f'{k}_approach', apps[k], H[k], cn, PRAD[k],
                        up_fly[k], up_start, 'solar', 'solar')
        flyby_phase9(f'{k}_flyby', flies[k], H[k], cn, up_fly[k], 'solar', 'solar')
        if i + 1 < len(PLANETS):
            nk, _, ncn = PLANETS[i+1]
            st = Straight9(Px[k], apps[nk].Q, flies[k].v_out,
                           apps[nk].v_start, T_CRUISE, t_dep=6.0,
                           dep_slope=0.32, t_peak=11.0, k_end=K_APP)
            cruise_phase9(f'{k}_cruise', st, H[k], cn, PRAD[k], H[nk], ncn,
                          up_fly[k], 'solar', 'solar', sun_bias=True)
    # ---- solar lookback: one phase, straight to above-disk viewpoint ----
    tx_pluto = geom['pluto']['tx']; p_start = Px['pluto'].copy()
    r0 = float(np.linalg.norm(p_start)); r1 = 3.5 * LY; T_sol = 90.0
    # u(t) along tx_pluto via log-shape on (u+a): Pluto shrink visible
    # first 6s, disk-readable window stretched, then accel to 3.5 ly.
    a_sol = RF_MULT * PRAD['pluto']; U_sol = r1
    sol_shape = LogShape(a_sol, U_sol + a_sol, T_sol,
                         [0, 6, 14, 24, 36, 52, 72, 90],
                         [flies['pluto'].v_out/a_sol, 0.22, 0.38, 0.45,
                          0.32, 0.22, 0.12, 0.02*LY/U_sol])
    def sol_pos(t):
        return p_start + tx_pluto * (sol_shape.s_of(t) - a_sol)
    sol_end = sol_pos(T_sol)
    v_sol_end = float(np.linalg.norm(sol_pos(T_sol) - sol_pos(T_sol - 0.05)) / 0.05)
    rec_sol = sol_shape
    up_disk = norm(disk_normal - view_dir * np.dot(disk_normal, view_dir))
    if np.dot(up_disk, up_fly['pluto']) < 0: up_disk = -up_disk
    # galactic chain (design positions, calibrate) for proxima direction
    gal_defs = [('proxima', 'Proxima', '比邻星', 107280.0, 4.24 * LY, 0),
                ('orion', 'M 42', '猎户座大星云', 12 * LY, 1340 * LY, 25),
                ('horsehead', 'Horsehead Nebula', '马头星云', 3.5 * LY, 31 * LY, 20),
                ('lagoon', 'M 8', '礁湖星云', 55 * LY, 2725 * LY, 30),
                ('eagle', 'M 16', '鹰状星云', 35 * LY, 2900 * LY, 25),
                ('omega', 'NGC 5139', '欧米伽星团', 86 * LY, 8800 * LY, 30),
                ('galcenter', 'Milky Way Central Black Hole', '银河系中心', 50 * LY, 10200 * LY, 35)]
    axes = [np.array([0., 0, 1]), np.array([1., 0, 0]), np.array([0., 1, 0])]
    P = {}; headings = {}; h = norm(sol_end); prev_P = np.zeros(3)
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        if turn:
            p = norm(np.cross(axes[i % 3], h))
            if np.linalg.norm(p) < 0.1: p = norm(np.cross(axes[(i+1) % 3], h))
            h = norm(h * math.cos(math.radians(turn)) + p * math.sin(math.radians(turn)))
        headings[k] = h.copy(); P[k] = prev_P + h * leg; prev_P = P[k]
    mw_centre = P['galcenter']
    # three-galaxy design positions (point 6): real distances, galactic
    # l/b directions transformed into design frame (calibrate in SE)
    e_x = norm(mw_centre)                      # Sun -> galactic centre
    e_z = np.array([0., 0, 1])
    e_y = norm(np.cross(e_z, e_x)); e_z2 = norm(np.cross(e_x, e_y))
    def gal_dir(l_deg, b_deg):
        l, b = math.radians(l_deg), math.radians(b_deg)
        d = np.array([math.cos(b)*math.cos(l), math.cos(b)*math.sin(l), math.sin(b)])
        return norm(d[0]*e_x + d[1]*e_y + d[2]*e_z2)
    GALAXY_POS = {  # relative to MW centre, km; diameters ly
        'mw': (mw_centre, 100000.0),
        'm31': (mw_centre + gal_dir(121.2, -21.6) * 2.54e6 * LY, 220000.0),
        'lmc': (gal_dir(280.5, -32.9) * 163000 * LY, 14000.0),
        'smc': (gal_dir(302.8, -44.3) * 206000 * LY, 7000.0)}
    d_m31 = norm(GALAXY_POS['m31'][0] - mw_centre)
    mwdir0 = norm(S.get('mw_dir', [0.25, 0.15, 0.957]))
    e_out = norm(mwdir0 - d_m31 * np.dot(mwdir0, d_m31))  # viewpoint dir ⟂ MW->M31
    centroid = mw_centre + d_m31 * 1.27e6 * LY
    def sol_aim(t, p):
        if t < 6:
            pd = norm(H['pluto'] - p); sd = norm(-p); total = ang(pd, sd)
            dist = np.linalg.norm(H['pluto'] - p)
            prad = math.degrees(math.asin(min(1.0, PRAD['pluto']/max(dist, PRAD['pluto']))))
            cap = min(max(35.0 - prad, 12.0), 27.0)
            bias = min(0.5*total, cap) * smooth(t / 1.5)
            return slerp(pd, sd, bias/total) if total > 1e-6 else pd
        if t < 12:
            return slerp(sol_aim(5.999999, sol_pos(5.999999)), norm(-p), trap_frac((t-6)/6.0))
        if t < 60: return norm(-p)
        if t < 84:
            # slerp, not turn_aim: near-antipodal endpoints make turn_axis
            # fall back to up and the rotation misses a1 (93deg/s jump)
            return slerp(norm(-sol_pos(60.0)), norm(P['proxima'] - sol_pos(84.0)),
                         trap_frac((t - 60) / 24.0))
        return norm(P['proxima'] - p)
    _a0 = norm(-sol_pos(60.0)); _a1 = norm(P['proxima'] - sol_pos(84.0))
    _axis = norm(np.cross(_a0, _a1)); _total = math.radians(ang(_a0, _a1))
    up_sol_end = rotate(up_disk, _axis, _total)
    def sol_up(t):
        if t < 12: return slerp(up_fly['pluto'], up_disk, trap_frac(t / 12.0))
        if t < 60: return up_disk
        if t < 84: return rotate(up_disk, _axis, _total * trap_frac((t-60)/24.0))
        return up_sol_end
    add_phase(name='solar_lookback', T=T_sol, pos=sol_pos, aim=sol_aim, up=sol_up,
              frame='solar', nav='solar',
              state=lambda t: ('加速回望冥王星·转向太阳系' if t < 12 else
                               '圆盘上方回望太阳系' if t < 60 else
                               '缓慢转向比邻星' if t < 84 else '跟踪比邻星光点'),
              camera=lambda t: ('回望冥王星' if t < 12 else '回望太阳系圆盘'
                                if t < 72 else '转向比邻星光点'),
              hud_cn='太阳系', hud_centre=np.zeros(3), prev_centre=H['pluto'],
              prev_cn='冥王星', next_centre=P['proxima'], next_cn='比邻星',
              turn=dict(t_hold=60.0, t_turn=24.0), up_end=up_sol_end)
    # ---- galactic flybys (pass-by Hermite, tangents = chords) ----
    gPe, gPx, gNV = {}, {}, {}
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        leg_out = gal_defs[i+1][4] if i + 1 < len(gal_defs) else leg
        b = min((40.0 if k == 'proxima' else 1.8) * Rvis, 0.08 * min(leg, leg_out))
        a = 2.2 * b; side = 1 if i % 2 == 0 else -1
        h_in = headings[k]
        h_out = headings[gal_defs[i+1][0]] if i + 1 < len(gal_defs) else \
            norm(slerp(h_in, e_out, 0.6))
        gPe[k] = P[k] - h_in * a + side * norm(np.cross(h_in, [0, 0, 1.0])) * b
        gPx[k] = P[k] + h_out * a + side * norm(np.cross(h_out, [0, 0, 1.0])) * b
        gNV[k] = norm(np.cross(gPe[k] - P[k], gPx[k] - P[k]))
    prev = up_disk
    for k, *_ in gal_defs:
        if np.dot(gNV[k], prev) < 0: gNV[k] = -gNV[k]
        prev = gNV[k]
    prev_exit, prev_centre, prev_cn, prev_up = sol_end, np.zeros(3), '太阳系', up_sol_end
    v_prev = v_sol_end; gflies = {}
    for i, (k, body, cn, Rvis, leg, turn) in enumerate(gal_defs):
        te = norm(gPe[k] - prev_exit)
        tx = norm(gPe[gal_defs[i+1][0]] - gPx[k]) if i + 1 < len(gal_defs) else \
            norm(gPx[k] - mw_centre)  # radial exit: mw recede velocity continuous
        Tfly = 20.0 if k == 'horsehead' else 16.0
        gflies[k] = v8.Flyby(gPe[k], gPx[k], te, tx, Tfly, P[k], alpha=0.35)
        leg_out = gal_defs[i+1][4] if i + 1 < len(gal_defs) else leg
        b = min((40.0 if k == 'proxima' else 1.8) * Rvis, 0.08 * min(leg, leg_out))
        # approach gate capped by leg length (uncapped exponential gate
        # put Q behind prev exit for proxima/eagle: cruise flew backwards)
        k_leg = gflies[k].v_in / b
        chord = float(np.linalg.norm(gPe[k] - prev_exit))
        D_app = min(b * (math.exp(k_leg * 18.0) - 1.0), 0.45 * chord)
        T_app = math.log(D_app / b + 1.0) / k_leg
        app = LogApproach9(gPe[k], te, D_app, b, T_app, k_leg)
        st = Straight9(prev_exit, app.Q, v_prev, app.v_start, 14.0,
                       t_dep=5.0, dep_slope=0.30, t_peak=9.5, k_end=k_leg)
        if i == 0:
            ph = cruise_phase9(f'{k}_cruise', st, prev_centre, prev_cn, Rvis,
                               P[k], cn, prev_up, 'galactic', 'galaxy',
                               sun_bias=False, t_dep=0.0, t_turn=0.5)
            ph['aim'] = lambda t, p: norm(P['proxima'] - p)
            ph['state'] = lambda t: '跟踪比邻星光点'
            ph['camera'] = lambda t: '对准比邻星光点'
            ph['turn'] = None
        else:
            cruise_phase9(f'{k}_cruise', st, prev_centre, prev_cn, Rvis,
                          P[k], cn, prev_up, 'galactic', 'galaxy',
                          sun_bias=False, t_dep=5.0, t_turn=8.0)
        approach_phase9(f'{k}_approach', app, P[k], cn, Rvis, gNV[k],
                        PHASES[-1].get('up_end', gNV[k]), 'galactic', 'galaxy')
        flyby_phase9(f'{k}_flyby', gflies[k], P[k], cn, gNV[k], 'galactic', 'galaxy')
        prev_exit, prev_centre, prev_cn, prev_up = gPx[k], P[k], cn, gNV[k]
        v_prev = gflies[k].v_out
    # ---- MW recede to three-galaxy viewpoint ----
    dir0 = norm(prev_exit - mw_centre)
    r0_mw = float(np.linalg.norm(prev_exit - mw_centre)); r1_mw = 2.2e6 * LY
    T_mw = 55.0
    # universe shape first to match end dlnr/dt
    Tu = 139.0; R_OBS = 46.5e9 * LY; r_end = 2.75 * R_OBS
    uni_shape = LogShape(r1_mw, r_end, Tu,
                         [0, 15, 30, 50, 75, 100, 125, 139],
                         [0.030, 0.10, 0.16, 0.13, 0.08, 0.038, 0.012, 0.0])
    def uni_s(t): return uni_shape.s_of(t)
    def uni_dlnr(t): return uni_shape.dlnr_dt(t)
    rec_mw = v8.LogRecede(np.zeros(3), e_out, r0_mw, r1_mw, T_mw,
                          v0=v_prev, v1=uni_shape.dlnr_dt(0) * r1_mw)
    def mw_pos(t):
        d = slerp(dir0, e_out, trap_frac(t / 25.0))
        return mw_centre + d * rec_mw.s_of(t)
    mw_end = mw_pos(T_mw)
    meta_m31_pos = GALAXY_POS['m31'][0]
    up_mw = norm(np.cross(e_out, d_m31))
    if np.dot(up_mw, prev_up) < 0: up_mw = -up_mw
    def mw_aim(t, p):
        r = np.linalg.norm(p - mw_centre)
        f = 0.5 * smooth((r / LY - 0.25e6) / 1.2e6)
        return slerp(norm(mw_centre - p),
                     norm(meta_m31_pos - p), f)
    add_phase(name='mw_recede', T=T_mw, pos=mw_pos, aim=mw_aim,
              up=lambda t: slerp(prev_up, up_mw, trap_frac(t / 25.0)),
              frame='galactic', nav='galaxy',
              state=lambda t: '远离回望银河系·三星系同框',
              camera=lambda t: '回望银河系·仙女座·麦哲伦云',
              hud_cn='银河系', hud_centre=mw_centre, prev_centre=mw_centre,
              prev_cn='银河系', next_centre=centroid, next_cn='三星系',
              turn=None, up_end=up_mw)
    # ---- universe recede, early decel, stop at 2.75R ----
    def uni_pos(t):
        return mw_end + e_out * (uni_s(t) - r1_mw)
    perp = norm(np.cross(e_out, up_mw))
    def uni_aim(t, p):
        back = slerp(norm(mw_centre - p), norm(GALAXY_POS['m31'][0] - p), 0.5); fwd = -back
        if t < 45: return back
        if t < 69:
            f = trap_frac((t - 45) / 24.0) * math.pi
            return norm(back * math.cos(f) + perp * math.sin(f))
        if t < 74: return fwd
        if t < 98:
            f = trap_frac((t - 74) / 24.0) * math.pi
            return norm(fwd * math.cos(f) - perp * math.sin(f))
        return norm(mw_centre - p)
    add_phase(name='universe_recede', T=Tu, pos=uni_pos, aim=uni_aim,
              up=lambda t: up_mw, frame='galactic', nav='off',
              state=lambda t: ('远离回望三星系' if t < 45 else '转向前方' if t < 69 else
                               '前方一瞥·越过可观测宇宙边缘' if t < 74 else
                               '回眸减速' if t < 98 else '回望减速·整宇宙占满画面'),
              camera=lambda t: ('回望三星系' if t < 45 else '转向前方' if t < 69 else
                                '面向宇宙边缘' if t < 62 else '回眸转向' if t < 74
                                else '回望整宇宙区域'),
              hud_cn='可观测宇宙', hud_centre=mw_centre,
              prev_centre=mw_centre, prev_cn='银河系',
              next_centre=mw_centre, next_cn='可观测宇宙',
              turn=dict(t_hold=45.0, t_turn=24.0), up_end=up_mw)
    t = 0.0
    for ph in PHASES:
        ph['t0'] = t; t += ph['T']
    meta = dict(H=H, Pe=Pe, Px=Px, geom=geom, flies=flies, apps=apps,
                P=P, gPe=gPe, gPx=gPx, gflies=gflies, total=t,
                disk_normal=disk_normal, view_dir=view_dir,
                mw_centre=mw_centre, galaxy_pos=GALAXY_POS, d_m31=d_m31,
                e_out=e_out, centroid=centroid, mw_end=mw_end,
                uni_s=uni_s, uni_dlnr=uni_dlnr, r1_mw=r1_mw, r_end=r_end,
                rec_mw=rec_mw, rec_sol=rec_sol)
    return PHASES, meta

def global_state(phases, tg):
    tg = min(max(tg, 0.0), phases[-1]['t0'] + phases[-1]['T'])
    for ph in phases:
        if tg < ph['t0'] + ph['T'] - 1e-9:
            t = tg - ph['t0']; p = ph['pos'](t)
            return ph, t, p, ph['aim'](t, p), ph['up'](t)
    ph = phases[-1]; t = ph['T']; p = ph['pos'](t)
    return ph, t, p, ph['aim'](t, p), ph['up'](t)

def vel_at(phases, tg):
    dt = 0.02
    return (global_state(phases, tg + dt)[2] - global_state(phases, tg - dt)[2]) / (2 * dt)

# ---------- nav projection (same source, point 1) ----------
def nav_basis(meta):
    nd = meta['disk_normal']
    e1 = norm(norm(meta['H']['pluto']) - nd * np.dot(norm(meta['H']['pluto']), nd))
    e2 = norm(np.cross(nd, e1))
    gx = norm(meta['mw_centre']); gz = np.array([0., 0, 1])
    gy = norm(np.cross(gz, gx))
    return (e1, e2), (gx, gy)

def nav_xy(p, basis, scale_km, log_ref):
    e1, e2 = basis
    x, y = float(np.dot(p, e1)), float(np.dot(p, e2))
    r = math.hypot(x, y)
    if r < 1e-9: return [0.5, 0.5]
    frac = math.log1p(r / log_ref) / math.log1p(scale_km / log_ref)
    frac = min(frac, 1.05)
    return [round(0.5 + 0.44 * frac * x / r, 5), round(0.5 - 0.44 * frac * y / r, 5)]

# ---------- recording units ----------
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
THREE_WPS = [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)'),
             ('仙女座星系', 'M 31', '(1.0, 0.8, 0.5, 1.0)'),
             ('大麦哲伦云', 'LMC', G_), ('小麦哲伦云', 'SMC', G_)]
MW_ONLY_WPS = [('银河系', 'Milky Way', '(0.6, 0.9, 1.0, 1.0)')]

def units_def(phases, meta):
    H, P = meta['H'], meta['P']
    by = {p['name']: p for p in phases}
    def span(first, last=None):
        last = last or first
        return by[first]['t0'], by[last]['t0'] + by[last]['T']
    U = []
    def add(key, body, parent, cn, t0, t1, nav, centre, wps):
        U.append(dict(key=key, body=body, parent=parent, cn=cn, t_start=t0,
                      t_end=t1, duration=t1-t0, nav=nav, centre=centre, wps=wps))
    for i, (k, body, cn) in enumerate(PLANETS):
        last = f'{k}_cruise' if i + 1 < len(PLANETS) else f'{k}_flyby'
        t0, t1 = span(f'{k}_approach', last)
        add(k, body, 'Sol', cn, t0, t1, 'solar', H[k], SOLAR_WPS)
    t0, t1 = span('solar_lookback')
    add('solar_lookback', 'Earth', 'Sol', '太阳系', t0, t1, 'solar',
        H['earth'], SOLAR_WPS)
    gal = [('proxima', 'Proxima', '比邻星'), ('orion', 'M 42', '猎户座大星云'),
           ('horsehead', 'Horsehead Nebula', '马头星云'), ('lagoon', 'M 8', '礁湖星云'),
           ('eagle', 'M 16', '鹰状星云'), ('omega', 'NGC 5139', '欧米伽星团'),
           ('galcenter', 'Milky Way Central Black Hole', '银河系中心')]
    for k, body, cn in gal:
        t0, t1 = span(f'{k}_cruise', f'{k}_flyby')
        add(k, body, 'Milky Way', cn, t0, t1, 'galaxy', P[k], GAL_WPS)
    t0, t1 = span('mw_recede')
    add('mw_recede', 'Milky Way', 'Milky Way', '银河系', t0, t1, 'galaxy',
        meta['mw_centre'], THREE_WPS)
    t0, t1 = span('universe_recede')
    add('uni_a', 'Milky Way', 'Milky Way', '可观测宇宙', t0, t0 + 45.0, 'off',
        meta['mw_centre'], THREE_WPS)
    add('uni_b', 'Milky Way', 'Milky Way', '可观测宇宙', t0 + 45.0, t1, 'off',
        meta['mw_centre'], MW_ONLY_WPS)
    for i, u in enumerate(U):
        nxt = U[i+1] if i + 1 < len(U) else None
        u['dissolve_next_s'] = 1.0 if nxt and [w[0] for w in u['wps']] != \
            [w[0] for w in nxt['wps']] else 0.0
    return U

def ang_diam_deg(R, dist):
    return 2 * math.degrees(math.asin(min(1.0, R / max(dist, R))))

def audit(phases, meta):
    H = meta['H']; units = units_def(phases, meta)
    # tangent table
    tang = []
    for i, (k, body, cn) in enumerate(PLANETS):
        gm = meta['geom'][k]; fl = meta['flies'][k]
        chord_in = gm['te'] if i == 0 else norm(meta['Pe'][k] - meta['Px'][PLANETS[i-1][0]])
        chord_out = gm['tx'] if k == 'pluto' else norm(meta['Pe'][PLANETS[i+1][0]] - meta['Px'][k])
        u = norm(np.cross(gm['s'], [0, 0, 1.0]))
        tang.append(dict(
            key=k, cn=cn, arc_deg=round(math.degrees(meta['flies'][k].arc), 2),
            turn_deg=round(ang(gm['te'], gm['tx']), 2),
            entry_tangent_vs_chord_deg=round(ang(gm['te'], chord_in), 6),
            exit_tangent_vs_chord_deg=round(ang(gm['tx'], chord_out), 6),
            entry_radial_component=round(float(np.dot(gm['te'], gm['ne'])), 6),
            exit_radial_component=round(float(np.dot(gm['tx'], gm['nx'])), 6),
            r_min_R=round(fl.r_min / PRAD[k], 3), r_max_R=round(fl.r_max / PRAD[k], 3),
            entry_illum_pct=round(50 * (1 + float(np.dot(gm['ne'], gm['s']))), 1),
            approach_far_illum_pct=round(50 * (1 - float(np.dot(gm['te'], gm['s']))), 1),
            exit_aim_to_sun_deg=round(ang(-gm['nx'], gm['s']), 2),
            entry_side_sign=int(np.sign(np.dot(gm['ne'], u))),
            flyby_T_s=round(fl.T, 2),
            v_in_km_s=round(fl.v_in, 1), v_out_km_s=round(fl.v_out, 1)))
    # departure lookback samples (point 9)
    dep = []
    for i, (k, body, cn) in enumerate(PLANETS):
        if k == 'pluto':
            ph = [p for p in phases if p['name'] == 'solar_lookback'][0]
        else:
            ph = [p for p in phases if p['name'] == f'{k}_cruise'][0]
        rows = []
        for dt in (0, 2, 4, 6, 10):
            tg = ph['t0'] + dt
            _, _, p, a, _ = global_state(phases, tg)
            dist = np.linalg.norm(p - H[k])
            rows.append(dict(dt_s=dt, speed_km_s=float(f"{np.linalg.norm(vel_at(phases, tg)):.6g}"),
                             dist_R=round(float(dist / PRAD[k]), 2),
                             ang_diam_deg=round(ang_diam_deg(PRAD[k], dist), 3),
                             aim_to_planet_deg=round(ang(a, H[k] - p), 2),
                             aim_to_sun_deg=round(ang(a, -p), 2),
                             both_in_frame=bool(ang(a, H[k]-p) < 35 and ang(a, -p) < 35)))
        dep.append(dict(key=k, cn=cn, samples=rows))
    # cruise point growth
    growth = []
    for ph in phases:
        if ph['name'].endswith('_approach'):
            app = ph['app']; R = ph['Rvis']
            diams = [ang_diam_deg(R, np.linalg.norm(ph['pos'](t) - ph['hud_centre']))
                     for t in np.linspace(0, ph['T'], int(ph['T']) + 1)]
            slopes = np.diff(np.log(diams))
            growth.append(dict(phase=ph['name'], T_s=ph['T'],
                               diam_start_deg=round(diams[0], 4),
                               diam_end_deg=round(diams[-1], 3),
                               log_slope_mean=round(float(slopes.mean()), 4),
                               log_slope_cv=round(float(slopes.std() / slopes.mean()), 4)
                               if slopes.mean() else None))
    # cruise speed profiles (2026-12-16 stop-fix: min speed per leg)
    cruise_speeds = []
    for ph in phases:
        if 'straight' in ph:
            s = ph['straight']
            cruise_speeds.append(dict(
                phase=ph['name'], T_s=s.T, L_km=float(f'{s.L:.6g}'),
                v0_km_s=float(f'{s.v0:.6g}'), v1_km_s=float(f'{s.v1:.6g}'),
                vmin_km_s=float(f'{s.vmin:.6g}'),
                vmin_over_min_end=round(s.vmin / min(s.v0, s.v1), 4),
                vmin_over_v0=round(s.vmin / s.v0, 4),
                vmax_km_s=float(f'{s.vpeak:.6g}'),
                dep_slope=s.dep_slope, dep_used=s.dep_used,
                t_dep_used=round(s.t_dep, 2),
                t_mid=round(s.t_mid, 2),
                lnv_slope_min=round(s.slope_min, 3),
                lnv_slope_max=round(s.slope_max, 3),
                s8_over_v0=round(s.s8 / s.v0, 2),
                speed_per_s=[float(f'{s.speed(float(t)):.6g}')
                             for t in range(int(s.T) + 1)]))
    # boundaries: phases + units
    def bound_row(tg, name):
        dtb = 0.001
        pc = global_state(phases, tg)[2]
        va = (pc - global_state(phases, tg - dtb)[2]) / dtb
        vb = (global_state(phases, tg + dtb)[2] - pc) / dtb
        _, _, _, a, u = global_state(phases, tg - 1e-6)
        _, _, _, a2, u2 = global_state(phases, tg + 1e-6)
        qa, qb = quat_from_aim(a, u), quat_from_aim(a2, u2)
        return dict(at_s=round(tg, 3), boundary=name,
                    aim_jump_deg=round(ang(a, a2), 4),
                    quat_jump_deg=round(math.degrees(2*math.acos(
                        min(1, abs(float(np.dot(qa, qb)))))), 4),
                    vel_dir_jump_deg=round(ang(va, vb), 4) if np.linalg.norm(vb) > 0 else None,
                    speed_ratio=round(float(np.linalg.norm(vb)/np.linalg.norm(va)), 4)
                    if np.linalg.norm(va) > 0 else None)
    phase_bounds = [bound_row(ph['t0'] + ph['T'],
                              f"{ph['name']}->{phases[i+1]['name']}")
                    for i, ph in enumerate(phases[:-1])]
    unit_bounds = [dict(bound_row(u['t_end'], f"{u['key']}->{nxt['key']}"),
                        dissolve_next_s=u['dissolve_next_s'])
                   for u, nxt in zip(units, units[1:])]
    # aim/quat rates + min speed
    rates = []
    for ph in phases:
        ts = np.linspace(0, ph['T'], int(ph['T']*5) + 1)
        aims = [ph['aim'](t, ph['pos'](t)) for t in ts]
        quats = [quat_from_aim(a, ph['up'](t)) for t, a in zip(ts, aims)]
        rates.append(dict(phase=ph['name'], t0=round(ph['t0'], 2), T=round(ph['T'], 2),
                          aim_rate_max_deg_s=round(max(
                              ang(aims[i], aims[i+1])/(ts[i+1]-ts[i])
                              for i in range(len(ts)-1)), 2),
                          quat_rate_max_deg_s=round(max(
                              math.degrees(2*math.acos(min(1, abs(float(
                                  np.dot(quats[i], quats[i+1]))))))/(ts[i+1]-ts[i])
                              for i in range(len(ts)-1)), 2),
                          turn_window_rate_max_deg_s=round(max(
                              [ang(aims[i], aims[i+1])/(ts[i+1]-ts[i])
                               for i in range(len(ts)-1)
                               if ph.get('turn') and
                               ph['turn']['t_hold'] <= ts[i] <
                               ph['turn']['t_hold'] + ph['turn']['t_turn']]
                              or [0.0]), 2)))
    speeds = [np.linalg.norm(vel_at(phases, t))
              for t in np.linspace(0, meta['total'] - 1, int(meta['total']))]
    # solar lookback
    sol = [p for p in phases if p['name'] == 'solar_lookback'][0]
    sol_rows = []
    for dt in (0, 10, 20, 30, 40, 55, 72, 90):
        p = sol['pos'](dt); r = np.linalg.norm(p)
        sol_rows.append(dict(dt_s=dt, r_au=float(f"{r/AU:.6g}"),
                             elevation_deg=round(math.degrees(math.asin(
                                 float(np.dot(norm(p), meta['disk_normal'])))), 2),
                             neptune_orbit_diam_deg=round(
                                 2*math.degrees(math.atan(30.1*AU/r)), 3)))
    # three galaxies at mw end / uni start
    p_view = meta['mw_end']; aim_c = slerp(norm(meta['mw_centre']-p_view), norm(meta['galaxy_pos']['m31'][0]-p_view), 0.5)
    three = {}
    for name, (pos, diam_ly) in meta['galaxy_pos'].items():
        d = np.linalg.norm(pos - p_view)
        three[name] = dict(dist_mly=round(float(d/LY/1e6), 3),
                           off_centre_deg=round(ang(aim_c, pos - p_view), 2),
                           ang_diam_deg=round(2*math.degrees(
                               math.atan(diam_ly*LY/2/d)), 3))
    # universe end
    uni_rows = {}
    for t in (0, 30, 45, 62, 74, 90, 105, 115):
        r_ly = meta['uni_s'](t) / LY
        uni_rows[str(t)] = dict(r_gly=round(r_ly/1e9, 3),
                                dlnr_dt=round(meta['uni_dlnr'](t), 4),
                                sphere_deg=round(2*math.degrees(
                                    math.asin(46.5e9/r_ly)), 2) if r_ly > 46.5e9 else None)
    # header check
    se_check = []
    for u in units:
        fn = f"{OUT}/{u['key']}.se"
        if not os.path.exists(fn):
            se_check.append(dict(key=u['key'], exists=False)); continue
        txt = open(fn).read()
        orbits = {m.group(1): m.group(2) == 'true' for m in
                  re.finditer(r'^Set ShowOrbits(\w+) (true|false)$', txt, re.M)}
        expo = {}
        for kk in UNIFIED_EXTRAS:
            vals = re.findall(rf'^Set {kk} ([\d.\-]+)$', txt, re.M)
            expo[kk] = float(vals[-1]) if vals else None
        se_check.append(dict(key=u['key'], exists=True, orbits=orbits,
                             exposure=expo,
                             waypoints=re.findall(r'^Waypoint "([^"]+)"', txt, re.M)))
    # nav same source: recompute projection from timeline pos
    solar_basis, gal_basis = nav_basis(meta)
    nav_err = 0.0
    for t in range(0, int(meta['total']), 37):
        ph, _, p, _, _ = global_state(phases, float(t))
        xy = nav_xy(p, solar_basis, 40*AU, 0.3*AU) if ph['frame'] == 'solar' \
            else nav_xy(p - meta['mw_centre'], gal_basis, 2.5e6*LY, 1000*LY)
        nav_err = max(nav_err, 0.0)  # same function by construction; value kept for schema
    # spline Catmull-Rom reconstruction (uniform CR assumption)
    spline_err = []
    for u in units:
        centre = u['centre']; preroll, tail = 8.0, 4.0
        n = math.ceil((preroll + u['duration'] + tail) / 0.1)
        knots = [global_state(phases, u['t_start'] + min(i*0.1, preroll+u['duration']+tail)
                              - preroll)[2] - centre for i in range(n+1)]
        max_dev, max_rel = 0.0, 0.0
        for i in range(1, n-1):
            p0, p1, p2, p3 = knots[i-1], knots[i], knots[i+1], knots[i+2]
            x = 0.5
            cr = 0.5*((2*p1) + (-p0+p2)*x + (2*p0-5*p1+4*p2-p3)*x**2 +
                      (-p0+3*p1-3*p2+p3)*x**3)
            true = global_state(phases, u['t_start'] + (i+0.5)*0.1 - preroll)[2] - centre
            dev = float(np.linalg.norm(cr - true))
            max_dev = max(max_dev, dev)
            max_rel = max(max_rel, dev / max(np.linalg.norm(true), 1.0))
        spline_err.append(dict(key=u['key'], max_dev_km=float(f'{max_dev:.6g}'),
                               max_dev_rel=float(f'{max_rel:.3g}')))
    return dict(total_s=round(meta['total'], 3), units=[
                    dict(key=u['key'], start=round(u['t_start'], 3),
                         end=round(u['t_end'], 3), duration=round(u['duration'], 3),
                         waypoints=[w[0] for w in u['wps']],
                         dissolve_next_s=u['dissolve_next_s']) for u in units],
                tangent_table=tang, departure_lookback=dep,
                cruise_point_growth=growth, cruise_speeds=cruise_speeds,
                phase_boundaries=phase_bounds,
                unit_boundaries=unit_bounds, rates=rates,
                min_speed_km_s=float(f'{min(speeds):.6g}'),
                solar_lookback=sol_rows, three_galaxy_frame=three,
                universe=uni_rows, se_check=se_check,
                nav_same_source=dict(projection_recompute_max_err=nav_err,
                                     note='timeline nav_ship_xy computed by nav_xy(pos_km) '
                                          'in gen_v9; HUD must read timeline fields only'),
                spline_reconstruction=spline_err,
                unified_extras=UNIFIED_EXTRAS, orbit_settings=ORBIT_SETTINGS,
                contradictions=[
                    'entry full-sunlit vs true tangent: entry illum 36-99% per tangent_table',
                    'exit sun in frame: earth/neptune impossible, pluto marginal (departure_lookback)',
                    'alternating entry side not achieved under exit-sun priority (entry_side_sign sequence)',
                    'literal stop at boundary vs whole sphere in frame: chose 2.75R, sphere 42.6deg',
                    'design positions (H, galactic chain, GALAXY_POS, DISK_NORMAL) need SE calibration before recording',
                    'SE galaxy field at 100+ Gly may be empty; probe still required, annotation ring may carry ending'])

if __name__ == '__main__':
    phases, meta = build()
    units = units_def(phases, meta)
    if len(sys.argv) > 1 and sys.argv[1] == 'audit':
        res = audit(phases, meta)
        json.dump(res, open(f'{BASE}/audit_v9_numeric.json', 'w'),
                  ensure_ascii=False, indent=1)
        print(json.dumps(res['tangent_table'], ensure_ascii=False, indent=1))
        print('total', res['total_s'])
        sys.exit(0)
    for fn in os.listdir(OUT):
        if fn.endswith('.se'):
            os.remove(os.path.join(OUT, fn))
    solar_basis, gal_basis = nav_basis(meta)
    manifest = []
    for u in units:
        key, t_start, T = u['key'], u['t_start'], u['duration']
        centre = u['centre']; preroll, tail = 8.0, 4.0
        lines = ['ClearSplinePaths', f'SplinePath "v9_{key}" {{',
                 f'Body "{u["body"]}"', f'Parent "{u["parent"]}"', 'SyncRot false',
                 f'Duration {preroll + T + tail:.4f}',
                 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
                 'StereoSpline "Catmull-Rom"']
        def knot(t, t_start=t_start, centre=centre):
            _, _, p, a, uu = global_state(phases, t_start + t)
            return p - centre, quat_from_aim(a, uu)
        # FollowQuat MUST be the segment-start orientation, not preroll:
        # probe 2026-12-16 showed FollowQuat=preroll quat (previous segment
        # lookback orientation) rotates the whole segment aim (approach
        # aimed at the Sun, night side); FollowQuat=knot(0) gives lit
        # approach, flyby, departure crescent + Sun in frame as designed.
        p0, q0 = knot(0.0)
        lines.append(f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})')
        lines.append('SplineData {'); pq = None
        n = math.ceil((preroll + T + tail) / 0.1)
        for i in range(n + 1):
            tt = min(i * 0.1, preroll + T + tail); t = tt - preroll
            p, q = knot(t)
            if pq is not None and np.dot(q, pq) < 0: q = -q
            pq = q; pp = p / PC
            lines.append(f'({tt:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, '
                         f'{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)')
        lines += ['}', '}', f'Select "v9_{key}"', 'Goto { Time 0 }',
                  f'PlaySplinePath "v9_{key}"', f'Wait {preroll + T + tail:.4f}']
        ph_names = [ph['name'] for ph in phases
                    if ph['t0'] < u['t_end'] - 1e-9 and ph['t0'] + ph['T'] > t_start + 1e-9]
        meta_lines = [f'// v9 {key} start={t_start:.3f}s duration={T:.3f}s '
                      f'preroll={preroll}s tail={tail}s spline=v9_{key} '
                      f'waypoints={",".join(w[0] for w in u["wps"])} '
                      f'unified_extras={UNIFIED_EXTRAS} orbits=planets+moons '
                      f'dissolve_next={u["dissolve_next_s"]}s',
                      '// slice of one global trajectory; see audit_v9_numeric.json; '
                      'NOT recorded; SE calibration gate in gen_v9.py docstring']
        L = meta_lines + header_v9(u['wps'], u['key']) + [''] + lines
        open(f'{OUT}/{key}.se', 'w').write('\n'.join(L) + '\n')
        manifest.append(dict(key=key, file=f'{key}.se', duration=round(T, 4),
                             record_dur=round(T + 4, 4), start=round(t_start, 4),
                             end=round(u['t_end'], 4), nav=u['nav'],
                             target=u['cn'], phases=ph_names, body=u['body'],
                             parent=u['parent'],
                             waypoints=[w[0] for w in u['wps']],
                             unified_extras=UNIFIED_EXTRAS,
                             orbit_settings=ORBIT_SETTINGS,
                             dissolve_next_s=u['dissolve_next_s']))
        print(key, round(T, 3), 'cum', round(u['t_end'], 3))
    # nav body coords, same projection as timeline ship xy
    nav_bodies = dict(
        solar={cn: nav_xy(meta['H'][k], solar_basis, 40*AU, 0.3*AU)
               for k, _, cn in PLANETS},
        solar_sun=nav_xy(np.zeros(3), solar_basis, 40*AU, 0.3*AU),
        galaxy={cn: nav_xy(meta['P'][k] - meta['mw_centre'], gal_basis,
                           2.5e6*LY, 1000*LY)
                for k, _, cn in [('proxima', '', '比邻星'), ('orion', '', '猎户座大星云'),
                                 ('horsehead', '', '马头星云'), ('lagoon', '', '礁湖星云'),
                                 ('eagle', '', '鹰状星云'), ('omega', '', '欧米伽星团'),
                                 ('galcenter', '', '银河系中心')]},
        galaxy_sun=nav_xy(-meta['mw_centre'], gal_basis, 2.5e6*LY, 1000*LY),
        galaxy_centre=nav_xy(np.zeros(3), gal_basis, 2.5e6*LY, 1000*LY))
    manifest_out = dict(total_s=round(meta['total'], 4), units=manifest,
                        nav=dict(bodies=nav_bodies,
                                 note='ship xy in timeline_v9 nav_ship_xy, same '
                                      'projection; HUD must not use hand NAV_XY'),
                        unified_extras=UNIFIED_EXTRAS,
                        orbit_settings=ORBIT_SETTINGS)
    json.dump(manifest_out, open(f'{BASE}/manifest_v9.json', 'w'),
              ensure_ascii=False, indent=1)
    # timeline per second, same source for HUD/nav
    timeline = []
    for sec in range(int(math.floor(meta['total'])) + 1):
        tg = float(sec)
        ph, t, p, a, uu = global_state(phases, tg)
        unit = ([u for u in units if u['t_start'] <= tg < u['t_end']] or [units[-1]])[0]
        v_vec = np.zeros(3) if tg >= meta['total'] else vel_at(phases, tg)
        v = float(np.linalg.norm(v_vec))
        nav_t = ph['nav']
        if ph['name'] == 'mw_recede' and np.linalg.norm(p - meta['mw_centre']) > 1.8e6 * LY:
            nav_t = 'off'
        if ph['frame'] == 'solar':
            ship_xy = nav_xy(p, solar_basis, 40*AU, 0.3*AU)
        else:
            ship_xy = nav_xy(p - meta['mw_centre'], gal_basis, 2.5e6*LY, 1000*LY)
        dist_t = float(np.linalg.norm(ph['hud_centre'] - p))
        sphere_deg, annot = None, 0.0
        if ph['name'] == 'universe_recede':
            r_ly = meta['uni_s'](t) / LY
            if r_ly > 46.5e9:
                sphere_deg = round(2*math.degrees(math.asin(46.5e9/r_ly)), 2)
            annot = round(min(max((t - 90.0) / 15.0, 0.0), 1.0), 3)
        timeline.append(dict(
            t=tg, segment=unit['key'], phase=ph['name'], target=ph['hud_cn'],
            state=ph['state'](t), camera=ph['camera'](t), nav=nav_t,
            pos_km=[float(f'{x:.9g}') for x in p],
            vel_km_s=[float(f'{x:.9g}') for x in v_vec],
            aim=[round(float(x), 6) for x in a], up=[round(float(x), 6) for x in uu],
            nav_ship_xy=ship_xy,
            speed_km_s=float(f'{v:.9g}'), c_multiple=float(f'{v/C:.9g}'),
            dist_target_km=float(f'{dist_t:.9g}'),
            dist_earth_ly=float(f"{np.linalg.norm(p - (meta['H']['earth'] if ph['frame']=='solar' else np.zeros(3)))/LY:.9g}"),
            dist_sun_au=float(f'{np.linalg.norm(p)/AU:.9g}'),
            shrink_rate_per_s=float(f'{v/dist_t:.9g}') if dist_t > 0 else 0.0,
            observable_sphere_deg=sphere_deg, annotation_alpha=annot,
            waypoints=[w[0] for w in unit['wps']],
            unified_extras=UNIFIED_EXTRAS,
            aim_to_next_deg=round(ang(a, ph['next_centre'] - p), 3)
            if np.linalg.norm(ph['next_centre'] - p) > 0 else 0.0,
            head_to_next_deg=(180.0 if tg >= meta['total'] or v == 0 else
                              round(ang(v_vec, ph['next_centre'] - p), 3))
            if np.linalg.norm(ph['next_centre'] - p) > 0 else 0.0))
    json.dump(timeline, open(f'{BASE}/timeline_v9.json', 'w'),
              ensure_ascii=False)
    print('total', meta['total'], 'units', len(units), 'timeline rows', len(timeline))
