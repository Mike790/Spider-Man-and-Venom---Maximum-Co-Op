"""Compile the setup screen to SNES BG1 tile data and maps. No runtime dependencies."""
from pathlib import Path
from struct import pack, unpack_from

# 5 x 7, row-major, most significant pixel on the left.
GLYPHS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ12-: .", [
[14,17,17,31,17,17,17],[30,17,17,30,17,17,30],[15,16,16,16,16,16,15],
[30,17,17,17,17,17,30],[31,16,16,30,16,16,31],[31,16,16,30,16,16,16],
[15,16,16,23,17,17,15],[17,17,17,31,17,17,17],[31,4,4,4,4,4,31],
[7,2,2,2,2,18,12],[17,18,20,24,20,18,17],[16,16,16,16,16,16,31],
[17,27,21,21,17,17,17],[17,25,25,21,19,19,17],[14,17,17,17,17,17,14],
[30,17,17,30,16,16,16],[14,17,17,17,21,18,13],[30,17,17,30,20,18,17],
[15,16,16,14,1,1,30],[31,4,4,4,4,4,4],[17,17,17,17,17,17,14],
[17,17,17,17,17,10,4],[17,17,17,21,21,27,17],[17,17,10,4,10,17,17],
[17,17,10,4,4,4,4],[31,1,2,4,8,16,31],
[4,12,4,4,4,4,14],[14,17,1,2,4,8,31],[0,0,0,31,0,0,0],
[0,4,4,0,4,4,0],[0]*7,[0,0,0,0,0,6,6]]))

GLYPHS.update(dict(zip("09odbyerhin", [
[14,17,19,21,25,17,14],[14,17,17,15,1,1,14],
[0,0,14,17,17,17,14],[1,1,15,17,17,17,15],
[16,16,30,17,17,17,30],[0,0,17,17,15,1,14],
[0,0,14,17,31,16,14],[0,0,22,25,16,16,16],
[16,16,30,17,17,17,17],[4,0,12,4,4,4,14],
[0,0,30,17,17,17,17]])))

# Only playable stages, the two scripted campaign sequences and
# the six bonus rooms. Skip the interstitial aliases 24, 28 and 2E.
LEVELS = [
    (0x02, "NEW YORK STREET"), (0x04, "CLIMB"), (0x06, "ROOFTOP"),
    (0x08, "ALLEYWAY"), (0x0a, "THE HALL"), (0x0c, "CHASE"),
    (0x0e, "TIMES SQUARE"), (0x10, "SAN FRANCISCO"), (0x12, "CENTRAL PARK"),
    (0x14, "NEW YORK STREET 2"), (0x16, "THE DEEP"), (0x18, "FANTASTIC 4 HQ"),
    (0x1a, "FANTASTIC 4 LAB"), (0x1c, "ROOFTOP 2"), (0x1e, "PROSPECT PARK"),
    (0x20, "PROSPECT PARK 2"), (0x22, "POLICE STATION"), (0x26, "MANHATTAN ROOFTOP"),
    (0x2c, "MANHATTAN STREET 1"), (0x2a, "STATUE OF LIBERTY"),
    (0x30, "MANHATTAN STREET 2"), (0x32, "THE END..."), (0x34, "RUINED BOYS HOME"),
    (0x36, "BONUS 1"), (0x38, "BONUS 2"), (0x3a, "BONUS 3"),
    (0x3c, "BONUS 4"), (0x3e, "BONUS 5"), (0x40, "BONUS 6"),
]
GLYPHS.update(dict(zip("3456<>", [
    [30,1,1,14,1,1,30], [2,6,10,18,31,2,2],
    [31,16,16,30,1,1,30], [14,16,16,30,17,17,14],
    [0,2,4,8,4,2,0], [0,8,4,2,4,8,0]])))

GLYPHS["8"] = [14,17,17,14,17,17,14]

