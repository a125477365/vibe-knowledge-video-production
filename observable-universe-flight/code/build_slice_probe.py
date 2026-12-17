#!/usr/bin/env python3
"""Slice timeline_full_single4 rows [t0,t1] into a standalone probe .se
(same knots/aim/up, time rebased). Usage: name t0 t1 [extra header lines...]"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from gen_full_v3 import quat_from_aim
import gen_v9
BASE = '.'
name, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
extra = sys.argv[4:]
d = json.load(open(f'{BASE}/timeline_full_single4.json'))
rows = [r for r in d['rows'] if t0 - 1e-9 <= r['t'] <= t1 + 1e-9]
assert rows and abs(rows[0]['t'] - t0) < 0.11, rows[0]['t']
HEADER = ['Date "1982.03.31 00:00:00"', 'StopTime', 'PauseMusic', 'FOV 45',
          'HideAllDialogs', 'HideAllToolbars', 'Hide SelPointer', 'Hide Vectors',
          'Show Markers', 'Hide Labels', 'Set LabelsSize 1.6', 'Set MarkersSize 1.4']
for k in ['Planets', 'Moons', 'Suns', 'Stars', 'Nebulae', 'Galaxies', 'Clusters',
          'DwarfPlanets', 'Asteroids', 'Comets', 'Barycenters', 'DwarfMoons']:
    HEADER.append(f'Set ShowLabels{k} false')
HEADER.append('Set ShowConstelLabels false')
for k in ['Planets', 'Moons', 'DwarfPlanets', 'Asteroids', 'Comets', 'Suns',
          'Barycenters', 'DwarfMoons', 'Ships']:
    HEADER.append(f'Set ShowOrbits{k} false')
HEADER += ['Set ExposureComp 0', 'Set DSOBrightness 1', 'Set GalaxyMagnLimit 10',
           'Set NebulaMagnLimit 10', 'Set ClusterMagnLimit 10',
           'Set StarMagnLimit 8', 'Hide Orbits', 'ClearWaypoints'] + extra + ['Wait 8']
dur = rows[-1]['t'] - t0
lines = list(HEADER) + ['ClearSplinePaths', f'SplinePath "{name}" {{',
                        'Body "Sol"', 'Parent "Milky Way"', 'SyncRot false',
                        f'Duration {dur:.4f}', 'PosSpline "Catmull-Rom"',
                        'RotSpline "Slerp"', 'StereoSpline "Catmull-Rom"',
                        'FollowQuat (1, 0, 0, 0)', 'SplineData {']
prev_q = None
for r in rows:
    p = np.array(r['pos_km']) / gen_v9.PC
    q = quat_from_aim(np.array(r['aim']), np.array(r['up']))
    if prev_q is not None and float(np.dot(prev_q, q)) < 0:
        q = -q
    prev_q = q.copy()
    lines.append(f"({r['t']-t0:.3f}, {p[0]:.16e}, {p[1]:.16e}, {p[2]:.16e}, "
                 f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
lines += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }',
          f'PlaySplinePath "{name}"', f'Wait {dur:.4f}']
out = f'{BASE}/se_v9x/{name}.se'
open(out, 'w').write('\n'.join(lines) + '\n')
print('wrote', out, 'dur', dur, 'knots', len(rows))
