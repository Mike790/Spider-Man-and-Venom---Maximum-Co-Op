"""Controller-only regression via opening05.py CORE ROM 1 0 --alley06."""
from collections import Counter
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1

# Compare both tile rows with the stock pickup source referenced by
# each loaded cache entry. Skip displays awaiting the stock transfer.
v=core.retro_get_memory_data(3)
def audit():
    bad=[]
    for i in range(0,16,4):
        if not w(0x1a8e+i):continue
        k=w(0x1a90+i)
        t=0x460+i*8
        at=0x1895c+k*2
        src=0x48000+int.from_bytes(data[at:at+4],"little")
        b=c.string_at(v+2*t,64)+c.string_at(v+2*t+512,64)
        if b!=data[src:src+128]:bad.append(hex(t))
    return bad

def verify(play,baseline):
    assert v and core.retro_get_memory_size(3)>=65536
    errors=Counter()
    checked=0
    for t in range(10001):
        if t==3900:items=save()
        if t==(9800 if '--v07' in sys.argv else 9950):wall=save()
        run(1,play(p,t),play(q,t+4),'pickup' if t==8000 else None)
        if t>3000 and not w(0xaca)&8:
            errors.update(audit())
            checked+=1
        if not baseline:
            assert all(w(a)==0x8000 for a in range(0x1be0,0x1be8,2))
    print('Checked displays, pickup mismatches',checked,errors,flush=True)
    assert checked>6500 and w(0x1a9a) and w(0x1a96)
    restore(items)
    for i in range(80):run(1,384,256)
    web=audit()
    print('Mismatched slots after webs',web,flush=True)
    tops=[]
    for port in (0,1,2):
        restore(wall)
        if '--v07' in sys.argv:run(140,128,128)
        heights=[]
        for i in range(300):
            mask=17 if i<6 else 16
            shot=f'climb{port}-{i}' if i in (80,100,160,270) else None
            run(1,mask if port!=1 else 0,mask if port else 0,shot)
            heights.append((w(p+8),w(q+8)))
        for k in ((0,1) if port==2 else (port,)):
            ys=[pair[k] for pair in heights]
            assert ys[-1]==0x148
            peak=max(x-y for x,y in zip(ys[70:],ys[100:]))
            top=ys.index(0x148)
            print('Pads, actor, peak pixels/30 displays, top index',port,k,peak,top)
            tops.append(top)
    if not baseline:
        assert not errors and not web
        assert abs(tops[0]-tops[2])<4 and abs(tops[1]-tops[3])<4
    print('PASS', 'baseline capture' if baseline else 'pickup and wall checks')
