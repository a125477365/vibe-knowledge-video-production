#!/usr/bin/env python3
"""Earth body-fixed frame candidate: pos_local = R^T (p - H_earth),
R columns = Earth local axes in design frame D=(x_ecl,z_ecl,-y_ecl).
Local Y = north pole (0,cos eps,sin eps)_D.
Local X = Greenwich meridian dir at epoch GMST=188.045deg:
 eq (cos t,sin t,0) -> D (cos t, sin eps sin t, -cos eps sin t).
Local Z = X cross Y (right-handed Y-up). Quat unchanged (world frame).
Tests: earth seg t0-10, mars seg t60-76 (retimed 0-16)."""
import re, os, math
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

eps = math.radians(23.43928); th = math.radians(188.04464)
Y = np.array([0, math.cos(eps), math.sin(eps)])
X = np.array([math.cos(th), math.sin(eps)*math.sin(th), -math.cos(eps)*math.sin(th)])
Z = np.cross(X, Y); Z /= np.linalg.norm(Z)
X = np.cross(Y, Z)
R = np.column_stack([X, Y, Z])
print('R=\n', R)

phases, meta = gen_v9.build()
earth_pc = meta['H']['earth'] / gen_v9.PC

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

write('calib_e_earthfixed_earth', 0, 10)
write('calib_e_earthfixed_mars', 60, 76)
write('probe_single_emj_earthfixed', 0, 9999)
