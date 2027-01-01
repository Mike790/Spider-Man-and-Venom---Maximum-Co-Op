"""Check the visible co-op sign against the untouched solo pause descriptor."""
from struct import unpack_from
from PIL import Image
import smoke


def check_pause_art():
    # Sample one settled display. The size and order of OAM entries alone
    # cannot detect missing art, bad tile uploads or scanline dropout.
    assert smoke.word(0x1f0da) == 1
    smoke.last = None
    smoke.capture = True
    smoke.core.retro_run()
    smoke.capture = False
    width, height, pitch, buf = smoke.last
    assert (width, height) in ((256, 224), (256, 239))
    mode = ['BGR;15', 'BGRX', 'BGR;16'][smoke.fmt]
    frame = Image.frombytes('RGB', (width, height), buf, 'raw', mode, pitch)
    # Native $87:88AD descriptor, including the row of small sprites.
    rom = smoke.data
    desc = 0x388ad
    addr = int.from_bytes(rom[desc+8:desc+11], 'little')
    sheet = ((addr >> 16) & 127)*32768 + (addr & 32767)
    palette = {1: (0, 0, 0), 6: (148, 0, 0), 7: (222, 0, 0)}
    expected = {}
    for i in range(14):
        big, dx, dy, tile = unpack_from('<HhhH', rom, desc+11+8*i)
        if big == 0x8000:
            break
        size = 16 if big else 8
        for y in range(size):
            for x in range(size):
                at = sheet + 32*(tile + x//8 + 16*(y//8)) + 2*(y%8)
                color = sum(((rom[at+b] >> (7-x%8)) & 1) << n
                            for n,b in enumerate((0,1,16,17)))
                if color:
                    expected[88+dx+x, 56+dy+y+(height-224)//2] = palette[color]
    assert i == 13 and len(expected) == 951
    wrong = [p for p, color in expected.items() if frame.getpixel(p) != color]
    assert not wrong, ('PAUSE pixel mismatch', len(wrong), wrong[:5])
