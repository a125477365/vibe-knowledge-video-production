import ctypes,time,os
u=ctypes.windll.user32
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception: pass
BASE=r'G:\muse\universe-vertical'
log=open(os.path.join(BASE,'se_menu_log.txt'),'a',encoding='utf-8')
def L(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a); log.write(s+'\n'); log.flush()
def wins():
    out=[]
    def cb(h,l):
        if u.IsWindowVisible(h):
            n=u.GetWindowTextLengthW(h); b=ctypes.create_unicode_buffer(n+1); u.GetWindowTextW(h,b,n+1)
            if b.value.strip(): out.append((h,b.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)(cb),0); return out
def se():
    tg=[h for h,t in wins() if t.startswith('SpaceEngine')]; return tg[0] if tg else None
def rect(h):
    class R(ctypes.Structure): _fields_=[('l',ctypes.c_long),('t',ctypes.c_long),('r',ctypes.c_long),('b',ctypes.c_long)]
    r=R(); u.GetWindowRect(h,ctypes.byref(r)); return (r.l,r.t,r.r,r.b)
def shot(name):
    from PIL import ImageGrab
    im=ImageGrab.grab().convert('RGB'); im.thumbnail((1200,1200)); im.save(os.path.join(BASE,name),quality=82); L('shot',name)
def click(x,y):
    u.SetCursorPos(int(x),int(y)); time.sleep(0.4); u.mouse_event(2,0,0,0,0); time.sleep(0.15); u.mouse_event(4,0,0,0,0); time.sleep(0.6); L('click',int(x),int(y))
for i in range(24):
    if se(): break
    time.sleep(5)
L('se',se(),rect(se()) if se() else None,wins())
time.sleep(45); shot('menu1.jpg')
h=se(); u.ShowWindow(h,9); u.SetForegroundWindow(h); u.BringWindowToTop(h); time.sleep(2); r=rect(h); L('rect1',r)
click(r[0]+(r[2]-r[0])*0.132,r[1]+(r[3]-r[1])*0.477); time.sleep(6); shot('menu2.jpg')
h=se(); u.SetForegroundWindow(h); time.sleep(1); r=rect(h); L('rect2',r)
click(r[0]+(r[2]-r[0])*0.132,r[1]+(r[3]-r[1])*0.419); time.sleep(25); shot('menu3_scene.jpg')
L('done',wins()); log.close()