def layout(cursor, hero, mode, unlimited):
    img = [bytearray(256) for _ in range(224)]
    def bar(x,y,w,h,c):
        for j in range(y,y+h):
            img[j][x:x+w] = bytes([c])*w
    def text(s,y,c,sx=1,sy=1,bold=0,slant=0,x=128):
        start=x-((6*len(s)-1)*sx+bold+slant)//2
        for i,ch in enumerate(s):
            for r,bits in enumerate(GLYPHS[ch]):
                for k in range(5):
                    if bits & (16>>k):
                        for j in range(sy):
                            xx=start+(i*6+k)*sx+(7*sy-r*sy-j)*slant//(7*sy)
                            bar(xx,y+r*sy+j,sx+bold,1,c if type(c)==int else c[r])
    # Fixed title and credits. The lower half redraws independently.
    for j in range(80):
        bar(0,j,256,1,1)
        if j%2==0:
            for i in range(j%4,256,4):bar(i,j,1,1,2)
    text("SPIDER-MAN AND VENOM",8,9,slant=2)
    text("MAXIMUM",22,3,5,4,2,8)
    text("MAXIMUM",19,[8,7,7,6,6,5,5],5,4,2,8)
    text("CO-OP",54,3,4,3,2,6)
    text("CO-OP",51,[9,9,8,8,7,7,7],4,3,2,6)
    bar(0,79,256,1,4)
    for i,label in enumerate(("1 PLAYER","2 PLAYERS","1P ORIGINAL")):
        y=99+15*i
        if cursor==i:
            # Allow four clear pixels between the slanted label and each arrow.
            span=max(63,6*len(label)+6)
            for a in range(13):
                bar(130-span-9-a//3,y-3+a,2*(span+9),1,4 if a<11 else 3)
            text(">",y,8,x=128-span)
            text("<",y,8,x=128+span)
        text(label,y,8 if cursor==i else 9,2,1,0,2)
    # Show only the controls that apply to the highlighted choice.
    bar(16,144,224,48,1)
    bar(16,144,224,1,2)
    bar(16,191,224,1,2)
    if cursor<2:
        text("P1",150,10,x=33)
        text("< "+("VENOM" if hero else "SPIDER-MAN")+" >",150,8,x=91)
        text("X",150,8,x=157)
        text("ALL STAGES" if mode else "STANDARD",150,9,x=200)
    elif cursor==2:
        text("HERO FOLLOWS THE STORY",150,10)
    elif cursor==3:
        text("LEFT RIGHT  CHANGE LIVES",150,10)
    else:
        text("LEFT RIGHT  CHANGE LEVEL",150,10)
    if cursor==3:bar(16,161,224,13,4)
    text("LIVES",164,8 if cursor==3 else 10,x=40)
    lives="UNLIMITED" if unlimited else "LIMITED"
    text(lives,164,8 if cursor==3 else 9,x=152)
    if cursor==3:
        text("<",164,8,x=79)
        text(">",164,8,x=228)
    if cursor==4:bar(16,174,224,12,4)
    text(("START  PLAY","START  PLAY    P2 CPU ON","START  PLAY","START  TOGGLE","START  CONFIRM")[cursor],198,9)
    text("V0.26",198,10,x=222)
    # Compact mixed-case credit below the controls, with space for the y descender.
    credit = "Mod by XeroShinobi"
    tiny = {
        "M":(17,27,21,17,17), "o":(0,2,5,5,2), "d":(1,1,3,5,3),
        " ":(0,)*5, "b":(4,4,6,5,6), "y":(0,5,5,3,1,6),
        "X":(5,5,2,5,5), "e":(0,2,5,6,3), "r":(0,3,4,4,4),
        "S":(3,4,2,1,6), "h":(4,4,6,5,5), "i":(2,0,2,2,2),
        "n":(0,6,5,5,5),
    }
    widths = [5 if ch=="M" else 3 for ch in credit]
    x = (257-sum(widths)-len(credit))//2
    for ch,width in zip(credit,widths):
        for row,bits in enumerate(tiny[ch]):
            for col in range(width):
                if bits & (1 << (width-1-col)):
                    img[211+row][x+col] = 11
        x += width+1
    return img

def compile_menu(base, dest):
    tiles = {}
    maps = bytearray()
    for k in range(34):
        index=k
        screen=(layout(4,0,0,k-32) if k>=32 else
                layout(index%4,(index>>2)&1,(index>>3)&1,index>>4))
        for y in range(96 if k else 0,224,8):
            for x in range(0,256,8):
                tile=bytes(sum(((row[x+i]>>bit)&1)<<(7-i) for i in range(8))
                           for pair in (0,2) for row in screen[y:y+8] for bit in (pair,pair+1))
                maps.extend(pack('<H',tiles.setdefault(tile,len(tiles))))
    (dest/'header.bin').write_bytes(maps[:768])
    del maps[:768]
    assert len(maps)==34*1024
    (dest/'levelmaps.bin').write_bytes(maps[32768:])
    del maps[32768:]
    # Independent 32-cell row saves a full set of menu maps per level.
    rows=bytearray()
    for _,name in LEVELS:
        label=name.center(18)
        assert len(label)==18
        for focus in (False,True):
            for col,ch in enumerate("   LEVEL "+("<" if focus else " ")+label+(">" if focus else " ")+"   "):
                bg=(4 if focus else 1) if 2<=col<30 else 0
                fg=8 if focus else (10 if col<8 else 9)
                tile=bytes(sum((((fg if bits&(0x40>>x) else bg)>>bit)&1)<<(7-x)
                               for x in range(8))
                           for plane in (0,2) for bits in GLYPHS[ch]+[0]
                           for bit in (plane,plane+1))
                rows.extend(pack('<H',tiles.setdefault(tile,len(tiles))))
    assert len(rows)==128*len(LEVELS)
    (dest/'levels.bin').write_bytes(rows)
    (dest/'stageids.bin').write_bytes(b''.join(pack('<H',n) for n,_ in LEVELS))
    assert len(tiles)<1024
    palette=[0x0000,0x1421,0x2863,0x000B,0x0015,0x001F,0x00FF,0x025F,0x03FF,0x7FFF,0x6AF2,0x4E0D]+[0]*4
    (dest/'tiles.bin').write_bytes(b''.join(tiles))
    (dest/'pal.bin').write_bytes(pack('<16H',*palette))
    (dest/'maps.bin').write_bytes(maps)
    # Use the cartridge's standing poses directly. The extra OAM table
    # sets size=large for each of the 16x16 pieces.
    oam=bytearray([0,224,0,0]*128+[170]*32)
    def pc(a):return ((a>>1)&0x3f8000)+(a&32767)
    n=0
    for index,(pose,x,y) in enumerate([(0x60,28,136),(0x14A,221,126)]):
        at=pc(0x808180)+3*pose//2
        p=pc(int.from_bytes(base[at:at+3],'little'))+11
        while True:
            flags,dx,dy,tile=unpack_from('<HhhH',base,p)
            if flags==0x8000:break
            assert flags==0xff and n<32
            px=x-16-dx if index else x+dx
            oam[4*n:4*n+4]=bytes([px&255,y+dy,tile+64*index,0x72 if index else 0x30])
            if px<0:oam[512+n//4]|=1<<(2*(n%4))
            p+=8
            n+=1
    (dest/'oam.bin').write_bytes(oam)
