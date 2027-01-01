"""Cold boot and select every entry. Only the bonus clear test writes RAM."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1


ids = (*range(2,0x24,2),0x26,0x2c,0x2a,*range(0x30,0x42,2))
case=int(sys.argv[3])  # custom solo, default duo, original, custom duo
def key(k):
    run(3,k)
    run(3)
run(215)
run(4,8)
run(60)
assert w(0x1e1e)==1 and w(0x1e2c)==0
if case==0:
    key(16)
    key(128)
if case==3:
    for k in (128,512,32,32,128,32):key(k)
    assert w(0x1e1e)==4
    key(8)
    assert w(0x1e1e)==1
# Wrap both directions on the Level row, including Select navigation.
key(16)
if case!=0:key(16)
assert w(0x1e1e)==4
key(64)
assert w(0x1e2c)==56
key(128)
assert w(0x1e2c)==0
key(4)
assert w(0x1e1e)==0
if case>0:key(32)
if case==2:key(32)
key(1024)
assert w(0x1e2c)==56
for index,stage in enumerate(ids):
    key(2048)
    assert w(0x1e2c)==index*2
    menu=save()
    key(8)
    assert w(0xa0e)==stage
    for frame in range(1800):
        run(1,8 if frame<360 and frame%39==8 else 0)
        if w(0xa0)>=12 and w(p)&1:break
    run(35)
    duo=w(0x1e24)
    print(case,f'{stage:02x}',frame,hex(w(p+4)),duo,w(0x1f3a),w(0x990),w(0x1e1e),w(0x1e38),flush=True)
    assert frame<1799 and w(0xa0e)==stage and w(p)&1
    assert w(0x1e1e)==(case in (1,3)) and w(0x1e38)==(case==3)
    assert w(0x1e1a)==(case==3) and w(0x1e16)==2*(case in (0,3))
    if stage!=12:
        assert bool(duo or w(0x1f3a))==(case in (1,3))
    if '--hud' in sys.argv and case in (1,3) and stage!=12:
        # Wait through the long scripted HQ and finale entrances.
        v=core.retro_get_memory_data(3)
        assert v, 'Use Snes9x for video memory checks'
        def pair(t):return c.string_at(v+t*32,64)
        checked=0
        for j in range(600):
            run(5)
            if not w(0x1e24) or w(0x1e26) or w(0x1f2e) or w(0x1f0d6):
                continue
            if w(0xaca)&8192 or w(0xfc)!=0x1020:
                continue
            assert pair(0x1ea)==data[0x37d240:0x37d280]
            assert pair(0x1fa)==data[0x37d280:0x37d2c0]
            for player,base in enumerate((0,4)):
                face=0x1522b2+128*(player^(case==3))
                assert pair(base)+pair(base+16)==data[face:face+128],(stage,j,player)
                assert w(0x132+56*player) in (0x33fa,0x33fb)
            assert w(0x18e)==0x33ea
            checked+=1
            if checked==40:break
        assert checked==40,(stage,checked)
    if stage>=0x36:
        assert w(0x1f32)
        # Simulate the completed encounter. Leave the real exit code in charge.
        c.c_uint16.from_address(ram+0xa10).value=0x4000
        dest=(0x1c,0x12,6,0x26,0x2c,0x26)[index-23]
        if case==3 and stage in (0x3c,0x40):dest=stage^0x7c
        for tick in range(3200):
            run(1,8 if tick%40==8 and w(0xa10) else 0)
            if w(0xa0e)==dest and not w(0xa10) and w(0xa0)>=12 and w(p)&1:break
        print('exit',hex(stage),hex(w(0xa0e)),tick,flush=True)
        assert tick<3199 and w(0xa0e)==dest
    restore(menu)
print('PASS',case,len(ids),'entries and six assisted exits')
