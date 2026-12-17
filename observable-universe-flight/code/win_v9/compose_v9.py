import json, subprocess, os
# Run on Windows. Segment mp4s encoded [-0.5, T+0.5]. Dissolve boundaries
# (dissolve_next_s=1.0) xfade 1s centred on the design boundary so total
# duration stays sum(T)=867.285s and HUD timeline stays in sync.
# Hard cuts elsewhere. Group dissolve chains, concat stream-copy.
D = r'<WORKDIR>\fullv9'
mf = json.load(open(r'<WORKDIR>\manifest_v9.json', encoding='utf-8'))['units']
ENC = ['-c:v', 'h264_nvenc', '-preset', 'medium', '-b:v', '35M', '-maxrate', '45M',
       '-bufsize', '90M', '-pix_fmt', 'yuv420p', '-r', '24']

def run(cmd):
    print('RUN', cmd[-1], flush=True); subprocess.check_call(cmd)

def trim_range(i):
    m = mf[i]; T = m['duration']
    prev_diss = mf[i-1]['dissolve_next_s'] if i > 0 else 0
    start = 0.0 if prev_diss else 0.5
    end = 0.5 + T + (0.5 if m['dissolve_next_s'] else 0.0)
    return start, end

groups = []; cur = [0]
for i in range(1, len(mf)):
    if mf[i-1]['dissolve_next_s']:
        cur.append(i)
    else:
        groups.append(cur); cur = [i]
groups.append(cur)
print('groups', [[mf[i]['key'] for i in g] for g in groups], flush=True)
pieces = []
for gi, g in enumerate(groups):
    out = os.path.join(D, f'piece_{gi:02d}.mp4'); pieces.append(out)
    if len(g) == 1:
        i = g[0]; s, e = trim_range(i)
        run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(D, mf[i]['key'] + '.mp4'),
             '-vf', f'trim=start={s}:end={e},setpts=PTS-STARTPTS,fps=24,settb=AVTB,format=yuv420p',
             *ENC, out])
    else:
        inputs = []; filters = []
        for j, i in enumerate(g):
            inputs += ['-i', os.path.join(D, mf[i]['key'] + '.mp4')]
            s, e = trim_range(i)
            filters.append(f'[{j}:v]trim=start={s}:end={e},setpts=PTS-STARTPTS,fps=24,settb=AVTB,format=yuv420p[v{j}]')
        cur = 'v0'; cur_dur = mf[g[0]]['duration'] + 0.5
        for j in range(1, len(g)):
            i = g[j]; T = mf[i]['duration']
            diss = mf[g[j-1]]['dissolve_next_s']
            ext = 0.5 + (0.5 if mf[i]['dissolve_next_s'] else 0)
            filters.append(f'[{cur}][v{j}]xfade=transition=fade:duration={diss}:offset={cur_dur-diss},settb=AVTB[x{j}]')
            cur_dur = cur_dur + T + ext - diss; cur = f'x{j}'
        print('group', gi, 'dur', cur_dur, flush=True)
        run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(filters),
             '-map', f'[{cur}]', *ENC, out])
lst = os.path.join(D, 'concat_v9.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in pieces))
master = os.path.join(D, 'observable_universe_flight_v9_4k.mp4')
run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
     '-c', 'copy', '-movflags', '+faststart', master])
prev = os.path.join(D, 'observable_universe_flight_v9_preview720p_nohud.mp4')
run(['ffmpeg', '-y', '-v', 'error', '-i', master, '-vf', 'scale=1280:720',
     '-c:v', 'h264_nvenc', '-preset', 'medium', '-b:v', '2500k', '-maxrate', '3500k',
     '-bufsize', '7M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', prev])
for f in (master, prev):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=width,height,r_frame_rate,nb_frames', '-show_entries', 'format=duration,size',
        '-of', 'default=noprint_wrappers=1', f], text=True)
    print(f); print(out)
print('COMPOSE_V9_DONE')
