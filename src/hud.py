"""Convert the source name and face tables to two independent OBJ panels."""
from struct import pack

# Three pixels plus one for separation. Each octal digit is a scanline.
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789?',
    ('25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 '
     '55655 44447 57755 57775 25552 65644 25573 65655 34216 72222 '
     '55557 55552 55775 55255 55222 71247 00000 75557 26227 71247 '
     '71217 55711 74617 64757 71122 75757 75713 61202').split()))

def row(text, start, hp=None):
    pixels=[[0]*32 for _ in range(8)]
    for i,c in enumerate(text):
        for y,r in enumerate(FONT[c],start):
            for x in range(3):
                if int(r)&(4>>x):
                    pixels[y][4*i+x]=15
                    pixels[y+1][4*i+x+1]=1
    if hp is not None:
        for y in range(6 if text else 1,8):
            pixels[y]=[7 if x<hp else 1 for x in range(32)]
    return bytes(sum(((pixel>>bit)&1)<<(7-x) for x,pixel in enumerate(line[t:t+8]))
                 for t in range(0,32,8) for plane in (0,2)
                 for line in pixels for bit in (plane,plane+1))

def generate_hud(rom,dest):
    def pc(a):return (a>>16&127)*32768+(a&32767)
    def u(a,n=2):return int.from_bytes(rom[pc(a):pc(a)+n],'little')
    names,faces,bases,scales=bytearray(),bytearray(),bytearray(),{}
    for t in range(0,0x174,2):
        name,face,maximum,style='',0,0,0
        if 0x34<=t<0x16c:
            stats=0x830000+u(0x84c928+t)
            maximum=u(stats)
            a=pc(0x830000+u(stats+2))
            raw=rom[a:a+8].split(b'\xff')[0]
            if raw.startswith(b'/'):name,style='DOPPEL',1
            elif raw.startswith(b'7'):name,style='DEMO',2
            else:name=''.join((' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'[v] if v<37 else '?') for v in raw)
            graphic=0x800000+u(0x80baf7+u(0x84ca9a+t))
            face=u(graphic+10,3)
            assert face>>16==0xaa
        if not maximum or name in ('SOUND EN','FIRE BAT'):maximum=0
        names+=row(name,1)
        faces+=pack('<H',face&65535)
        bases+=pack('<H',scales.setdefault((maximum,style),1+len(scales)*130) if maximum else 0)
    widths=bytearray(1)
    for maximum,style in scales:
        for hp in range(65):
            width=min(32,(hp*32+maximum-1)//maximum)
            widths+=pack('<H',0xA000+128*(style*33+width))
    bars=b''.join(row(label,0,h) for label in ('','GANGER','GOBLIN') for h in range(33))
    assert len(widths)<0x2000
    for key,data in [('names',names),('bars',bars),('widths',widths),('faces',faces),('bases',bases)]:
        (dest/(key+'.bin')).write_bytes(data)

    # The duo HUD has square bars and never uses the round ends at
    # $03/$13. Pack a left edge and center there. Mirror for the right.
    (dest/'badge.bin').write_bytes(row('CPU',1)[:64])
    shadow=rom[pc(0x8f885a):pc(0x8f885a)+128]
    art=bytearray()
    for face in (0xaaa2b2,0xaaa332):
        for i in range(2):
            a=pc(face)+64*i
            art+=shadow[32*i:32*i+32]+rom[a:a+64]
    # Recreate the game's rounded end caps for a same-stage survivor.
    edge=(252,254,255,255,255,255,254,252)
    fill=(0,252,254,254,254,254,252,0)
    for i in range(2):
        art+=bytes(v for x,y in zip(edge,fill) for v in (x,0 if i else y))
        art+=bytes(v for y in fill for v in (0 if i else y,0))
        art+=shadow[64*i:64*i+64]
    assert len(art)==576
    (dest/'partner.bin').write_bytes(art)
