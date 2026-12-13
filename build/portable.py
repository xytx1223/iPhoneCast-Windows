# SPDX-License-Identifier: GPL-3.0-only
"""Bundle Python.org embed-amd64 and the pip --target output (see README)."""
from pathlib import Path
import sys
import zipfile
import hashlib

root = Path(__file__).resolve().parents[1]
python_zip, packages, launcher, output = map(Path, sys.argv[1:])
assert hashlib.sha256(python_zip.read_bytes()).hexdigest() == '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as z:
    z.write(launcher, 'iPhoneCast.exe')
    with zipfile.ZipFile(python_zip) as py:
        for entry in py.namelist():
            if entry != "python312._pth":
                z.writestr("runtime/" + entry, py.read(entry))
        z.writestr('runtime/python312._pth', 'python312.zip\n.\npackages\n../app\nimport site\n')
    for src, dst in ((packages,'runtime/packages'), (root/'app','app'), (root/'build','build')):
        for p in sorted(src.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc':
                z.write(p, dst + '/' + p.relative_to(src).as_posix())
    for name in ('README.md', 'README.en.md', 'LICENSE', 'THIRD_PARTY.md', 'SECURITY.md'):
        z.write(root/name, name)
with zipfile.ZipFile(output) as z:
    assert not z.testzip()
    assert z.read('iPhoneCast.exe') == launcher.read_bytes()
    assert z.read('app/iphonecast.py') == (root/'app/iphonecast.py').read_bytes()
    print(len(z.namelist()), output.stat().st_size)
