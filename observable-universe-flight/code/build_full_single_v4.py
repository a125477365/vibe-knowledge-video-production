#!/usr/bin/env python3
"""Full-film ONE SplinePath, Body Sol, FollowQuat identity, pos pc rel Sol
centre in location-export frame, measured centres for every target.
Solar: tangent entry/exit arcs (arc from prev/next positions, four
constraints scored), straight cruises, log approaches.
Solar lookback: Pluto exit tangent straight toward Proxima, aim Pluto ->
Sol centre (disk) -> Proxima. Galactic: straight cruises, Hermite flybys
tangents = chords, turns inside flyby. MW recede + universe: one straight
ray e_out (optimised three-galaxy viewpoint), log recede, forward glance,
early decel, stop at 1.1 R_obs looking back.
Camera: one global timeline, cruise turn rate-limited 6 deg/s toward live
next-target bearing after 4 s lookback; approach/flyby centre tracking
(peak audited); parallel-transport up; adjacent quat dot >= 0 forced.
Labels/orbits/HUD: post overlays from timeline_full_single4.json."""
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
          milkyway='银河系', sol='太阳')
GAL = [('proxima', 107280.0, 16.0), ('orion', 12 * LY, 16.0),
       ('horsehead', 3.5 * LY, 20.0), ('lagoon', 55 * LY, 16.0),
       ('eagle', 35 * LY, 16.0), ('omega', 86 * LY, 16.0),
       ('galcenter', 50 * LY, 16.0)]
H = {k: C(k) for k in PLANETS}
P = {k: C(k) for k, _, _ in GAL}
MW = C('milkyway')
E_OUT = norm(np.array([-0.0989, -0.7583, -0.6444]))
RF = {k: gen_v9.RF_MULT * gen_v9.PRAD[k] for k in PLANETS}
K_APP, T_APP, T_CRUISE = 0.24, 24.0, 34.0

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
        tx = norm(gPe['proxima'] - Px[k]) if k == 'pluto' else \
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
    prev_exit = Px['pluto']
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
flies = {k: ArcFlyby(H[k], geom[k]['ne'], geom[k]['te'], geom[k]['m'],
                     RF[k], signed_arc(geom[k])) for k in PLANETS}
apps = {}
for k in PLANETS:
    if k == 'earth':
        D = RF[k] * (math.exp(K_APP * 12.0) - 1.0)
        apps[k] = LogApproach9(Pe[k], geom[k]['te'], D, RF[k], 12.0, K_APP)
    else:
        D = RF[k] * (math.exp(K_APP * T_APP) - 1.0)
        apps[k] = LogApproach9(Pe[k], geom[k]['te'], D, RF[k], T_APP, K_APP)
# galactic flybys / approaches
gflies, gapps, gte, gtx = {}, {}, {}, {}
prev_exit = Px['pluto']
for i, (k, Rvis, Tfly) in enumerate(GAL):
    te = norm(gPe[k] - prev_exit)
    tx = norm(gPe[GAL[i + 1][0]] - gPx[k]) if i + 1 < len(GAL) else E_OUT
    gte[k], gtx[k] = te, tx
    gflies[k] = v8.Flyby(gPe[k], gPx[k], te, tx, Tfly, P[k], alpha=0.35)
    k_leg = gflies[k].v_in / g_b[k]
    chord = float(np.linalg.norm(gPe[k] - prev_exit))
    D_app = min(g_b[k] * (math.exp(k_leg * 18.0) - 1.0), 0.45 * chord)
    T_app = math.log(D_app / g_b[k] + 1.0) / k_leg
    gapps[k] = LogApproach9(gPe[k], te, D_app, g_b[k], T_app, k_leg)
    prev_exit = gPx[k]

# ---- phase list: (name, T, pos_fn, desired) desired=(kind, centre_or_vec, switch_offsets)
# desired schedule entries: (t_offset_in_phase, centre_key_or_None, vec_or_None, rate_limited)
PH = []
def add(name, T, pos, sched):
    PH.append(dict(name=name, T=T, pos=pos, sched=sched))
