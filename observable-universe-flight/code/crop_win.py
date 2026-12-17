import sys
from PIL import Image
n=int(sys.argv[1]); x=int(sys.argv[2]); y=int(sys.argv[3]); r=int(sys.argv[4]) if len(sys.argv)>4 else 600
im=Image.open(rf'<WORKDIR>\se_frames_flyby\f{n:07d}.jpg')
box=(max(0,x-r),max(0,y-r),min(im.width,x+r),min(im.height,y+r))
c=im.crop(box); c=c.resize((c.width//2,c.height//2))
out=rf'<WORKDIR>\crop_{n}.jpg'; c.save(out,quality=88); print(out,c.size,box)
