import pickle, numpy as np, math, re
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import gen_v9; H=gen_v9._H_REAL; d={}
src=open('se_v9x/probe_single_emj.se').read()
knot_re=re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots={}; pos={}
for t,x,y,z,a,b,c,dd in knot_re.findall(src):
    knots[round(float(t),1)]=np.array([float(a),float(b),float(c),float(dd)])
    pos[round(float(t)+8,1)]=np.array([float(x),float(y),float(z)])*gen_v9.PC
d=pos
def basis(q):
    w,x,y,z=q
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    return R[:,0],R[:,1],-R[:,2]
# mars2 obs: global tg, Mars marker pixel approx centroid-30x
obs=[(8,900,1072),(68,933,1346),(72,915,1659),(76,1382,1137),(79,2913,911)]
data=[]
for tg,px,py in obs:
    q=knots[round(tg-8,1)]; r,up,f=basis(q)
    focal=1080/math.tan(math.radians(22.5))
    dcam=np.array([(px-1920)/focal,(1080-py)/focal,1.0]); dcam/=np.linalg.norm(dcam)
    # direction in design frame coords: r*dcam0+up*dcam1+f*dcam2
    v=r*dcam[0]+up*dcam[1]+f*dcam[2]
    data.append((tg,d[float(tg)],v))
    print(tg,'pixel dir angle from aim',round(math.degrees(math.acos(dcam[2])),2))
def resid(rv):
    R=Rotation.from_rotvec(rv).as_matrix(); out=[]
    for tg,p,v in data:
        ship=H['earth']+R@(p-H['earth'])
        marsdir=(H['mars']-ship)/np.linalg.norm(H['mars']-ship)
        out.extend((R@v-marsdir)*5)
    return out
best=None
for trial in range(300):
    rng=np.random.default_rng(trial)
    sol=least_squares(resid,rng.normal(0,0.7,3))
    if best is None or sol.cost<best.cost: best=sol
sol=best; R=Rotation.from_rotvec(sol.x)
print('cost',sol.cost,'angle deg',math.degrees(np.linalg.norm(sol.x)),'axis',sol.x/np.linalg.norm(sol.x))
print('R=\n',np.round(R.as_matrix(),4))
for tg,p,v in data:
    ship=H['earth']+R.as_matrix()@(p-H['earth'])
    print(tg,'ship-Mars km',round(np.linalg.norm(H['mars']-ship)))
