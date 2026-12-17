#!/usr/bin/env python3
"""Calibration variants for single-spline frame: same knots/quats as
probe_single_emj.se, only Body/Parent/position-origin differ.
A earth_sol: Body Earth Parent Sol, pos = p - H_earth (proven segmented frame)
B sol_sol:   Body Sol Parent Sol, pos = p (heliocentric)
C sol_mw:    Body Sol Parent Milky Way, pos = p (failed full probe frame)
Short: spline t 0..10 (global 8..18, Earth big disk approach).
Also D: full EMJ single spline in A frame (pos p-H_earth), ready if A wins.
"""
import re, os
import numpy as np
import gen_v9

BASE = '.'
src = open(f'{BASE}/se_v9x/probe_single_emj.se').read()
header = src.split('ClearSplinePaths')[0]
knot_re = re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), '
                     r'([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots = [(float(t), np.array([float(x), float(y), float(z)]),
          [float(a), float(b), float(c), float(d)])
         for t, x, y, z, a, b, c, d in knot_re.findall(src)]
print('knots', len(knots), knots[0][0], knots[-1][0])

phases, meta = gen_v9.build()
H = meta['H']
earth_pc = H['earth'] / gen_v9.PC
print('earth_pc', earth_pc)

def write(name, body, parent, offset_pc, tmax):
    rows = [k for k in knots if k[0] <= tmax + 1e-9]
    dur = rows[-1][0]
    q0 = rows[0][2]
    lines = [header.rstrip(), 'ClearSplinePaths', f'SplinePath "{name}" {{',
             f'Body "{body}"', f'Parent "{parent}"', 'SyncRot false',
             f'Duration {dur:.4f}', 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
             'StereoSpline "Catmull-Rom"',
             f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})',
             'SplineData {']
    for t, p, q in rows:
        pp = p - offset_pc
        lines.append(f"({t:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, "
                     f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
    lines += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }',
              f'PlaySplinePath "{name}"', f'Wait {dur:.4f}']
    out = f'{BASE}/se_v9x/{name}.se'
    open(out, 'w').write('\n'.join(lines) + '\n')
    print(out, os.path.getsize(out), 'dur', dur)

write('calib_a_earth_sol', 'Earth', 'Sol', earth_pc, 10.0)
write('calib_b_sol_sol', 'Sol', 'Sol', np.zeros(3), 10.0)
write('calib_c_sol_mw', 'Sol', 'Milky Way', np.zeros(3), 10.0)
write('probe_single_emj_earthframe', 'Earth', 'Sol', earth_pc, 9999)
write('probe_single_emj_solsol', 'Sol', 'Sol', np.zeros(3), 9999)
