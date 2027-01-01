"""Repack crowded combat poses from the supplied ROM, preserving all visible pixels."""
from struct import pack_into, unpack_from

# Top-left offsets of 16x16 squares covering each silhouette. The
# search was done offline. Only layout coordinates are stored here.
LAYOUTS = {
    # Times Square after Chase. Keep the trailing leg in one square
    # where both fallen heroes and the jet flames share scanlines.
    0x3a4: [
        (-56, -35), (-49, -23), (-40, -39), (-36, -19), (-34, -34),
        (-24, -48), (-23, -18), (-22, -2), (-19, -32), (-8, -46),
        (-7, -18), (-6, 9), (-3, -34), (4, -11), (9, -26),
    ],
    0x074: [
        (-16, -5), (0, -8), (3, -17), (-15, -21), (9, -33),
        (-7, -37), (4, -49), (-2, -53), (16, -65), (0, -65),
        (22, -69), (6, -81), (22, -85),
    ],
    0x21e: [
        (4, -70), (20, -70), (-14, -54), (2, -54), (18, -54),
        (-18, -38), (-2, -38), (14, -38), (-18, -22), (-2, -22),
        (14, -22), (-24, -6), (-8, -6), (8, -6),
    ],
    0x222: [
        (12, -83), (28, -83), (5, -67), (21, -67), (-7, -61),
        (-3, -51), (13, -51), (-9, -45), (6, -35), (-8, -29),
        (-4, -19), (-6, -13), (0, -3), (-4, 7),
    ],
    0x228: [
        (23, -77), (7, -77), (21, -61), (5, -61), (-10, -59),
        (8, -45), (-8, -45), (-15, -43), (0, -29), (-16, -27),
        (-25, -15), (7, -13), (-9, -13), (-28, -5),
    ],
    0x22a: [
        (1, -33), (-12, -28), (16, -28), (-25, -24), (0, -17),
        (28, -17), (-16, -12), (14, -12), (-27, -8), (6, -1),
        (-22, 4), (-28, 8),
    ],
    0x22c: [
        (-11, -77), (-3, -76), (-11, -61), (5, -60), (-20, -51),
        (-36, -47), (-10, -45), (4, -44), (-20, -35), (-36, -31),
        (-4, -29), (3, -22), (-16, -19), (0, -13), (-14, -3),
    ],
    0x230: [
        (13, -79), (-1, -68), (-7, -52), (6, -43), (-20, -38),
        (-5, -36), (5, -27), (-20, -22), (-4, -20), (12, -11),
        (-8, -6),
    ],
    0x232: [
        (-4, -53), (-20, -42), (-1, -39), (-32, -39), (15, -37),
        (-1, -23), (-32, -23), (15, -21), (-17, -21), (4, -9),
        (-4, -7), (20, -6), (36, -5), (-20, -5),
    ],
    0x236: [
        (-5, -75), (3, -69), (-34, -60), (8, -53), (-1, -50),
        (-17, -49), (-33, -44), (13, -37), (-3, -34), (-19, -33),
        (3, -22), (19, -21), (-13, -18), (3, -6), (23, -5),
    ],
    0x242: [
        (48, -67), (34, -56), (18, -49), (-28, -48), (-14, -42),
        (2, -42), (10, -33), (20, -28), (-22, -26), (-6, -26),
        (4, -17), (20, -12), (-12, -10), (36, -8), (29, -3),
    ],
    0x244: [
        (7, -44), (25, -50), (-4, -47), (21, -34), (22, -32),
        (-11, -31), (5, -31), (-19, -24), (11, -16), (27, -16),
        (-5, -15), (-29, -8), (-13, -8), (10, 0), (-2, 1),
    ],
}


