"""Snes9x CORE ROM. Branch briefly to check badge layouts, then restore."""
from alley25 import c, core, fight, key, restore, run, save, start, v, w
from smoke import data
from pause_art import check_pause_art

def modes():
    orig=save()
    assert w(0x1f0dc)==0x8001 and w(0x184)==0x10e2
    key(8)
    run(46)
    assert w(0x1f0da) and w(0x194)==0x10e2
    assert w(0x302)==0xa200 and w(0x304)==0x2a
    check_pause_art()
    assert [w(0x176+4*i) for i in range(5)]==list(range(0x33e0,0x33ea,2))
    key(4)
    assert w(0x194)==0xe020
    key(8)
    run(53)
    assert not w(0x1f0da) and w(0x1f0dc)==0x8000
    key(4)
    assert w(0x1f0dc)==0x8002 and w(0x184)==0x1062
    run(3,0,4)
    run(4)
    assert w(0x1f0dc)==0x8003 and w(0x184)==0x1062 and w(0x18c)==0x10e2
    restore(orig)

def check():
    global compact_frames
    # A missed display may stop mid-draw. Inspect only lists the
    # engine has marked ready for OAM DMA.
    if not w(0xacc):
        return
    compact=bool(w(0x1f0dc)&0x8000)
    if compact:
        compact_frames+=1
        if compact_frames==250:
            modes()
        assert w(0x302)==0xaa00 and w(0x304)&0xff==0x0a
        assert w(0x184)==0x10e2 and w(0x186)==0x33ea and w(0x18a)==0x33eb
    for j in (0,1):
        base=0x1f40+j*10
        obj=w(base)
        if not w(base+4):
            continue
        # An inactive enemy must lose its timer before another
        # fighter of the same type can inherit the record.
        assert w(obj)&1,(j,hex(obj),w(base+4))
        o=0x174+12*j-(8 if compact else 0)
        if w(o)>>8!=34 or w(base+6)==65535 or w(0x1f54)&(5<<j):
            continue
        assert w(o+6)==0x3242-28*j and w(o+10)==0x3244-28*j
        job=0x1f080+6*j
        for dest,bank,ptr,length in [(0x400-j*0x200,0xaa,w(job),64),
                                      (0x500-j*0x200,0xaa,w(job)+64,64),
                                      (0x420-j*0x1c0,0xf0,w(job+2),128),
                                      (0x520-j*0x1c0,0xf1,w(job+4),128)]:
            src=(bank&127)*32768+(ptr&32767)
            assert c.string_at(v+dest*2,length)==data[src:src+length],(j,hex(dest))
        panels[j]+=1

compact_frames=0
panels=[0,0]
assert v and core.retro_get_memory_size(3)>=65536
start()
fight(check)
assert compact_frames>250 and min(panels)>100
print('PASS Alleyway HUD',compact_frames,panels)
