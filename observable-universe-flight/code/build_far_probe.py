#!/usr/bin/env python3
"""Far-scale single-spline probe: MW recede -> universe end.
One SplinePath Body Sol FQ identity, pos pc rel Sol centre (location frame,
measured centres). Start 60k ly from MW centre along e_out (optimised:
M31/LMC/SMC offsets 3-4deg at 2.5M ly, MW disk incl 76deg), log recede
to 1.1 x observable radius (51.15 Gly), early decel, true stop, aim MW.
Tests Catmull-Rom + float precision across 1e5 ly -> 5e10 ly and
default-exposure galaxy field / ending brightness."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_v9
from gen_full_v3 import quat_from_aim
BASE = '.'
loc = json.load(open(f'{BASE}/loc_measurements_full.json'))
sol = np.array(loc['loc_sol_center']['pos_km'])
def C(k):
    key = 'loc_jup_center' if k == 'jupiter' else f'loc_{k}_center'
    return np.array(loc[key]['pos_km']) - sol
LY = gen_v9.LY; PC = gen_v9.PC
mw = C('milkyway')
E_OUT = gen_v9.norm(np.array([-0.0989, -0.7583, -0.6444]))
R0, R1, T = 1.5e5 * LY, 1.1 * 46.5e9 * LY, 80.0
shape = gen_v9.LogShape(R0, R1, T, [0, 10, 25, 45, 65, 80],
                        [0.05, 0.18, 0.22, 0.16, 0.06, 0.0])
ngp = gen_v9.norm(np.array([-0.198, 0.456, -0.868]))
aim = -E_OUT
up = gen_v9.norm(ngp - aim * float(np.dot(ngp, aim)))
q = quat_from_aim(aim, up)
def ang(a, b):
    return math.degrees(math.acos(max(-1, min(1, float(np.dot(gen_v9.norm(a), gen_v9.norm(b)))))))
rows = []
for i in range(int(T / 0.1) + 1):
    t = i * 0.1
    r = shape.s_of(t)
    p = mw + E_OUT * r
    rows.append(dict(t=t, r_ly=r / LY, pos_pc=(p / PC).tolist(),
                     off={k: round(ang(C(k) - p, mw - p), 2)
                          for k in ('m31', 'lmc', 'smc')},
                     mw_diam_deg=round(math.degrees(2 * math.atan(5e4 * LY / r)), 3)))
audit = dict(duration_s=T, knots=len(rows), e_out=E_OUT.tolist(),
             r_start_ly=R0 / LY, r_end_ly=R1 / LY,
             samples={str(s): [r for r in rows if abs(r['t'] - s) < 0.051][0]
                      for s in (0, 10, 20, 30, 40, 50, 60, 70, 80)})
audit['samples']={k:{kk:vv for kk,vv in v.items() if kk!='pos_pc'} for k,v in audit['samples'].items()}
print(json.dumps(audit, indent=1))
HEADER = ['Date "1982.03.31 00:00:00"', 'StopTime', 'PauseMusic', 'FOV 45',
          'HideAllDialogs', 'HideAllToolbars', 'Hide SelPointer', 'Hide Vectors',
          'Show Markers', 'Show Labels', 'Set LabelsSize 1.2', 'Set MarkersSize 1.2']
for k in ['Planets', 'Moons', 'Suns', 'Stars', 'Nebulae', 'Clusters',
          'DwarfPlanets', 'Asteroids', 'Comets', 'Barycenters', 'DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowLabelsGalaxies true')  # probe only: identify M31/LMC/SMC
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets', 'Moons', 'DwarfPlanets', 'Asteroids', 'Comets', 'Suns',
          'Barycenters', 'DwarfMoons', 'Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER += ['Set ExposureComp 0', 'Set DSOBrightness 1', 'Set GalaxyMagnLimit 10',
           'Set NebulaMagnLimit 10', 'Set ClusterMagnLimit 10',
           'Set StarMagnLimit 8', 'Hide Orbits', 'ClearWaypoints', 'Wait 8']
lines = list(HEADER) + ['ClearSplinePaths', 'SplinePath "far_probe1" {',
                        'Body "Sol"', 'Parent "Milky Way"', 'SyncRot false',
                        f'Duration {T:.4f}', 'PosSpline "Catmull-Rom"',
                        'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"',
                        'FollowQuat (1, 0, 0, 0)', 'SplineData {']
for r in rows:
    x, y, z = r['pos_pc']
    lines.append(f"({r['t']:.3f}, {x:.16e}, {y:.16e}, {z:.16e}, "
                 f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines += ['}', '}', 'Select "far_probe1"', 'Goto { Time 0 }',
          'PlaySplinePath "far_probe1"', f'Wait {T:.4f}']
out = f'{BASE}/se_v9x/probe_far1.se'
open(out, 'w').write('\n'.join(lines) + '\n')
json.dump(audit, open(f'{BASE}/audit_far_probe.json', 'w'), indent=1)
print('wrote', out, os.path.getsize(out))
