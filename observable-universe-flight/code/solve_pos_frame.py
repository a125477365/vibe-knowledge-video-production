import pickle, numpy as np, math, re, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
S,H=pickle.load(open('/tmp/single_emj_cache.pkl','rb')); d=dict(S)
src=open('se_v9x/probe_single_emj.se').read()
knot_re=re.compile(r'\(([\d.]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.e+]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+), 0\.0\)')
knots={round(float(t),1):np.array([float(a),float(b),float(c),float(dd)]) for t,x,y,z,a,b,c,dd in knot_re.findall(src)}
def basis(q):
    w,x,y,z=q
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    return R[:,0],R[:,1],-R[:,2]
obs=[(68,962.8,1345.7),(72,944.7,1658.6),(76,1412.4,1137.2),(79,2942.6,910.8)]
data=[]
for tg,px,py in obs:
    q=knots[round(tg-8,1)]; r,up,f=basis(q)
    focal=1080/math.tan(math.radians(22.5))
    dirv=f+((px-1920)/focal)*r+((1080-py)/focal)*up; dirv/=np.linalg.norm(dirv)
    data.append((tg,d[float(tg)],dirv,f))
    print(tg,'aim-label deg',round(math.degrees(math.acos(np.clip(np.dot(f,dirv),-1,1))),2))
def resid(x):
    R=Rotation.from_rotvec(x[:3]).as_matrix(); out=[]
    for i,(tg,p,dirv,f) in enumerate(data):
        ship=H['earth']+R@(p-H['earth'])
        vec=H['mars']-ship; s=np.exp(x[3+i])
        out.extend((vec/s-dirv)*10)
    return out
best=None
for trial in range(200):
    rng=np.random.default_rng(trial)
    x0=np.concatenate([rng.normal(0,1,3),np.log([9e7]*len(data))])
    sol=least_squares(resid,x0)
    if best is None or sol.cost<best.cost: best=sol
sol=best
R=Rotation.from_rotvec(sol.x[:3])
print('cost',sol.cost,'rotvec deg',np.degrees(sol.x[:3]),'angle',math.degrees(np.linalg.norm(sol.x[:3])))
print('R=\n',np.round(R.as_matrix(),4))
print('distances km',np.exp(sol.x[3:]))
# also try R = rotation about Y only, about X only, Z only
for ax in range(3):
    def r1(x,ax=ax):
        rv=np.zeros(3); rv[ax]=x[0]
        return resid(np.concatenate([rv,x[1:]]))
    s1=least_squares(r1,np.concatenate([[0.5],np.log([9e7]*len(data))]))
    print('axis',ax,'angle deg',math.degrees(s1.x[0]),'cost',s1.cost,'dist',np.exp(s1.x[1:]))