# Mixed 8x8 and 16x16 layouts. Store size explicitly so an edge
# fragment only consumes a single fetch on the rows it intersects.
MIXED = {
    # Fallen Venom. A single small piece fills the gap between
    # torso and legs without a second tile on the crowded rows.
    0x18e: [
        (-48, -4, 16), (-41, -16, 16), (-34, 12, 16), (-32, 0, 16),
        (-25, -16, 16), (-9, -15, 16), (-8, 1, 16), (0, -24, 16),
        (7, -9, 16), (8, 7, 16), (20, 0, 16), (34, 0, 16),
        (-16, 0, 8),
    ],
    0x226: [
        (19, -78, 16), (2, -67, 16), (16, -62, 16), (-10, -58, 16),
        (5, -51, 16), (-11, -42, 16), (6, -35, 16), (-10, -35, 16),
        (-10, -19, 16), (-9, -3, 16), (22, -86, 8), (2, -19, 8),
        (1, 7, 8),
    ],
    0x052: [
        (-7, -14, 16), (-19, -15, 16), (-5, -30, 16), (-14, -31, 16),
        (0, -46, 16), (-16, -47, 16), (-5, -62, 16), (-16, -63, 16),
        (-4, -78, 16), (12, -45, 8),
    ],
    0x224: [
        (9, -4, 16), (-15, -14, 16), (2, -14, 16), (-2, -27, 16),
        (-9, -30, 16), (6, -43, 16), (-10, -46, 16), (9, -54, 16),
        (-7, -59, 16), (17, -66, 16), (6, -70, 16), (26, -82, 16),
        (22, -38, 8), (28, -90, 8),
    ],
    0x068: [
        (-19, -5, 16), (0, -10, 16), (-15, -21, 16), (2, -26, 16),
        (-6, -35, 16), (-2, -50, 16), (-14, -58, 16), (13, -63, 16),
        (-2, -66, 16), (-2, -82, 16), (-3, 0, 8), (9, -34, 8),
        (-10, -66, 8), (17, -71, 8),
    ],
    0x240: [
        (-29, -8, 16), (-24, -40, 16), (-19, -17, 16), (-13, -28, 16),
        (-11, -44, 16), (-3, -14, 16), (3, -29, 16), (5, -45, 16),
        (13, -15, 16), (18, 1, 16), (19, -30, 16), (21, -44, 16),
        (29, -13, 16), (29, -29, 16), (34, 3, 8), (37, -37, 8),
    ],
    0x060: [
        (-20, -5, 16), (4, -9, 16), (-14, -21, 16), (-1, -25, 16),
        (-8, -37, 16), (5, -41, 16), (-6, -53, 16), (4, -57, 16),
        (4, -73, 16), (-4, 1, 8), (-4, -61, 8),
    ],
    0x23a: [
        (-29, -36, 16), (-26, -5, 16), (-23, -50, 16), (-22, -21, 16),
        (-13, -37, 16), (-8, -53, 16), (-6, -28, 16), (-1, -60, 16),
        (3, -44, 16), (5, -14, 16), (10, -30, 16), (15, -54, 16),
        (31, -59, 16), (47, -60, 16), (19, -38, 8), (21, -6, 8),
    ],
    0x144: [
        (-7, -81, 16), (-11, -67, 16), (-9, -64, 16), (-13, -51, 16),
        (1, -48, 16), (-13, -35, 16), (-2, -32, 16), (-20, -19, 16),
        (1, -16, 16), (-21, -3, 16), (-9, 6, 16), (7, 0, 8),
    ],
    0x136: [
        (-27, -6, 16), (5, -8, 16), (-23, -22, 16), (-2, -24, 16),
        (-14, -33, 16), (-1, -40, 16), (-17, -49, 16), (8, -52, 16),
        (-8, -56, 16), (-15, -65, 16), (-9, -72, 16), (-7, -78, 16),
        (-3, 1, 8), (-11, 1, 8), (21, -2, 8),
    ],
    0x146: [
        (34, -33, 16), (18, -33, 16), (2, -37, 16), (-10, -49, 16),
        (-14, -33, 16), (-19, -58, 16), (-19, -17, 16), (-26, -49, 16),
        (-30, -33, 16), (-35, -54, 16), (-42, -39, 16), (-38, -23, 8),
    ],
    0x152: [
        (-18, 2, 16), (-2, -3, 16), (-18, -14, 16), (-2, -19, 16),
        (-15, -30, 16), (-1, -35, 16), (-15, -46, 16), (-5, -51, 16),
        (-14, -62, 16), (-1, -67, 16), (-7, -78, 16), (10, -3, 8),
        (11, -48, 8),
    ],
    0x156: [
        (-61, -85, 16), (-45, -83, 16), (-37, -73, 16), (-59, -69, 16),
        (-51, -67, 16), (-33, -58, 16), (-49, -57, 16), (-8, -46, 16),
        (-18, -43, 16), (-33, -42, 16), (-4, -30, 16), (-28, -27, 16),
        (-26, -11, 16), (-17, 4, 16), (-1, 7, 8),
    ],
    0x23e: [
        (-25, -7, 16), (-10, -14, 16), (6, -14, 16), (-26, -23, 16),
        (-16, -30, 16), (0, -30, 16), (-42, -33, 16), (-26, -39, 16),
        (-13, -46, 16), (3, -38, 8), (-43, -39, 8), (-19, -47, 8),
    ],
    0x06e: [
        (13, -77, 16), (3, -68, 16), (13, -61, 16), (28, -58, 16),
        (-1, -52, 16), (12, -45, 16), (24, -42, 16), (3, -36, 16),
        (-2, -20, 16), (-1, -4, 16), (25, -26, 8), (12, 0, 8),
    ],
}

