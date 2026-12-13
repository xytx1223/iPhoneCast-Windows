# SPDX-License-Identifier: GPL-3.0-only
"""Entry point for the Windows executable and for a local source checkout."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys
import zipfile


def main():
    if sys.platform != "win32" or sys.prefix != sys.base_prefix or (Path(sys.executable).parent / "python312._pth").is_file():
        import iphonecast
        iphonecast.run()
        return 0

    work = Path(os.environ["LOCALAPPDATA"]) / "iPhoneCast"
    work.mkdir(exist_ok=True)
    app = Path(sys.argv[0]).resolve()
    env = work / "python312"
    python = env / "Scripts/python.exe"
    lock = work / "installed.txt"
    req = work / "requirements.txt"
    if app.is_file():
        with zipfile.ZipFile(app) as package:
            deps = package.read("requirements.txt")
    else:
        deps = (app / "requirements.txt").read_bytes()
    if not python.exists() or not lock.exists() or lock.read_bytes() != deps:
        print("iPhoneCast  |  首次启动，正在准备运行环境，请不要关闭窗口。", flush=True)
        req.write_bytes(deps)
        if not python.exists():
            subprocess.run([sys.executable, "-I", "-m", "venv", str(env)], check=True)
        subprocess.run([str(python), "-I", "-m", "pip", "install", "--disable-pip-version-check",
                        "--index-url", "https://pypi.org/simple",
                        "--only-binary=:all:", "--require-hashes", "-r", str(req)], check=True)
        lock.write_bytes(deps)

    return subprocess.call([str(python), "-I", "-B", str(app)])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        if sys.platform == "win32":
            portable = (Path(sys.executable).parent / "python312._pth").is_file()
            hint = "请确认已全部解压到新文件夹。" if portable else "请检查 Python 3.12 和网络。"
            message = f"启动失败（{type(error).__name__}）。{hint}\n{str(error)[:240]}"
            ctypes.windll.user32.MessageBoxW(None, message, "iPhoneCast", 16)
        raise