CENTRE = dict(H); CENTRE.update(P); CENTRE['sol'] = np.zeros(3)
CENTRE['milkyway'] = MW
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
        st = Straight9(Px[k], apps[nk].Q, fly.v_out, apps[nk].v_start,
                       T_CRUISE, t_dep=6.0, dep_slope=0.32, t_peak=11.0,
                       k_end=K_APP)
        add(f'{k}_cruise', T_CRUISE, st.pos,
            [(0, k, None, False), (4.0, nk, None, True)])
# solar lookback + proxima cruise: straight Pluto exit -> proxima approach Q
T_SOL = 90.0
p_pluto_exit, q_prox = Px['pluto'], gapps['proxima'].Q
dir_sol = norm(q_prox - p_pluto_exit)
U_sol = float(np.linalg.norm(q_prox - p_pluto_exit))
a_sol = RF['pluto']
sol_shape = LogShape(a_sol, U_sol + a_sol, T_SOL,
                     [0, 6, 14, 24, 36, 52, 72, 90],
                     [flies['pluto'].v_out / a_sol, 0.22, 0.38, 0.45,
                      0.32, 0.22, 0.12, gapps['proxima'].v_start / (U_sol + a_sol)])
add('solar_lookback', T_SOL,
    lambda t: p_pluto_exit + dir_sol * (sol_shape.s_of(t) - a_sol),
    [(0, 'pluto', None, False), (1.0, 'sol', None, True),
     (52.0, 'proxima', None, True)])
prev_exit, v_prev = gPx['proxima'], None
for i, (k, Rvis, Tfly) in enumerate(GAL):
    if i > 0:
        pk = GAL[i - 1][0]
        turn = ang(gtx[pk], gte[k])
        T_cr = 36.0  # camera turn prev->next ~160-179deg at 6deg/s + 4s lookback
        st = Straight9(gPx[pk], gapps[k].Q, gflies[pk].v_out,
                       gapps[k].v_start, T_cr, t_dep=5.0, dep_slope=0.30,
                       t_peak=9.5, k_end=gapps[k].k)
        add(f'{k}_cruise', T_cr, st.pos,
            [(0, pk, None, False), (4.0, k, None, True)])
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
uni_shape = LogShape(3.0e6 * LY, 1.1 * 46.5e9 * LY, T_UNI,
                     [0, 20, 50, 90, 120, 150],
                     [mw_shape.dlnr_dt(T_MW), 0.14, 0.16, 0.10, 0.04, 0.0])
p_uni_start = p_gal_exit + E_OUT * u_mw_end
add('universe_recede', T_UNI,
    lambda t: p_uni_start + E_OUT * (uni_shape.s_of(t) - 3.0e6 * LY),
    [(0, 'milkyway', None, False), (40.0, None, E_OUT, True),
     (75.0, 'milkyway', None, True)])
p_end = p_uni_start + E_OUT * (uni_shape.s_of(T_UNI) - 3.0e6 * LY)
add('universe_hold', 6.0, lambda t: p_end, [(0, 'milkyway', None, False)])
# ---分尺度时长表 time-warp---
WARP={'earth_approach':10,'earth_flyby':12,'solar_lookback':84,'mw_recede':75,'universe_recede':110,'universe_hold':30}
for ph in PH:
    n=ph['name']
    if n.endswith('_approach') and n not in WARP: WARP[n]=14 if n.split('_')[0] in PLANETS else 12
    if n.endswith('_flyby') and n not in WARP: WARP[n]=12 if n.split('_')[0] in PLANETS else 19
    if n.endswith('_cruise'): WARP[n]=48 if n.split('_')[0] in ('orion','horsehead','lagoon','eagle','omega','galcenter') else 36
for ph in PH:
    if ph['name'] in WARP:
        T0,T1=ph['T'],WARP[ph['name']]; f=ph['pos']
        ph['pos']=(lambda f,T0,T1: (lambda t: f(t*T0/T1)))(f,T0,T1)
        ph['sched']=[(off*T1/T0,k,v,rl) for off,k,v,rl in ph['sched']]
        # lookback durations: planet cruise switch at10, galactic18
        if ph['name'].endswith('_cruise'):
            lb=12 if ph['name'].split('_')[0] in ('orion','horsehead','lagoon','eagle','omega','galcenter') else 10
            ph['sched']=[(0,ph['sched'][0][1],None,False),(lb,ph['sched'][1][1],None,True)]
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
    return des, key, rl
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
    des, key, rl = desired_at(tg, p)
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
                     offset_deg=off, rate_limited=rl))

