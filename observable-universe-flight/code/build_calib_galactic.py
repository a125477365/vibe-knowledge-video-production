#!/usr/bin/env python3
"""Body Sol Parent Milky Way galactic-frame candidate.
Local X toward galactic centre, Y galactic north pole, Z=X cross Y,
axes expressed in design frame D=(x_ecl,z_ecl,-y_ecl).
pos_local=R^T p_design, quat unchanged and quat-transformed variants."""
import re, os, math
import numpy as np
BASE = '.'
src=open(f'{BASE}/se_v9x/probe_single_emj.se').read()
header=src.split('ClearSplinePaths')[0]
knot_re=re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), '
                   r'([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots=[(float(t),np.array([float(x),float(y),float(z)]),
        np.array([float(a),float(b),float(c),float(d)]))
       for t,x,y,z,a,b,c,d in knot_re.findall(src)]
def ecl2D(lon,lat):
    lo,la=math.radians(lon),math.radians(lat)
    e=np.array([math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)])
    return np.array([e[0],e[2],-e[1]])
X=ecl2D(266.84,-5.61); Y=ecl2D(180.0,29.81)
Y=Y-X*np.dot(X,Y); Y/=np.linalg.norm(Y); Z=np.cross(X,Y)
R=np.column_stack([X,Y,Z]); print('R gal=\n',R)
def mat2quat(m):
    tr=np.trace(m)
    if tr>0:
        s=math.sqrt(tr+1)*2; q=np.array([0.25*s,(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s])
    else:
        i=int(np.argmax(np.diag(m)))
        if i==0:
            s=math.sqrt(1+m[0,0]-m[1,1]-m[2,2])*2; q=np.array([(m[2,1]-m[1,2])/s,0.25*s,(m[0,1]+m[1,0])/s,(m[0,2]+m[2,0])/s])
        elif i==1:
            s=math.sqrt(1+m[1,1]-m[0,0]-m[2,2])*2; q=np.array([(m[0,2]-m[2,0])/s,(m[0,1]+m[1,0])/s,0.25*s,(m[1,2]+m[2,1])/s])
        else:
            s=math.sqrt(1+m[2,2]-m[0,0]-m[1,1])*2; q=np.array([(m[1,0]-m[0,1])/s,(m[0,2]+m[2,0])/s,(m[1,2]+m[2,1])/s,0.25*s])
    return q/np.linalg.norm(q)
def qmul(a,b):
    w1,x1,y1,z1=a; w2,x2,y2,z2=b
    return np.array([w1*w2-x1*x2-y1*y2-z1*z2,w1*x2+x1*w2+y1*z2-z1*y2,
                     w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2])
qRT=mat2quat(R.T)
def write(name,t0,t1,M,qpre=None):
    rows=[]
    for t,p,q in knots:
        if t0-1e-9<=t<=t1+1e-9:
            qq=qmul(qpre,q) if qpre is not None else q
            rows.append((t-t0,M@p,qq))
    dur=rows[-1][0]; q0=rows[0][2]
    lines=[header.rstrip(),'ClearSplinePaths',f'SplinePath "{name}" {{',
           'Body "Sol"','Parent "Milky Way"','SyncRot false',f'Duration {dur:.4f}',
           'PosSpline "Catmull-Rom"','RotSpline "Slerp"','StereoSpline "Catmull-Rom"',
           f'FollowQuat ({q0[0]:.8f}, {q0[1]:.8f}, {q0[2]:.8f}, {q0[3]:.8f})','SplineData {']
    for t,p,q in rows:
        lines.append(f"({t:.3f}, {p[0]:.12e}, {p[1]:.12e}, {p[2]:.12e}, {q[0]:.8f}, {q[1]:.8f}, {q[2]:.8f}, {q[3]:.8f}, 0.0)")
    lines+=['}','}',f'Select "{name}"','Goto { Time 0 }',f'PlaySplinePath "{name}"',f'Wait {dur:.4f}']
    out=f'{BASE}/se_v9x/{name}.se'; open(out,'w').write('\n'.join(lines)+'\n')
    print(out,os.path.getsize(out),dur)
write('calib_g_galactic_earth',0,10,R.T)
write('calib_g2_galactic_earth_q',0,10,R.T,qpre=qRT)
write('calib_g_galactic_mars',60,76,R.T)
write('probe_single_emj_galactic',0,9999,R.T)
write('probe_single_emj_galactic_q',0,9999,R.T,qpre=qRT)
