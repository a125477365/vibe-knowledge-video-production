#!/usr/bin/env python3
"""Mars short segment (spline t60-76) in Body Earth frame, pos+quat
transformed by candidate R_body^-1. Candidates for Earth local frame axes
(columns = local axes in design frame D=(x_ecl,z_ecl,-y_ecl))."""
import re, math
import numpy as np
from scipy.spatial.transform import Rotation
import gen_v9

src = open('se_v9x/probe_single_emj_earthframe.se').read()
header = src.split('ClearSplinePaths')[0]
knot_re = re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), '
                     r'([-\\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
# fix pattern (single backslash in file)
knot_re = re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), '
                     r'([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots = [(float(t), np.array([float(x), float(y), float(z)]),
          np.array([float(a), float(b), float(c), float(d)]))
         for t, x, y, z, a, b, c, d in knot_re.findall(src)]
rows = [k for k in knots if 60 - 1e-9 <= k[0] <= 76 + 1e-9]
H = gen_v9._H_REAL
eps = math.radians(23.43928)

def norm(v): return v / np.linalg.norm(v)
# equatorial axes in D
R_eq = np.column_stack([[1,0,0],
                        [0,-math.sin(eps),-math.cos(eps)],
                        [0, math.cos(eps), -math.sin(eps)]])
# orbital: X toward Sun, Y ecliptic north (D y), Z=X x Y
xs = norm(-H['earth']); yv = np.array([0.,1,0]); zv = norm(np.cross(xs,yv)); yv2 = np.cross(zv,xs)
R_orb_sun = np.column_stack([xs,yv2,zv])
# orbital X anti-sun (velocity-ish), Y north
xa = norm(H['earth']); zv2 = norm(np.cross(xa,yv)); yv3 = np.cross(zv2,xa)
R_orb_anti = np.column_stack([xa,yv3,zv2])
# earth body-fixed: Y? SE local Y up = north pole; X = Greenwich meridian dir
# pole in D: equatorial Z axis above. GMST 188.04464 deg at epoch.
pole = np.array([0, math.cos(eps), -math.sin(eps)])
# Greenwich meridian equatorial vector: RA=GMST, Dec=0 -> ecliptic coords
gmst = math.radians(188.04464)
# equatorial (cosG, sinG, 0) -> ecliptic: x same, y=cos eps*sinG, z=sin eps*sinG
xe, ye, ze = math.cos(gmst), math.cos(eps)*math.sin(gmst), math.sin(eps)*math.sin(gmst)
green = np.array([xe, ze, -ye])  # D
# local axes: X=green, Y=pole, Z=X x Y
R_fix = np.column_stack([norm(green), pole, norm(np.cross(green,pole))])
# re-orthogonalize fix
u,s,vt = np.linalg.svd(R_fix); R_fix = u@vt
if np.linalg.det(R_fix) < 0: u[:,-1] *= -1; R_fix = u@vt

cands = {'eq': R_eq, 'orbsun': R_orb_sun, 'orbanti': R_orb_anti, 'fix': R_fix}
for name, R in cands.items():
    print(name, 'det', round(np.linalg.det(R),4))
    Rt = R.T
    qRinv = Rotation.from_matrix(R).as_quat()  # xyzw, qR for FollowQuat
    def qmul(q1,q2):  # wxyz
        w1,x1,y1,z1=q1; w2,x2,y2,z2=q2
        return np.array([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2,
                         w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2])
    qpre = np.array([qRinv[3],qRinv[0],qRinv[1],qRinv[2]])
    dur = rows[-1][0]-60
    q0 = qmul(qpre, rows[0][2])  # R*q0
    sname = f'calib_mars_{name}pf_v2'
    lines = [header.rstrip(),'ClearSplinePaths',f'SplinePath "{sname}" {{',
             'Body "Earth"','Parent "Sol"','SyncRot false',f'Duration {dur:.4f}',
             'PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"',
             f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})','SplineData {']
    for t,p,q in rows:
        pp = Rt @ p
        qq = q
        lines.append(f"({t-60:.3f}, {pp[0]:.12e}, {pp[1]:.12e}, {pp[2]:.12e}, "
                     f"{qq[0]:.8f}, {qq[1]:.8f}, {qq[2]:.8f}, {qq[3]:.8f}, 0.0)")
    lines += ['}','}',f'Select "{sname}"','Goto { Time 0 }',
              f'PlaySplinePath "{sname}"',f'Wait {dur:.4f}']
    open(f'se_v9x/{sname}.se','w').write('\n'.join(lines)+'\n')
    print(' wrote',sname)
