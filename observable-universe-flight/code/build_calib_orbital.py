#!/usr/bin/env python3
"""Orbital-frame candidate: spline coords in Body-Parent frame,
X toward Parent (Sun), Y ecliptic north, Z=X cross Y.
Body Earth Parent Sol: pos_local = R^T (p - H_earth), quat unchanged.
Tests earth t0-10, mars t60-76, jupiter t124-140.6; full EMJ ready."""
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

phases, meta = gen_v9.build()
H = meta['H']; earth_pc = H['earth'] / gen_v9.PC
X = -H['earth'] / np.linalg.norm(H['earth'])
Y = np.array([0.0, 1.0, 0.0]); Y = Y - X*np.dot(X, Y); Y /= np.linalg.norm(Y)
Z = np.cross(X, Y)
R = np.column_stack([X, Y, Z])
print('R orbital earth=\n', R)

def write(name, t0, t1):
    rows = [(t-t0, R.T @ (p-earth_pc), q) for t, p, q in knots if t0-1e-9 <= t <= t1+1e-9]
    dur = rows[-1][0]; q0 = rows[0][2]
    lines = [header.rstrip(), 'ClearSplinePaths', f'SplinePath "{name}" {{',
             'Body "Earth"', 'Parent "Sol"', 'SyncRot false',
             f'Duration {dur:.4f}', 'PosSpline "Catmull-Rom"', 'RotSpline "Slerp"',
             'StereoSpline "Catmull-Rom"',
             f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})',
             'SplineData {']
    for t, p, q in rows:
        lines.append(f"({t:.3f}, {p[0]:.12e}, {p[1]:.12e}, {p[2]:.12e}, "
                     f"{q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
    lines += ['}', '}', f'Select "{name}"', 'Goto { Time 0 }',
              f'PlaySplinePath "{name}"', f'Wait {dur:.4f}']
    out = f'{BASE}/se_v9x/{name}.se'
    open(out, 'w').write('\n'.join(lines) + '\n')
    print(out, os.path.getsize(out), dur)

write('calib_o_orbital_earth', 0, 10)
write('calib_o_orbital_mars', 60, 76)
write('calib_o_orbital_jupiter', 124, 140.6)
write('probe_single_emj_orbital', 0, 9999)
