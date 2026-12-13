# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import subprocess
import zipfile
import os
import tempfile
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
app = root / 'app'
portable = os.environ.get("PORTABLE")
target = Path(portable).resolve() if portable else root / 'iPhoneCast.exe'
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    pic = Image.new('RGBA', (256, 256))
    draw = ImageDraw.Draw(pic)
    draw.rounded_rectangle((0, 0, 255, 255), 56, '#122a42')
    draw.rounded_rectangle((36, 53, 176, 155), 19, '#122a42', '#99aefb', 11)
    draw.rounded_rectangle((74, 88, 227, 209), 21, '#122a42')
    draw.rounded_rectangle((81, 94, 221, 200), 19, '#122a42', '#60e8c1', 11)
    pic.save('cast.ico')
    with zipfile.ZipFile('cast.pyz', 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(app.rglob('*')):
            if (p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'
                    and not p.name.startswith('test_') and p.name != 'check_session.py'):
                info = zipfile.ZipInfo(p.relative_to(app).as_posix(), (2026,12,13,0,0,0))
                z.writestr(info, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        for name in ('LICENSE', 'THIRD_PARTY.md'):
            info = zipfile.ZipInfo(name, (2026,12,13,0,0,0))
            z.writestr(info, (root / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    Path('resources.rc').write_text('1 ICON "cast.ico"\n101 RCDATA "cast.pyz"\n')
    cc = os.environ.get('CC', 'x86_64-w64-mingw32-gcc')
    subprocess.run(['x86_64-w64-mingw32-windres','--preprocessor',cc,'--preprocessor-arg=-E','--preprocessor-arg=-xc',
                    'resources.rc','-O','coff','resources.o'],check=True)
    subprocess.run([cc, *(['-DPORTABLE'] if portable else []), '-Os','-s','-mwindows','-municode','-Wl,--no-insert-timestamp',
                    str(root/'build/launcher.c'),'resources.o','-lshell32','-o',str(target)],check=True)
    assert Path('cast.pyz').read_bytes() in target.read_bytes()
    print(target, target.stat().st_size)
