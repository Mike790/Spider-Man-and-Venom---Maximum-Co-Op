"""Cold-boot two physical joypad ports via a stock Windows libretro core."""
import ctypes as c
from pathlib import Path
import sys, struct, hashlib

class Info(c.Structure):
    _fields_=[('path',c.c_char_p),('data',c.c_void_p),('size',c.c_size_t),('meta',c.c_char_p)]

P=c.c_void_p
U=c.c_uint
I=c.c_int
B=c.c_bool
core=c.CDLL(str(Path(sys.argv[1]).resolve()))
rom=Path(sys.argv[2]).resolve()
fmt=0
buttons=[0,0]
last=None
@c.CFUNCTYPE(B,U,P)
def env(cmd,data):
    global fmt
    if cmd==15 and '--reference-sprites' in sys.argv:
        item=c.cast(data,c.POINTER(c.c_char_p))
        if item[0]==b'snes9x_reduce_sprite_flicker':
            item[1]=b'enabled'
            return True
    if cmd==10:
        fmt=U.from_address(data).value
        return True
    if cmd==3:
        B.from_address(data).value=True
        return True
    if cmd in (9,31):
        c.cast(data,c.POINTER(c.c_char_p))[0]=folder
        return True
    if cmd==17:
        B.from_address(data).value=False
        return True
    return False
@c.CFUNCTYPE(None,P,U,U,c.c_size_t)
def video(data,w,h,pitch):
    global last
    if data and capture:
        last=(w,h,pitch,c.string_at(data,pitch*h))
@c.CFUNCTYPE(None)
def poll():pass
@c.CFUNCTYPE(c.c_int16,U,U,U,U)
def state(port,dev,index,button):
    if port>=2 or dev!=1:return 0
    if button==256:return buttons[port]
    return (buttons[port]>>button)&1
@c.CFUNCTYPE(c.c_size_t,P,c.c_size_t)
def batch(p,n):return n
@c.CFUNCTYPE(None,c.c_int16,c.c_int16)
def audio(l,r):pass

def image(name):
    if not last:return
    from PIL import Image
    w,h,pitch,b=last
    mode=['BGR;15','BGRX','BGR;16'][fmt]
    im=Image.frombytes('RGB',(w,h),b,'raw',mode,pitch)
    im.save(name+'.png')
folder=str(Path.cwd()).encode()
core.retro_set_environment(env)
# Mesen-S creates its video and input callback targets during init.
core.retro_init()
for kind,fn in zip(('video_refresh','audio_sample','audio_sample_batch','input_poll','input_state'),(video,audio,batch,poll,state)):
    getattr(core,'retro_set_'+kind)(fn)
data=rom.read_bytes()
info=Info(str(rom).encode(),c.cast(c.c_char_p(data),P),len(data),None)
core.retro_load_game.restype=B
if not core.retro_load_game(c.byref(info)):raise RuntimeError('core rejected ROM')
for i in (0,1):core.retro_set_controller_port_device(i,1)
core.retro_get_memory_data.restype=P
capture=False
core.retro_run()

ram=core.retro_get_memory_data(2)

def word(a):return c.c_uint16.from_address(ram+a).value
def run(n=1,p=0,q=0,snap=None):
    global capture
    buttons[:]=[p,q]
    for i in range(n):
        capture=bool(snap) and i==n-1
        core.retro_run()
    if snap:image(snap)
def status(i):
    print(i,*(f'{word(a):04x}' for a in [0x1e12,0x1e14,0x1e16,0x1e24,0xa0e,0xa0,0xb41,0x1e46,0xb60,0x1e65]),flush=True)
def start(players,hero,mode,shots=False,cpu=False):
    # Allow the logos to finish, then press Start in the intro.
    run(1510)
    run(4,8)
    run(60,snap='setup' if shots else None)
    for key,yes in [(2,cpu),(16,players==1),(128,hero),(512,mode)]:
        if yes:
            run(3,key)
            run(3)
    run(3,8)
    run(15)
    if ram:
        assert [word(a) for a in (0x1e12,0x1e14,0x1e16,0x1e1a)]==[0xc0de,players-1,hero*2,mode]
    for i in range(400):
        run(1,8 if i%24==5 else 0)
    run(435,snap='arrival' if shots else None)

def check(players,hero,mode):
    start(players,hero,mode,True)
    if ram:
        status(0)
        assert word(0xa0e)==2 and word(0x1e24)==players-1
        assert word(0x9a8)==2*hero and word(0xb60)==0x28
        assert word(0xb3f)==0x2000+2*hero
        if players==2:
            assert word(0x1e44)==0x2002-2*hero and word(0x1e65)==0x28
        u,v=word(0xb41),word(0x1e46)
    if players==2:
        # P2 defaults to CPU. Switch to manual for the opposed-input checks.
        run(2,0,4)
        run(2)
        if ram:
            assert not word(0x1e1e)
            u,v=word(0xb41),word(0x1e46)
    run(14,128,64,'opposed')
    if ram:
        assert word(0xb41)>u
        assert word(0x1e46)<v if players==2 else word(0x1e46)==v
    run(6)
    run(8,1,2,'jump-hit')
    if ram:
        status(28)
        assert word(0xb60)==0x50
        if players==2:assert word(0x1e65)==0x68
    run(50)
    run(85,128,128)
    for k in range(10):
        run(2,2,0)
        run(2,0,2)
        run(10)
    run(1,snap='combat')
    if ram:
        status(304)
        assert word(0xd0b)&1 or word(0xd7f)&1
    print('PASS' if ram else 'Video captured, inspect PNGs',players,hero,mode,hashlib.sha256(data).hexdigest())

if __name__=='__main__':
    try:check(*([int(x) for x in sys.argv[3:]] or [2,0,0]))
    finally:
        core.retro_unload_game()
        core.retro_deinit()
