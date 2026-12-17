import subprocess,base64,sys,time
def win(ps,timeout=120):
    enc=base64.b64encode(("$ProgressPreference='SilentlyContinue'; "+ps).encode('utf-16le')).decode()
    cmd=["ssh","-o","ProxyCommand=none","-o","StrictHostKeyChecking=no","-o","ConnectTimeout=15","-i","<SSH_KEY>","-p","2222","root@<HOST>",f"ssh -o StrictHostKeyChecking=no <USER>@<HOST> powershell -NoProfile -EncodedCommand {enc}"]
    for a in range(6):
        try:
            r=subprocess.run(cmd,capture_output=True,text=True,errors='replace',timeout=timeout); out=r.stdout+r.stderr
        except subprocess.TimeoutExpired: out='timeout'
        if 'timed out' not in out and 'Connection to' not in out: break
        time.sleep(10)
    return '\n'.join(l for l in out.splitlines() if 'CLIXML' not in l and '<Objs' not in l and 'Ignoring unknown' not in l and 'skipping hostkey' not in l).strip()
if __name__=='__main__': print(win(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 120))
