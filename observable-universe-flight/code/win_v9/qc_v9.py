import sys, os
import numpy as np
from PIL import Image
# args: label dir start_frame frames
label, DIR, start, frames = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
def path(i): return os.path.join(DIR, f'f{i:07d}.jpg')
def small(i):
    return np.asarray(Image.open(path(i)).convert('L').resize((320,180)), dtype=float)
# contact sheet: 18 frames evenly
idx = [start + int(k*(frames-1)/17) for k in range(18)]
cols, rows = 6, 3
sheet = Image.new('RGB', (cols*320, rows*180))
for j, i in enumerate(idx):
    if os.path.exists(path(i)):
        im = Image.open(path(i)).convert('RGB'); im.thumbnail((320,180))
        sheet.paste(im, ((j%cols)*320, (j//cols)*180))
sheet.save(rf'<WORKDIR>\fullv9\qc_{label}.jpg', quality=72)
# motion diff every 12 frames (0.5s)
prev, per = None, []
for i in range(start, start+frames, 12):
    if not os.path.exists(path(i)): continue
    im = small(i)
    if prev is not None: per.append(float(np.mean(np.abs(im-prev))))
    prev = im
per = np.array(per)
print(label, 'diff0.5s mean', round(float(per.mean()),3), 'min', round(float(per.min()),3),
      'p5', round(float(np.percentile(per,5)),3),
      'near_static_frac', round(float((per<0.05).mean()),3),
      'max', round(float(per.max()),3))
