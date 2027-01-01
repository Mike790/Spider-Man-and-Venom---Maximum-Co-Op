"""Stage 8, Venom and CPU Spider-Man. CORE ROM [--shots] [--busy]."""
from alley06 import audit, c, core, p, q, ram, restore, run, save, sys, v, w

def actors():
    return [a for a in range(0xc23,0x161b,116) if w(a)&1]

def wr(a,x):
    c.c_uint16.from_address(ram+a).value=x

def key(k):
    run(3,k)
    run(3)

def start():
    run(220)
    key(8)
    run(60)
    for k in (128,32,32,128,16,16,2048,2048,2048,8):
        key(k)
    for i in range(1600):
        run(1,8 if i<330 and i%39==8 else 0)
        if w(0xa0)>=12 and w(p)&1:
            break
    assert w(0xa0e)==8 and w(0x1e24) and w(0x1e1e)==1

def drive(t):
    def xy(a):
        return w(a+6)+w(a+10),w(a+10)
    if w(0x1c56)==0x2e and 0x210<=w(0x4e)<=0x230 and t%600<55:
        return 129
    targets=[a for a in actors() if a>=0xc97 and w(a+4)>=0x8040 and 0<w(a+65)<0x8000]
    if not targets:
        if w(0x1c56)!=0x45:
            return 128
        if t<=6900:
            return 64
        return 160 if t%400<100 else 128
    x,y=xy(p)
    u,vv=min(map(xy,targets),key=lambda pt:abs(pt[0]-x)+2*abs(pt[1]-y))
    dx,dy=u-x,vv-y
    turn=bool(w(p)&0x4000)!=(dx<0)
    k=(64 if dx<0 else 128) if abs(dx)>45 or turn else 0
    if abs(dy)>6:
        k|=32 if dy>0 else 16
    if abs(dx)<53 and abs(dy)<16 and t%6<3:
        k|=2
    return k

def fight(check=None):
    frames=visible=0
    previous=None
    busy=False
    has_vram=v and core.retro_get_memory_size(3)>=65536
    for t in range(15500):
        if w(0xa10) or w(0xa0e)!=8:
            break
        shot=None
        if w(0x1c56)==0x73:
            # Keep the party alive and shorten only the early waves.
            for a in (p,q):
                if w(a+65)<28:
                    wr(a+65,48)
            bosses=[a for a in actors() if 0x80a4<=w(a+4)<=0x80c2]
            if 0x64<=w(0x1c5a)<0xaa:
                for a in bosses:
                    if 0<w(a+65)<0x8000:
                        wr(a+65,1)
            if w(0x1c5a)>=0xca and len(bosses)>=4:
                frames+=1
                if frames in (115,295,565):
                    shot='four'+str(frames)
            for a in actors():
                if w(a+4)==0x8016:
                    if not visible and previous and '--busy' in sys.argv:
                        check_busy(previous)
                        busy=True
                        previous=None
                    if not w(0xaca)&8:
                        visible+=1
                        tile=w(a+63)
                        assert tile in (0x46,0x48,0x4a,0x4c),hex(tile)
                        assert w(0x1a90+(tile-0x46)*2)==0x4aa
                        if has_vram:
                            assert not audit()
                        if visible in (24,125):
                            shot='heart'+str(visible)
            if not busy and not visible and '--busy' in sys.argv:
                previous=save(),drive(t)
        run(1,drive(t),0,shot if '--shots' in sys.argv else None)
        if check:
            check()
    print(t,frames,visible,'VRAM audit',bool(has_vram),hex(w(0xa10)))
    assert frames>100 and visible>50 and (w(0xa10)==0x4000 or w(0xa0e)!=8)
    assert busy or '--busy' not in sys.argv
    print('PASS Alleyway')

def check_busy(previous):
    normal=save()
    restore(previous[0])
    # Borrow the tile words of four surviving records for one display.
    owners=[a for a in actors() if w(a+4)!=0x80ae][:4]
    assert len(owners)==4
    for i,a in enumerate(owners):
        wr(a+63,0x46+i*2)
    # A quicker route can bypass an earlier pickup. Seed missing
    # cache records as well as their owners before testing exhaustion.
    for i in range(4):
        if not w(0x1a8e+4*i):
            wr(0x1a8e+4*i,0xffff)
            wr(0x1a90+4*i,0x4ac)
    cache=c.string_at(ram+0x1a8a,20)
    run(1,previous[1])
    assert all(a in actors() and w(a+63)==0x46+i*2 for i,a in enumerate(owners))
    assert c.string_at(ram+0x1a8a,20)==cache
    assert all(w(a+4)!=0x8016 for a in actors())
    t=w(0xa0)
    run(12)
    assert w(0xa0)>t
    restore(normal)

if __name__=='__main__':
    start()
    fight()
