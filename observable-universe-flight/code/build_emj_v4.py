#!/usr/bin/env python3
"""EMJ v4: measured centres incl Moon, opening Earth-Moon, lookback ~10-14s,
camera turn 12 deg/s, cruise compressed, LabelsSize 1.6.
Trajectory = gen_v9 phases (measured centres) with smooth time-warp
compressing cruise legs; prepended far Earth-Moon opening segment.
Speed: continuous (smooth warp rate), approach decel / departure accel
inherited from gen_v9 log-approach + straight cruise profiles; virtual
speed disclosed in audit (cruise peak in km/s and c multiple)."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_v9
from gen_full_v3 import quat_from_aim
BASE = '.'
loc=json.load(open(f'{BASE}/loc_measurements.json'))
sol=np.array(loc['loc_sol_center']['pos_km'])
meas={'earth':'loc_earth_center','mars':'loc_mars_center','jupiter':'loc_jup_center'}
eps=math.radians(23.4392811); s,c=math.sin(eps),math.cos(eps)
R=np.array([[0,-s,-c],[0,c,-s],[1,0,0.0]])
for k in list(gen_v9._H_REAL):
    gen_v9._H_REAL[k]=R@gen_v9._H_REAL[k]
for k,v in meas.items():
    gen_v9._H_REAL[k]=np.array(loc[v]['pos_km'])-sol
gen_v9.S={k:-gen_v9.norm(v) for k,v in gen_v9._H_REAL.items()}
gen_v9.S['mw_dir']=[0.25,0.15,0.957]; gen_v9.S['m31_dir']=[0.25,0.15,0.957]
phases,meta=gen_v9.build(); H=meta['H']
moon=np.array([-23959468.48693307,-10403829.868924007,-147038456.08585173])
earth=H['earth']; mars=H['mars']; jup=H['jupiter']
print('earth-moon km',np.linalg.norm(moon-earth),'earth-mars',np.linalg.norm(mars-earth),'mars-jup',np.linalg.norm(jup-mars))
# --- time warp: tg (gen time) -> t (film time), cruise compressed ---
# gen: earth depart till 22.44, cruise 22.44-52.44, mars 52.44-83.20,
# cruise 83.20-113.20, jupiter 113.20-148.64. Film starts tg=8.
# rate dtg/dt: 1 in flyby, 1.9 in cruise, smoothstep transitions 4s film.
def rate(t):
    # cruise film windows approx: earth cruise t 14.4-30.2, mars cruise 61-76.8
    r=1.0
    for a,b in [(14.44,30.24),(61.0,76.8)]:
        if a-2<t<b+2:
            u1=min(1,max(0,(t-(a-2))/4)); u2=min(1,max(0,((b+2)-t)/4))
            u=min(u1,u2); u=u*u*(3-2*u)
            r=max(r,1+0.9*u)
    return r
# integrate tg(t)
DT=0.05; ts=[0.0]; tgs=[8.0]
while tgs[-1]<148.64:
    t=ts[-1]; ts.append(t+DT); tgs.append(tgs[-1]+rate(t+DT/2)*DT)
T_FILM=ts[-1]
def tg_of(t):
    return float(np.interp(t,ts,tgs))
print('film duration gen part',T_FILM)
# --- opening prepend: far Earth-Moon -> gen start point ---
_,_,p0,_,_=gen_v9.global_state(phases,8.0)
sun_dir=gen_v9.norm(-earth)  # earth->sun
to_mars=gen_v9.norm(mars-earth)
side=gen_v9.norm(np.cross(sun_dir,to_mars))
# start beyond Moon, ~450k km from Earth: Moon foreground disk + Earth disk
md=gen_v9.norm(moon-earth)
perp_sun=gen_v9.norm(sun_dir-md*float(np.dot(sun_dir,md)))
p_start=earth+md*450000+perp_sun*45000
print('start dist earth',np.linalg.norm(p_start-earth),'moon',np.linalg.norm(p_start-moon))
T_OPEN=16.0
def smooth(u): return u*u*(3-2*u)
def open_pos(t):
    u=t/T_OPEN
    # hold opening Earth-Moon shot, then accelerate through Earth pass
    w=(max(0.0,u-0.32)/0.68)**1.25
    # quadratic bezier via control point offset side
    ctrl=(p_start+p0)/2+perp_sun*90000+side*40000
    return (1-w)**2*p_start+2*(1-w)*w*ctrl+w**2*p0
# camera schedule (film time, gen part offset by T_OPEN)
# opening: aim Earth-Moon midpoint till t=10, then Earth centre lookback
# till t=T_OPEN+14 (Earth-Moon-Sun frame check in audit), turn 12deg/s to Mars.
# Mars: exact lookback 10s after flyby end, turn 12 to Jupiter.
# flyby ends (gen): earth 18.44? use target switch tg: earth->mars lookback
# ends tg 22.44 in v2 (+4s). v3: lookback till tg 26.44 equivalent film time.
def film_t_of_tg(tg):
    return float(np.interp(tg,tgs,ts))+T_OPEN
t_earth_lb_end=film_t_of_tg(26.44)
t_mars_lb_end=film_t_of_tg(89.20)  # flyby end tg79.2 +10s lookback (gen-time equiv)
print('earth lookback end film',t_earth_lb_end,'mars lookback end',t_mars_lb_end)
MAX_RATE=math.radians(12.0)
def rotate_toward(a,b,max_ang):
    ang=math.acos(max(-1,min(1,float(np.dot(a,b)))))
    if ang<1e-9 or ang<=max_ang: return b.copy()
    axis=np.cross(a,b); n=np.linalg.norm(axis)
    axis=axis/n if n>1e-9 else gen_v9.norm(np.cross(a,[0,1,0]))
    return gen_v9.rotate(a,axis,max_ang)
rows=[]; aim=None; earth_turn_started=[False]; prev_q=None; up=np.array([-s,c,0.0]); cruise_turn=[False]; prev_tgt=[None]
T_TOTAL=T_OPEN+T_FILM; step=0.1; n=int(round(T_TOTAL/step))
speeds=[]
prev_p=None
for i in range(n+1):
    t=i*step
    if t<T_OPEN:
        p=open_pos(t)
        u=min(1,max(0,(t-9)/5)); u=u*u*(3-2*u)
        tgt_pt=earth; tgt='earthmoon' if t<10 else 'earth'
        bis=gen_v9.norm(gen_v9.norm(earth-p)+gen_v9.norm(moon-p))
        des=gen_v9.norm(bis*(1-u)+gen_v9.norm(earth-p)*u); turning=False
    else:
        tg=tg_of(t-T_OPEN)
        _,_,p,_,_=gen_v9.global_state(phases,tg)
        if not earth_turn_started[0]: tgt_pt,tgt,turning=earth,'earth',False
        elif tg<79.20: tgt_pt,tgt,turning=mars,'mars',True
        elif t<t_mars_lb_end: tgt_pt,tgt,turning=mars,'mars',False
        else: tgt_pt,tgt,turning=jup,'jupiter',True
        des=gen_v9.norm(tgt_pt-p)
        if not earth_turn_started[0] and t>24:
            ed=gen_v9.norm(earth-p)
            def _a(pt): return math.degrees(math.acos(max(-1,min(1,float(np.dot(ed,gen_v9.norm(pt-p)))))))
            if np.linalg.norm(earth-p)>4e6 and _a(moon)<15 and _a(np.zeros(3))<15:
                earth_turn_started[0]=True; print('earth turn start film',t,'dist',np.linalg.norm(earth-p),'moon ang',_a(moon),'sun ang',_a(np.zeros(3)))
    # during turn windows rate-limit; exact tracking otherwise.
    # turn window ends when offset <0.5deg (then exact)
    if tgt!=prev_tgt[0] and turning: cruise_turn[0]=True
    prev_tgt[0]=tgt
    if aim is None: aim=des.copy()
    else:
        lim=MAX_RATE if cruise_turn[0] else math.radians(40.0)
        aim=rotate_toward(aim,des,lim*step)
        if cruise_turn[0] and math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,des))))))<1.0:
            cruise_turn[0]=False
    up=up-aim*float(np.dot(up,aim))
    if np.linalg.norm(up)<1e-6: up=np.cross(aim,[1,0,0])
    up=gen_v9.norm(up); q=quat_from_aim(aim,up)
    if prev_q is not None and float(np.dot(prev_q,q))<0: q=-q
    prev_q=q.copy()
    if prev_p is not None: speeds.append(float(np.linalg.norm(p-prev_p))/step)
    prev_p=p.copy()
    def ang_to(pt): return round(math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,gen_v9.norm(pt-p))))))),2)
    rows.append(dict(t=round(t,3),pos_pc=(p/gen_v9.PC).tolist(),pos_km=p.tolist(),aim=aim.tolist(),up=up.tolist(),quat=[float(x) for x in q],
        target=tgt,offset_deg=ang_to(tgt_pt),ang_earth=ang_to(earth),ang_moon=ang_to(moon),
        ang_sun=ang_to(np.zeros(3)),dist_earth_km=float(np.linalg.norm(earth-p)),
        dist_target_km=float(np.linalg.norm(tgt_pt-p))))
rates=[math.degrees(2*math.acos(min(1,abs(float(np.dot(a['quat'],b['quat']))))))/step for a,b in zip(rows,rows[1:])]
# cruise turn rates: max rate while turning windows (offset>1)
turn_rates=[r for r,row in zip(rates,rows[1:]) if row['offset_deg']>1]
audit=dict(duration_s=rows[-1]['t'],knots=len(rows),
 min_adjacent_quat_dot=round(min(float(np.dot(a['quat'],b['quat'])) for a,b in zip(rows,rows[1:])),6),
 max_quat_rate_deg_s=round(max(rates),2),max_turn_rate_deg_s=round(max(turn_rates),2) if turn_rates else 0,
 peak_speed_km_s=round(max(speeds)),peak_speed_c=round(max(speeds)/299792.458,2),
 earth_lookback_end_s=round(t_earth_lb_end,1),mars_lookback_end_s=round(t_mars_lb_end,1),
 samples={str(x):{k:[r for r in rows if abs(r['t']-x)<0.051][0][k] for k in ('target','offset_deg','ang_earth','ang_moon','ang_sun','dist_earth_km')} for x in (0,7,14,21,28,35,50,65,80,95,110,125)},
 frame='measured centres incl Moon rel Sol; FollowQuat identity; LabelsSize 1.6')
print(json.dumps(audit,indent=1))
centres=dict(earth=earth.tolist(),moon=moon.tolist(),sun=[0,0,0],mars=mars.tolist(),jupiter=jup.tolist())
json.dump(dict(duration=rows[-1]['t'],centres_km=centres,rows=[{k:r[k] for k in ('t','pos_km','aim','up','target')} for r in rows]),open(f'{BASE}/timeline_emj_v4.json','w'))
# v4 audit extras
def _ang(r,pt):
    p=np.array(r['pos_km']); a=np.array(r['aim']); d=pt-p; d=d/np.linalg.norm(d)
    return math.degrees(math.acos(max(-1,min(1,float(np.dot(a,d))))))
audit['opening_dist_earth_km']=round(float(np.linalg.norm(p_start-earth)))
audit['opening_dist_moon_km']=round(float(np.linalg.norm(p_start-moon)))
audit['opening_ang_earth_deg']=round(_ang(rows[0],earth),2)
audit['opening_ang_moon_deg']=round(_ang(rows[0],moon),2)
audit['opening_earth_px720']=round(720*math.degrees(2*math.atan(6371/np.linalg.norm(p_start-earth)))/45)
audit['opening_moon_px720']=round(720*math.degrees(2*math.atan(1737/np.linalg.norm(p_start-moon)))/45)
audit['jupiter_max_offset_deg']=round(max(_ang(r,jup) for r in rows if r['t']>95),2)
audit['earth_lookback_max_ang_deg']={k:round(max(_ang(r,pt) for r in rows if 28<r['t']<36),1) for k,pt in [('earth',earth),('moon',moon),('sun',np.zeros(3))]}
print('V4AUDIT',{k:audit[k] for k in audit if k.startswith(('opening','jupiter','earth_lookback'))})
HEADER=['Date "1982.03.31 00:00:00"','StopTime','PauseMusic','FOV 45','HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Hide Labels','Set LabelsSize 1.6','Set MarkersSize 1.4']
for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters','DwarfPlanets','Asteroids','Comets','Barycenters','DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets','Moons','DwarfPlanets','Asteroids','Comets','Suns','Barycenters','DwarfMoons','Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER+=['Set ExposureComp 0','Set DSOBrightness 1','Set GalaxyMagnLimit 10','Set NebulaMagnLimit 10','Set ClusterMagnLimit 10','Set StarMagnLimit 8','Hide Orbits','Set ShowLabelsWaypoints false','ClearWaypoints',
'Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }',
'Waypoint "地球" { Parent "Earth" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "月球" { Parent "Moon" Pos (0, 0, 0) Label true Visible true LabelColor (0.9, 0.9, 0.9, 1.0) }',
'Waypoint "火星" { Parent "Mars" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "木星" { Parent "Jupiter" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }','Wait 8']
dur=rows[-1]['t']
lines=list(HEADER)+['ClearSplinePaths','SplinePath "emj_v4" {','Body "Sol"','Parent "Milky Way"','SyncRot false',f'Duration {dur:.4f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"','FollowQuat (1, 0, 0, 0)','SplineData {']
for r in rows:
    x,y,z=r['pos_pc']; q=r['quat']
    lines.append(f"({r['t']:.3f}, {x:.12e}, {y:.12e}, {z:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines+=['}','}','Select "emj_v4"','Goto { Time 0 }','PlaySplinePath "emj_v4"',f'Wait {dur:.4f}']
out=f'{BASE}/se_v9x/probe_emj_v4.se'; open(out,'w').write('\n'.join(lines)+'\n')
json.dump(audit,open(f'{BASE}/audit_emj_v4.json','w'),indent=1)
print('wrote',out,dur)
