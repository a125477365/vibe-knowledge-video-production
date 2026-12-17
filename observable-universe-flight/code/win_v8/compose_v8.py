import json, subprocess, os, sys
# Run on Windows. Segments encoded [-0.25, T+0.25]. Build master with
# 0.5s xfade at dissolve boundaries, hard cuts elsewhere, total 907s.
D=r'<WORKDIR>\fullv8'
mf=json.load(open(r'<WORKDIR>\manifest_v8.json',encoding='utf-8'))
def run(cmd):
    print(' '.join(cmd),flush=True); subprocess.check_call(cmd)
# trim each to exact T (offset 0.25) for hard-cut concat pieces, but for
# dissolve boundaries keep headroom and xfade pairs sequentially via filter.
# Simpler robust approach: single ffmpeg filtergraph over all 22 inputs,
# each trimmed to [0.25, 0.25+T] except dissolve-adjacent extended, then
# xfade chain. xfade requires same fps/size/format - all NVENC 4K24.
inputs=[]; filters=[]; labels=[]
for i,m in enumerate(mf):
    inputs += ['-i', os.path.join(D,m['key']+'.mp4')]
    T=m['duration']
    prev_diss = mf[i-1]['dissolve_next_s'] if i>0 else 0
    next_diss = m['dissolve_next_s']
    start = 0.0 if prev_diss else 0.25
    end = 0.25+T+(0.25 if next_diss else 0.0)
    filters.append(f"[{i}:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,fps=24,settb=AVTB,format=yuv420p[v{i}]")
    labels.append(f"v{i}")
cur=labels[0]; cur_dur=mf[0]['duration']+(0.25 if mf[0]['dissolve_next_s'] else 0)
for i in range(1,len(mf)):
    diss=mf[i-1]['dissolve_next_s']
    T=mf[i]['duration']; ext=(0.25 if mf[i]['dissolve_next_s'] else 0)+(0.25 if diss else 0)
    if diss:
        offset=cur_dur-0.5
        filters.append(f"[{cur}][v{i}]xfade=transition=fade:duration=0.5:offset={offset},settb=AVTB[x{i}]")
        cur_dur=cur_dur+T+ext-0.5
    else:
        filters.append(f"[{cur}][v{i}]concat=n=2:v=1:a=0,settb=AVTB[x{i}]")
        cur_dur=cur_dur+T+ext
    cur=f"x{i}"
print('expected dur',cur_dur)
master=os.path.join(D,'observable_universe_flight_v8_4k.mp4')
run(['ffmpeg','-y','-v','error',*inputs,'-filter_complex',';'.join(filters),
     '-map',f'[{cur}]','-c:v','h264_nvenc','-preset','medium','-b:v','35M','-maxrate','45M',
     '-bufsize','90M','-pix_fmt','yuv420p','-r','24','-movflags','+faststart',master])
prev=os.path.join(D,'observable_universe_flight_v8_preview720p_nohud.mp4')
run(['ffmpeg','-y','-v','error','-i',master,'-vf','scale=1280:720','-c:v','h264_nvenc',
     '-preset','medium','-b:v','2500k','-maxrate','3500k','-bufsize','7M','-pix_fmt','yuv420p',
     '-movflags','+faststart',prev])
for f in (master,prev):
    out=subprocess.check_output(['ffprobe','-v','error','-show_entries',
      'stream=width,height,r_frame_rate,nb_frames','-show_entries','format=duration,size',
      '-of','default=noprint_wrappers=1',f],text=True)
    print(f); print(out)
print('COMPOSE_V8_DONE')
