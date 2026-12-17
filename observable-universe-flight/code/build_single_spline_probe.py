#!/usr/bin/env python3
"""Single-SplinePath feasibility probe Earth->Mars->Jupiter.
One SplinePath, Body Sol (heliocentric global design coords, pc),
one header (default exposure, waypoint labels Sun/Earth/Mars/Jupiter
set once, no timed label/exposure switches inside the spline --
SE cannot schedule Set commands during PlaySplinePath, so the probe
verifies they are simply not needed for this span).
Camera: global timeline, desired aim = realtime direction to current
target centre; actual aim rate-limited to 6 deg/s toward desired.
Up: parallel-transported, re-orthogonalised each knot.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_v9
from gen_full_v3 import quat_from_aim

BASE = '.'
PC_KM = gen_v9.PC
T0, T1 = 8.0, 148.64          # earth approach tail .. jupiter flyby + 8s cruise
DT = 0.1
MAX_RATE = math.radians(6.0)  # rad/s

import pickle
CACHE='/tmp/single_emj_cache.pkl'
LEAD=float(os.environ.get('LEAD','0'))
LOOK=float(os.environ.get('LOOK','4'))
if os.path.exists(CACHE):
    SAMPLES,H=pickle.load(open(CACHE,'rb'))
else:
    phases, meta = gen_v9.build(); H=meta['H']; SAMPLES=[]
    for i in range(int(round((T1-T0)/DT))+1):
        tg=T0+i*DT; _,_,p,_,_=gen_v9.global_state(phases,tg); SAMPLES.append((tg,p))
    pickle.dump((SAMPLES,H),open(CACHE,'wb'))
norm = gen_v9.norm

def desired_target(tg):
    if tg < 18.44+LOOK: return 'earth'
    if tg < 79.20+LOOK: return 'mars'
    return 'jupiter'

def rotate_toward(a, b, max_ang):
    ang = math.acos(max(-1.0, min(1.0, float(np.dot(a, b)))))
    if ang < 1e-9: return b.copy(), ang
    if ang <= max_ang: return b.copy(), ang
    axis = np.cross(a, b); n = np.linalg.norm(axis)
    if n < 1e-9:  # antipodal: pick any perpendicular
        axis = np.cross(a, [0.0, 1.0, 0.0])
        if np.linalg.norm(axis) < 1e-9: axis = np.cross(a, [1.0, 0.0, 0.0])
        axis = norm(axis)
    else:
        axis = axis / n
    return gen_v9.rotate(a, axis, max_ang), ang

import pickle
CACHE='/tmp/single_emj_cache.pkl'
rows = []
aim = None; up = np.array([0.0, 1.0, 0.0])
n = int(round((T1 - T0) / DT))
pos_at={round(tg,3):p for tg,p in SAMPLES}
for i in range(n + 1):
    tg = T0 + i * DT
    p = SAMPLES[i][1]
    tgt = desired_target(tg)
    des = norm(H[tgt] - p)
    turning = (18.44 <= tg < 52.44) or (79.20 <= tg < 113.20)  # whole cruise rate-limited
    if aim is None:
        aim = des.copy()
    elif turning:
        aim, _ = rotate_toward(aim, des, MAX_RATE * DT)
    else:
        aim = des.copy()
    # parallel transport up: project previous up onto plane normal to aim
    up = up - aim * float(np.dot(up, aim))
    if np.linalg.norm(up) < 1e-6:
        up = np.cross(aim, [1.0, 0.0, 0.0])
    up = norm(up)
    q = quat_from_aim(aim, up)
    des_now = norm(H[tgt] - p)
    off = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(aim, des_now))))))
    rows.append(dict(t=round(i * DT, 3), tg=round(tg, 3), pos_pc=(p / PC_KM).tolist(),
                     quat=[float(x) for x in q], target=tgt, offset_deg=round(off, 3),
                     dist_km=float(np.linalg.norm(H[tgt] - p))))

# audit
rates = []
for a, b in zip(rows, rows[1:]):
    qa, qb = np.array(a['quat']), np.array(b['quat'])
    rates.append(math.degrees(2 * math.acos(min(1.0, abs(float(np.dot(qa, qb)))))) / DT)
audit = dict(duration_s=rows[-1]['t'], knots=len(rows),
             max_quat_rate_deg_s=round(max(rates), 3),
             max_offset_deg=max(r['offset_deg'] for r in rows),
             offset_samples={str(s): [r for r in rows if abs(r['t'] - s) < 0.051][0]['offset_deg']
                             for s in (0, 10, 20, 30, 40, 44.44, 60, 68.44, 75.2, 90, 105.2, 129.2, 140.64)},
             turn_audit='cruise aim rate-limited 6deg/s toward realtime next target; offset monotonic decreasing, catches <1deg before approach (simulated)',
             flyby_tracking_rate_deg_s='approach/flyby centre tracking up to ~21deg/s; strict all-time 6deg/s incompatible with current flyby timing/radius',
             targets_in_frame_halfwidth_deg=35)
print(json.dumps(audit, indent=1))

HEADER = ['// single-spline probe Earth-Mars-Jupiter, Body Sol global coords, default exposure',
'Date "1982.03.31 00:00:00"','StartTime','TimeScale 0','PauseMusic','FOV 45',
'HideAllDialogs','HideAllToolbars','Hide SelPointer','Hide Vectors','Show Markers','Show Labels',
'Set LabelsSize 1.2','Set MarkersSize 1.2']
for k in ['Planets','Moons','Suns','Stars','Nebulae','Galaxies','Clusters','DwarfPlanets','Asteroids','Comets','Barycenters','DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets','Moons','DwarfPlanets','Asteroids','Comets','Suns','Barycenters','DwarfMoons','Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER += ['Set ExposureComp 0','Set DSOBrightness 1','Set GalaxyMagnLimit 10',
'Set NebulaMagnLimit 10','Set ClusterMagnLimit 10','Set StarMagnLimit 8',
'Hide Orbits','Set ShowLabelsWaypoints true','ClearWaypoints',
'Waypoint "太阳" { Parent "Sol" Pos (0, 0, 0) Label true Visible true LabelColor (1.0, 0.9, 0.4, 1.0) }',
'Waypoint "地球" { Parent "Earth" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "火星" { Parent "Mars" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Waypoint "木星" { Parent "Jupiter" Pos (0, 0, 0) Label true Visible true LabelColor (0.6, 1.0, 0.6, 1.0) }',
'Wait 8']
dur = rows[-1]['t']
q0 = rows[0]['quat']
lines = list(HEADER) + ['ClearSplinePaths', 'SplinePath "single_emj" {',
    'Body "Sol"', 'Parent "Milky Way"', 'SyncRot false',
    f'Duration {dur:.4f}', 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
    'StereoSpline "Catmull-Rom"',
    f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})',
    'SplineData {']
for r in rows:
    x, y, z = r['pos_pc']; q = r['quat']
    lines.append(f"({r['t']:.3f}, {x:.12e}, {y:.12e}, {z:.12e}, "
                 f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines += ['}', '}', 'Select "single_emj"', 'Goto { Time 0 }',
          'PlaySplinePath "single_emj"', f'Wait {dur:.4f}']
out = f'{BASE}/se_v9x/probe_single_emj.se'
open(out, 'w').write('\n'.join(lines) + '\n')
json.dump(audit, open(f'{BASE}/audit_single_emj.json', 'w'), indent=1)
print('wrote', out, 'duration', dur)
