"""Compare native and duo cap tiles and check the built meter tables. Snes9x CORE ROM."""
from smoke import c, core, data, run, word

def key(k):
    run(3, k)
    run(3)

def play():
    key(8)
    for i in range(940):
        run(1, 8 if i<350 and i%47==4 else 0)
    assert word(0xa0e)==2 and word(0xa0)>40

def tile(t):
    return c.string_at(core.retro_get_memory_data(3)+t*32,32)

run(220)
key(8)
run(60)
key(16)
play()
assert not word(0x1e24)
caps = tile(3), tile(0x13)
assert caps[0]!=caps[1]
key(8)
run(48)
key(3074)
run(170)
play()
assert word(0x1e24)
for mask in (1,0,1):
    assert word(0x1e1e)==mask
    assert (tile(0x1fa),tile(0x1fb))==caps
    for o in (0xfc,0x134):
        assert word(o+54) in (0x33fa,0x33fb)
    run(3,0,4)
    run(12)
print('PASS native cap tiles on both sides through CPU toggles')

def pc(a):
    return (a>>16&127)*32768+(a&32767)

def u(a):
    return int.from_bytes(data[pc(a):pc(a)+2],'little')

count = 0
for kind in range(0x34,0x16c,2):
    offset = u(0xf0e174+kind)
    if not offset:
        continue
    threshold = u(0x830000+u(0x84c928+kind))
    for hp in range(81):
        addr = pc(0xf10000+u(0xf18000+offset+hp*2))
        # Decode the leftmost pixel on the bottom line of each variant.
        color = sum(((data[addr+i]>>7)&1)<<b for b,i in enumerate((14,15,30,31)))
        assert color==(9 if hp>=threshold else 7 if hp else 1), (kind,hp,color)
        count += 1
print('PASS enemy meter entries',count)
