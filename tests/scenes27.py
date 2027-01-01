"""Compare Snes9x frame output against a build with stock pose layouts."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile


def replay(output):
    import smoke
    from alley06 import core, p, restore, run, save, w
    from src.menu import LEVELS

    def key(mask):
        run(3, mask)
        run(3)

    def capture(name, count):
        smoke.capture = True
        for i in range(count):
            smoke.last = None
            core.retro_run()
            assert smoke.last, (name, i)
            digest = hashlib.sha256(smoke.last[-1]).hexdigest()
            print(name, i, digest, file=output)

    capture('opening', 1510)
    key(8)
    run(60)
    menu = save()
    ids = [level for level, _ in LEVELS]
    for hero in (0, 1):
        for stage, count in [(0x18,890), (0x0c,1680), (0x0a,430), (0x32,640),
                             (0x34,550), (0x1e,325), (2,410)]:
            restore(menu)
            if hero:
                key(128)
            for _ in range(ids.index(stage)):
                key(2048)
            key(8)
            for i in range(1500):
                run(1, 8 if i < 330 and i % 39 == 8 else 0)
                if w(0xa0) >= 12 and w(p) & 1:
                    break
            else:
                raise AssertionError((hero, stage))
            assert w(0xa0e) == stage
            capture(f'{stage:02x}-{hero}', count)
            if stage == 0x0c:
                assert w(0xa0e) == 0x0e


def compare(core, game, reference):
    with tempfile.TemporaryDirectory() as temp:
        logs = []
        for rom, options in [(game, []), (reference, ['--reference-sprites'])]:
            path = Path(temp)/str(len(logs))
            subprocess.run([sys.executable, __file__, core, rom, str(path), '--capture', *options], check=True)
            logs.append(path.read_text().splitlines())
        assert len(logs[0]) == len(logs[1])
        failed = [a.rsplit(' ', 1)[0] for a,b in zip(*logs) if a != b]
        assert not failed, (len(failed), failed[:10])
        print('PASS scripted displays', len(logs[0]))


if __name__ == '__main__':
    if '--capture' in sys.argv:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        with open(sys.argv[3], 'w') as output:
            replay(output)
    else:
        compare(*sys.argv[1:])
