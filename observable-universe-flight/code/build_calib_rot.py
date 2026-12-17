#!/usr/bin/env python3
"""Rotation candidates for Body Sol spline frame, short Earth approach.
B2 pos=Rx(+eps)p quat same; B3 pos=Rx(-eps)p quat same;
B4 pos=Rx(+eps)p quat premultiplied by Rx(eps) quat.
eps=23.43928deg obliquity."""
import re, os, math
import numpy as np

BASE = '.'
src = open(f'{BASE}/se_v9x/probe_single_emj.se').read()
header = src.split('ClearSplinePaths')[0]
knot_re = re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), '
                     r'([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots = [(float(t), np.array([float(x), float(y), float(z)]),
          np.array([float(a), float(b), float(c), float(d)]))
         for t, x, y, z, a, b, c, d in knot_re.findall(src) if float(t) <= 10.0]

def Rx(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def qmul(q1, q2):  # wxyz, apply q2 then q1
    w1,x1,y1,z1 = q1; w2,x2,y2,z2 = q2
    return np.array([w1*w2-x1*x2-y1*y2-z1*z2,
                     w1*x2+x1*w2+y1*z2-z1*y2,
                     w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2])

EPS = 23.43928
def write(name, R, qpre=None):
    rows = []
    for t, p, q in knots:
        qq = qmul(qpre, q) if qpre is not None else q
        rows.append((t, R @ p, qq))
    dur = rows[-1][0]; q0 = rows[0][2]
    lines = [header.rstrip(), 'ClearSplinePaths', f'SplinePath "{name}" {{',
             'Body "Sol"', 'Parent "Sol"', 'SyncRot false',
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
    print(out, os.path.getsize(out))

qrx = np.array([math.cos(math.radians(EPS/2)), math.sin(math.radians(EPS/2)), 0, 0])
write('calib_b2_rxplus', Rx(EPS))
write('calib_b3_rxminus', Rx(-EPS))
write('calib_b4_rxplus_q', Rx(EPS), qpre=qrx)