# --- opening Earth-Moon prepend 16s (probe v4 geometry) ---
moon=np.array([-23959468.48693307,-10403829.868924007,-147038456.08585173])  # already rel Sol centre (v4 probe); do NOT subtract sol again
earth_c=H['earth']; sun_dir=norm(-earth_c); md=norm(moon-earth_c)
perp_sun=norm(sun_dir-md*float(np.dot(sun_dir,md)))
p_start=earth_c+md*450000+perp_sun*45000; p0=rows[0]['pos_km'].copy()
side=norm(np.cross(sun_dir,norm(H['mars']-earth_c)))
open_rows=[]; up_o=rows[0]['up'].copy(); full_up=rows[0]['up'].copy(); prev_qo=None
aim_prev=None; up_prev=None
for i in range(160):
    t=i*0.1; u=t/16
    # cubic Hermite w: w(0)=0,w(1)=1,w'(0)=0.25,w'(1)=0.18 (end speed matches approach)
    w=(3*u*u-2*u*u*u)+0.25*(u-2*u*u+u*u*u)+0.18*(u*u*u-u*u)
    ctrl=(p_start+p0)/2+perp_sun*30000+side*15000
    p=(1-w)**2*p_start+2*(1-w)*w*ctrl+w**2*p0
    uu=min(1,max(0,(t-9)/5)); uu=uu*uu*(3-2*uu)
    bis=norm(norm(earth_c-p)+norm(moon-p)); des_o=norm(bis*(1-uu)+norm(earth_c-p)*uu)
    aim_o=des_o if aim_prev is None else rotate_toward(aim_prev,des_o,math.radians(12)*0.1)
    aim_prev=aim_o.copy()
    if up_prev is None:
        up_o=norm(ECL_N-aim_o*float(np.dot(ECL_N,aim_o)))
    else:
        ax=np.cross(aim_prev_before,aim_o); an=np.linalg.norm(ax)
        up_o=rotate(up_prev,ax/an,math.acos(max(-1,min(1,float(np.dot(aim_prev_before,aim_o)))))) if an>1e-9 else up_prev
        up_o=norm(up_o-aim_o*float(np.dot(up_o,aim_o)))
    # blend up to main-timeline up over last 6 s to avoid roll jump at join
    bu=min(1,max(0,(t-10)/6)); bu=bu*bu*(3-2*bu)
    up_t=norm(full_up-aim_o*float(np.dot(full_up,aim_o)))
    if np.linalg.norm(up_t)>0.5:
        up_o=norm(up_o*(1-bu)+up_t*bu); up_o=norm(up_o-aim_o*float(np.dot(up_o,aim_o)))
    aim_prev_before=aim_o.copy(); up_prev=up_o.copy(); q=quat_from_aim(aim_o,up_o)
    if prev_qo is not None and float(np.dot(prev_qo,q))<0:q=-q
    prev_qo=q.copy()
    open_rows.append(dict(t=t,phase='opening_earthmoon',target='earth',pos_km=p,pos_pc=(p/PC).tolist(),quat=[float(x) for x in q],aim=aim_o,up=up_o,offset_deg=0,rate_limited=False))
for r in rows: r['t']=round(r['t']+16,3)
rows=open_rows+rows; TOTAL+=16
for a,b in zip(rows,rows[1:]):
    if float(np.dot(a['quat'],b['quat']))<0: b['quat']=[-x for x in b['quat']]
