import ctypes,time,subprocess,os,re
u=ctypes.windll.user32
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception: u.SetProcessDPIAware()
BASE=r'G:\muse\universe-vertical'
log=open(os.path.join(BASE,'restart_chs_log.txt'),'w',encoding='utf-8')
def L(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a); log.write(s+'\n'); log.flush(); print(s,flush=True)
def wins():
    out=[]
    def cb(h,l):
        if u.IsWindowVisible(h):
            n=u.GetWindowTextLengthW(h); b=ctypes.create_unicode_buffer(n+1); u.GetWindowTextW(h,b,n+1)
            if b.value.strip(): out.append((h,b.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)(cb),0); return out
def se_win():
    tg=[h for h,t in wins() if t.startswith('SpaceEngine')]; return tg[0] if tg else None
def rect(h):
    class R(ctypes.Structure): _fields_=[('l',ctypes.c_long),('t',ctypes.c_long),('r',ctypes.c_long),('b',ctypes.c_long)]
    r=R(); u.GetWindowRect(h,ctypes.byref(r)); return (r.l,r.t,r.r,r.b)
def shot(name):
    from PIL import ImageGrab
    im=ImageGrab.grab().convert('RGB'); im.thumbnail((1200,1200)); im.save(os.path.join(BASE,name),quality=82); L('shot',name,im.size)
def click(x,y):
    u.SetCursorPos(int(x),int(y)); time.sleep(0.4); u.mouse_event(2,0,0,0,0); time.sleep(0.15); u.mouse_event(4,0,0,0,0); time.sleep(0.6); L('click',int(x),int(y))
L('wins before',wins())
subprocess.run(['taskkill','/IM','SpaceEngine.exe','/F'],capture_output=True); L('killed SE'); time.sleep(3)
cfg=os.path.expanduser(r'~\Documents\Cosmographic\SpaceEngine\config\main-user.cfg')
txt=open(cfg,encoding='utf-8',errors='ignore').read()
txt2=re.sub(r'(Language\s+)"[^"]+"',r'\1"chs"',txt)
txt2=re.sub(r'(RealTime\s+)true',r'\1false',txt2)
open(cfg,'w',encoding='utf-8').write(txt2)
for line in txt2.splitlines():
    if any(k in line for k in ['Language','RealTime ','VideoFrameRate']): L('cfg',line.strip())
subprocess.Popen(['cmd','/c','start','','steam://rungameid/314650//-planetarium/']); L('steam launch issued')
for i in range(36):
    time.sleep(5)
    if se_win(): L('SE window at',i*5,se_win(),rect(se_win())); break
else:
    L('NO SE WINDOW',wins()); shot('restart_chs_nose.jpg'); log.close(); raise SystemExit(2)
time.sleep(60); shot('restart_chs_menu.jpg'); L('wins',wins())
h=se_win(); u.ShowWindow(h,9); u.SetForegroundWindow(h); u.BringWindowToTop(h); time.sleep(2)
r=rect(h); L('rect menu',r)
# menu fractions from v4_driver restartfull
click(r[0]+(r[2]-r[0])*0.132, r[1]+(r[3]-r[1])*0.477); time.sleep(6); shot('restart_chs_submenu.jpg')
h=se_win(); u.SetForegroundWindow(h); time.sleep(1); r=rect(h); L('rect submenu',r)
click(r[0]+(r[2]-r[0])*0.132, r[1]+(r[3]-r[1])*0.419); time.sleep(25); shot('restart_chs_scene.jpg')
L('wins final',wins()); L('RESTART_DONE'); log.close()
