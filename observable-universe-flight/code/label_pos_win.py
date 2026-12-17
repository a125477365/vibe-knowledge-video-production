import os, sys
import numpy as np
from PIL import Image
FR = r'<WORKDIR>\se_frames_flyby'
for n in [int(x) for x in sys.argv[1].split(',')]:
    p = os.path.join(FR, f'f{n:07d}.jpg')
    im = np.asarray(Image.open(p).convert('RGB')).astype(int)
    # waypoint green: G high, R/B lower
    mask = (im[:,:,1] > 120) & (im[:,:,1] - im[:,:,0] > 60) & (im[:,:,1] - im[:,:,2] > 40)
    ys, xs = np.where(mask)
    print('frame', n, 'green px', len(xs))
    if len(xs) == 0: continue
    # cluster by proximity grid 200px
    pts = list(zip(xs.tolist(), ys.tolist()))
    clusters = []
    for x, y in pts:
        placed = False
        for c in clusters:
            if abs(x - c[0]/c[2]) < 250 and abs(y - c[1]/c[2]) < 150:
                c[0] += x; c[1] += y; c[2] += 1; placed = True; break
        if not placed:
            clusters.append([x, y, 1])
    for c in sorted(clusters, key=lambda c: -c[2]):
        print('  cluster centroid', round(c[0]/c[2],1), round(c[1]/c[2],1), 'count', c[2])