def pc(addr):
    return ((addr>>16)&127)*32768+(addr&32767)


def pose(rom, action):
    at = 0x180+3*(action//2)
    addr = pc(int.from_bytes(rom[at:at+3], 'little'))
    sheet = pc(int.from_bytes(rom[addr+8:addr+11], 'little'))
    parts = []
    for pos in range(addr+11,addr+11+32*8,8):
        flag,x,y,tile = unpack_from('<HhhH',rom,pos)
        if flag==0x8000:
            return addr,sheet,parts
        assert flag in (0,255) and tile<64
        parts.append((16 if flag else 8,x,y,tile))
    raise ValueError('Invalid pose')


def render(rom, action):
    _,sheet,parts = pose(rom,action)
    pixels = {}
    # Low OAM indices have priority, including in overlapping parts.
    for size,x,y,tile in reversed(parts):
        for j in range(size):
            for i in range(size):
                off = sheet+32*(tile+i//8+16*(j//8))+2*(j%8)
                color = sum(((rom[off+n]>>(7-i%8))&1)<<b
                            for b,n in enumerate((0,1,16,17)))
                if color:
                    pixels[x+i,y+j] = color
    return pixels


def trim(rects, art):
    # Where the other squares already cover most of a piece, put
    # just the remaining pixels in an 8x8 OBJ, drawn last.
    boxes = [(x,y,16) for x,y in rects]
    for i,(x,y,_) in enumerate(boxes):
        own = [(u,v) for u,v in art if x<=u<x+16 and y<=v<y+16
               and not any(a<=u<a+s and b<=v<b+s
                           for j,(a,b,s) in enumerate(boxes) if i!=j)]
        if own:
            xs,ys = zip(*own)
            if max(xs)-min(xs)<8 and max(ys)-min(ys)<8:
                boxes[i] = min(xs),min(ys),8
    return sorted(boxes,key=lambda b:-b[2])


def repack(rom):
    result = bytearray(rom)
    # Bake the animated face into two body squares instead of
    # drawing a fourth OBJ over the same row. $246 changes one
    # sleeve. $232 and $234 are aliases of the same descriptor.
    alternate = {0x220:{0:14,3:15}, 0x246:{0:15}}
    for action,rects in (LAYOUTS | MIXED).items():
        variants = (action,action+2) if action in (0x21e,0x22c,0x244) else (action,)
        written = {}
        for variant in variants:
            ptr,sheet,parts = pose(rom,variant)
            assert len(rects)<=len(parts)
            art = render(rom,variant)
            if action in MIXED:
                boxes = rects
            elif action in (0x21e,0x244):
                boxes = [(x,y,16) for x,y in rects]
            else:
                boxes = trim(rects,art)
            for n,(x,y,size) in enumerate(boxes):
                index = alternate.get(variant,{}).get(n,n)
                tile = 32*(index//8)+2*(index%8)
                pack_into('<HhhH',result,ptr+11+n*8,255 if size==16 else 0,x,y,tile)
                for j in range(0,size,8):
                    for i in range(0,size,8):
                        dst = sheet+32*(tile+i//8+2*j)
                        block = bytearray(32)
                        for dy in range(8):
                            for dx in range(8):
                                color = art.pop((x+i+dx,y+j+dy),0)
                                for bit,off in enumerate((0,1,16,17)):
                                    block[dy*2+off] |= ((color>>bit)&1)<<(7-dx)
                        assert written.setdefault(dst,block)==block
                        result[dst:dst+32] = block
            assert not art
            pack_into('<H',result,ptr+11+len(rects)*8,0x8000)
        for variant in variants:
            if render(result,variant)!=render(rom,variant):
                raise ValueError(f'Visible pixels changed in pose {variant:04X}')
    return bytes(result)
