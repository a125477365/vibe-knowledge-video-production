import subprocess, sys, time, json, math
SSH=["ssh","-o","ProxyCommand=none","-o","StrictHostKeyChecking=no","-o","ConnectTimeout=15",
     "-i","<SSH_KEY>","-p","2222","root@<HOST>"]
def win(ps):
    cmd=SSH+[f'ssh <USER>@<HOST> "powershell -NoProfile -Command \\"{ps}\\""']
    r=subprocess.run(cmd,capture_output=True,text=True,errors='replace',timeout=600)
    return (r.stdout+r.stderr).strip()
def log(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
MF={m['key']:m for m in json.load(open('manifest_v8.json'))}
for key in sys.argv[1].split(','):
    m=MF[key]; T=m['duration']; durF=round(T*24); recF=math.ceil(m['record_dur']*24); need=192+recF+48
    window=int((m['record_dur']+16)*7+180)
    log('SEG_START',key,'T',T,'need',need)
    out=win(f"New-Item -ItemType Directory -Force D:\\\\workdir\\\\se_frames_flyby | Out-Null; "
            f"Get-ChildItem D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
            f"[IO.File]::WriteAllText('D:\\\\workdir\\\\ell_v8_mode.txt','record:v8_{key}.se:{need}:{window}'); "
            f"Start-ScheduledTask MuseEllV8; Write-Output ELL_STARTED")
    log(out[-200:])
    t0=time.time(); last=-1; stall_since=time.time(); fc=-1
    while time.time()-t0<1200:
        time.sleep(30)
        out=win("(Get-ChildItem D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg -ErrorAction SilentlyContinue).Count")
        try: fc=int(out.split()[-1])
        except Exception: fc=-1
        log(key,'frames',fc,'elapsed',int(time.time()-t0))
        if fc>=need: break
        if fc!=last and fc>=0: last=fc; stall_since=time.time()
        elif time.time()-stall_since>240:
            log(key,'STALL',fc); break
    else:
        log(key,'TIMEOUT'); continue
    time.sleep(12)
    out=win(f"New-Item -ItemType Directory -Force D:\\\\workdir\\\\fullv8\\\\{key} | Out-Null; "
            f"Get-ChildItem D:\\\\workdir\\\\fullv8\\\\{key}\\\\f*.jpg -ErrorAction SilentlyContinue | Remove-Item -Force; "
            f"Move-Item D:\\\\workdir\\\\se_frames_flyby\\\\f*.jpg D:\\\\workdir\\\\fullv8\\\\{key} -Force; "
            f"(Get-ChildItem D:\\\\workdir\\\\fullv8\\\\{key}\\\\f*.jpg).Count")
    log(key,'moved',out[-200:])
    # encode [-0.25, T+0.25] for dissolve headroom
    out=win(f"ffmpeg -y -v error -framerate 24 -start_number 186 -i D:\\\\workdir\\\\fullv8\\\\{key}\\\\f%07d.jpg "
            f"-frames:v {durF+12} -vf scale=3840:2160 -c:v h264_nvenc -preset medium -b:v 35M -maxrate 45M "
            f"-bufsize 90M -pix_fmt yuv420p -r 24 D:\\\\workdir\\\\fullv8\\\\{key}.mp4; "
            f"ffprobe -v error -show_entries format=duration -of csv=p=0 D:\\\\workdir\\\\fullv8\\\\{key}.mp4; "
            f"E:\\\\miniconda3\\\\python.exe D:\\\\workdir\\\\qc_v8.py {key} D:\\\\workdir\\\\fullv8\\\\{key} 192 {durF}; "
            f"(Get-Item D:\\\\workdir\\\\fullv8\\\\{key}.mp4).Length")
    log(key,'encode',out[-500:]); log('SEG_DONE',key)
log('DRIVE_DONE')
