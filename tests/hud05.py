from smoke import *
w=word
p,q=0xb3b,0x1e40

hero=int(sys.argv[3])
start(2,hero,0)
def score(at):return sum(w(at+2*k)*10**k for k in range(6))
def check():
    return [score(0x978),score(0x1f026)]
assert check()==[0,0]
run(85,128,128)
for i in range(180):
    run(1,0,2 if i%6<3 else 0)
    if w(0x1f4e) and check()[1]:break
print('P2 alone',i,check(),hex(w(0x1f4a)),w(0x1f44),w(0x1f4e))
assert check()==[0,10] and w(0x1f44)==0 and w(0x1f4e)
run(8,128,0,'solo-hit'+str(hero))
run(22,128,0)
for i in range(180):
    run(1,2 if i%6<3 else 0,0)
    if w(0x1f44) and check()[0]:break
print('P1 follows',i,check(),hex(w(0x1f40)),w(0x1f44),w(0x1f4e))
run(8,0,0,'same-hit'+str(hero))

# P2's first blow used to score again six updates later on the same pose.
assert check()==[10,10] and w(0x1f40)==w(0x1f4a)==0xd7f
assert w(0x1f44) and w(0x1f4e)
assert w(0x174)==0x2220 and w(0x180)==0x22a0
assert w(0x1f46)==w(0x1f50)==w(0xd7f+65)
assert w(0x1f54)==0
for base,at in ((0x978,0xfc),(0x1f026,0x134)):
    for i in range(6):
        digit=w(base+2*i)
        assert w(at+10+4*(5-i))==0x3206+digit+(11 if digit>=5 else 0)
print("Per-port score digits and shared health passed",hero)