CENTRE['moon']=moon
# --- global camera recompute across opening+main (continuous aim/up) ---
aim=None; up=ECL_N.copy(); prev_aim=None; prev_q=None; turning=False; prev_tgt=None
for r in rows:
    p=r['pos_km']; t=r['t']
    if t<16:
        uu=min(1,max(0,(t-9)/5)); uu=uu*uu*(3-2*uu)
        bis=norm(norm(earth_c-p)+norm(moon-p))
        des=norm(bis*(1-uu)+norm(earth_c-p)*uu); rl=False
    elif r['target'] is None:
        des=E_OUT.copy(); rl=True
    else:
        des=norm(CENTRE[r['target']]-p); rl=r['rate_limited']
    if r['target']!=prev_tgt and rl: turning=True
    prev_tgt=r['target']
    if aim is None: aim=des.copy()
    else:
        lim=math.radians(12 if turning else 40)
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
# speeds / rates audit
for a, b in zip(rows, rows[1:]):
    a['speed_km_s'] = float(np.linalg.norm(b['pos_km'] - a['pos_km']) / DT)
    a['quat_rate'] = math.degrees(2 * math.acos(min(1, abs(float(np.dot(a['quat'], b['quat'])))))) / DT
rows[-1]['speed_km_s'] = rows[-2]['speed_km_s']; rows[-1]['quat_rate'] = 0.0
# per-phase audit
phase_audit = []
for ph in PH:
    rs = [r for r in rows if ph['t0'] + 16 - 1e-9 <= r['t'] < ph['t0'] + 16 + ph['T'] - 1e-9]
    if not rs:
        continue
    cruise = 'cruise' in ph['name'] or ph['name'] in ('solar_lookback',)
    phase_audit.append(dict(
        name=ph['name'], t0=round(ph['t0'] + 16, 1), T=round(ph['T'], 1),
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
    [r for r in rows if abs(r['t'] - (sol_ph['t0'] + s_)) < 0.051][0]['pos_km'])) / AU, 1)
    for s_ in (0, 10, 20, 30, 40, 52, 65, 80, 90)}
audit = dict(total_s=round(TOTAL, 1), knots=len(rows),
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
json.dump(audit, open(f'{BASE}/audit_full_single4.json', 'w'), indent=1)
# timeline for post labels/HUD (1 s)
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
          open(f'{BASE}/timeline_full_single4.json', 'w'))
# ---- .se ----
HEADER = ['Date "1982.03.31 00:00:00"', 'StopTime', 'PauseMusic', 'FOV 45',
          'HideAllDialogs', 'HideAllToolbars', 'Hide SelPointer', 'Hide Vectors',
          'Show Markers', 'Show Labels', 'Set LabelsSize 1.6', 'Set MarkersSize 1.2']
for k in ['Planets', 'Moons', 'Suns', 'Stars', 'Nebulae', 'Galaxies', 'Clusters',
          'DwarfPlanets', 'Asteroids', 'Comets', 'Barycenters', 'DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets', 'Moons', 'DwarfPlanets', 'Asteroids', 'Comets', 'Suns',
          'Barycenters', 'DwarfMoons', 'Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER += ['Set ExposureComp 0', 'Set DSOBrightness 1', 'Set GalaxyMagnLimit 10',
           'Set NebulaMagnLimit 10', 'Set ClusterMagnLimit 10',
           'Set StarMagnLimit 8', 'Hide Orbits', 'ClearWaypoints', 'Wait 8']
lines = list(HEADER) + ['ClearSplinePaths', 'SplinePath "full_single4" {',
                        'Body "Sol"', 'Parent "Milky Way"', 'SyncRot false',
                        f'Duration {TOTAL:.4f}', 'PosSpline "Catmull-Rom"',
                        'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"',
                        'FollowQuat (1, 0, 0, 0)', 'SplineData {']
for r in rows:
    x, y, z = r['pos_pc']; q = r['quat']
    lines.append(f"({r['t']:.3f}, {x:.16e}, {y:.16e}, {z:.16e}, "
                 f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines += ['}', '}', 'Select "full_single4"', 'Goto { Time 0 }',
          'PlaySplinePath "full_single4"', f'Wait {TOTAL:.4f}']
out = f'{BASE}/se_v9x/full_single4.se'
open(out, 'w').write('\n'.join(lines) + '\n')
print('wrote', out, os.path.getsize(out))
