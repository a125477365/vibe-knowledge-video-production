#!/usr/bin/env python3
"""EMJ single spline in measured location frame. FQ identity (measured:
world pos = Body_pos + FQ^-1 * pos_data; world quat = FQ^-1 * quat_data).
Earth/Mars/Jupiter centres = location-export measured, rel Sol centre.
Other planets: design rotated by exact ecliptic->location rotation
(obliquity 23.4392811deg), only affects Jupiter exit geometry approx."""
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
R=np.array([[0,-s,-c],[0,c,-s],[1,0,0.0]])  # design (x_ecl,z_ecl,-y_ecl) -> location (y_eq,z_eq,x_eq)
for k in list(gen_v9._H_REAL):
    gen_v9._H_REAL[k]=R@gen_v9._H_REAL[k]
for k,v in meas.items():
    gen_v9._H_REAL[k]=np.array(loc[v]['pos_km'])-sol
gen_v9.S={k:-gen_v9.norm(v) for k,v in gen_v9._H_REAL.items()}
gen_v9.S['mw_dir']=[0.25,0.15,0.957]; gen_v9.S['m31_dir']=[0.25,0.15,0.957]
phases,meta=gen_v9.build(); H=meta['H']
print('H earth/mars/jup km'); [print(k,H[k]) for k in meas]
T0,T1,DT=8.0,148.64,0.1
MAX_RATE=math.radians(6.0)
def desired_target(tg):
    if tg<18.44+4: return 'earth'
    if tg<79.20+4: return 'mars'
    return 'jupiter'
def rotate_toward(a,b,max_ang):
    ang=math.acos(max(-1,min(1,float(np.dot(a,b)))))
    if ang<1e-9 or ang<=max_ang: return b.copy()
    axis=np.cross(a,b); n=np.linalg.norm(axis)
    axis=axis/n if n>1e-9 else gen_v9.norm(np.cross(a,[0,1,0]))
    return gen_v9.rotate(a,axis,max_ang)
rows=[]; aim=None; prev_q=None; up=np.array([-s,c,0.0])  # ecliptic north in location frame
n=int(round((T1-T0)/DT))
for i in range(n+1):
    tg=T0+i*DT; _,_,p,_,_=gen_v9.global_state(phases,tg)
    tgt=desired_target(tg); des=gen_v9.norm(H[tgt]-p)
    turning=(22.44<=tg<52.44) or (83.20<=tg<113.20)  # exact lookback first, then rate-limited turn
    aim=des.copy() if aim is None or not turning else rotate_toward(aim,des,MAX_RATE*DT)
    up=up-aim*float(np.dot(up,aim))
    if np.linalg.norm(up)<1e-6: up=np.cross(aim,[1,0,0])
    up=gen_v9.norm(up); q=quat_from_aim(aim,up)
    if prev_q is not None and float(np.dot(prev_q,q))<0: q=-q  # force adjacent dot>=0, no long-arc slerp
    prev_q=q.copy()
    off=math.degrees(math.acos(max(-1,min(1,float(np.dot(aim,des))))))
    rows.append(dict(t=round(i*DT,3),tg=round(tg,3),pos_pc=(p/gen_v9.PC).tolist(),quat=[float(x) for x in q],target=tgt,offset_deg=round(off,3),dist_km=float(np.linalg.norm(H[tgt]-p))))
rates=[math.degrees(2*math.acos(min(1,abs(float(np.dot(a['quat'],b['quat']))))))/DT for a,b in zip(rows,rows[1:])]
audit=dict(duration_s=rows[-1]['t'],knots=len(rows),min_adjacent_quat_dot=round(min(float(np.dot(a['quat'],b['quat'])) for a,b in zip(rows,rows[1:])),6),max_quat_rate_deg_s=round(max(rates),3),max_offset_deg=max(r['offset_deg'] for r in rows),
 offset_samples={str(s_):[r for r in rows if abs(r['t']-s_)<0.051][0]['offset_deg'] for s_ in (0,10,20,30,40,44.44,60,68.44,75.2,90,105.2,129.2,140.64)},
 dist_samples_km={str(s_):round([r for r in rows if abs(r['t']-s_)<0.051][0]['dist_km']) for s_ in (0,10.44,44.44,68.44,105.2,129.2,140.64)},
 frame='location-export measured centres rel Sol; FollowQuat identity')
print(json.dumps(audit,indent=1))
HEADER=['Date "1982.03.31 00:00:00"','StopTime','PauseMusic','FOV 45','HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels','Set LabelsSize 1.2','Set MarkersSize 1.2']
for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters','DwarfPlanets','Asteroids','Comets','Barycenters','DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets','Moons','DwarfPlanets','Asteroids','Comets','Suns','Barycenters','DwarfMoons','Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER+=['Set ExposureComp 0','Set DSOBrightness 1','Set GalaxyMagnLimit 10','Set NebulaMagnLimit 10','Set ClusterMagnLimit 10','Set StarMagnLimit 8','Hide Orbits','Set ShowLabelsWaypoints true','ClearWaypoints',
'Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }',
'Waypoint "地球" { Parent "Earth" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "火星" { Parent "Mars" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "木星" { Parent "Jupiter" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }','Wait 8']
dur=rows[-1]['t']
lines=list(HEADER)+['ClearSplinePaths','SplinePath "emj_loc2" {','Body "Sol"','Parent "Milky Way"','SyncRot false',f'Duration {dur:.4f}','PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"','FollowQuat (1, 0, 0, 0)','SplineData {']
for r in rows:
    x,y,z=r['pos_pc']; q=r['quat']
    lines.append(f"({r['t']:.3f}, {x:.12e}, {y:.12e}, {z:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines+=['}','}','Select "emj_loc2"','Goto { Time 0 }','PlaySplinePath "emj_loc2"',f'Wait {dur:.4f}']
out=f'{BASE}/se_v9x/probe_emj_loc2.se'; open(out,'w').write('\n'.join(lines)+'\n')
json.dump(audit,open(f'{BASE}/audit_emj_loc2.json','w'),indent=1)
print('wrote',out,dur)
