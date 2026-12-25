from pathlib import Path
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, copy_metadata

# Windows x64, entorno virtual de requirements-windows.txt.
runtime = Path(sys.executable).parent
binaries = [(str(runtime / dll), ".") for dll in (
    "msvcp140.dll", "msvcp140_1.dll", "vcruntime140.dll", "vcruntime140_1.dll",
)]
for package in ("ctranslate2", "onnxruntime", "_sounddevice_data"):
    binaries += collect_dynamic_libs(package)

datas = [("img", "img"), ("fonts", "fonts")]
datas += collect_data_files("customtkinter")
datas += collect_data_files("faster_whisper", includes=["assets/*.onnx"])
datas += copy_metadata("faster-whisper")
datas += copy_metadata("huggingface-hub")

a = Analysis(["launcher.py"], binaries=binaries, datas=datas,
             hiddenimports=["_cffi_backend", "av.audio.resampler", "PIL.WebPImagePlugin", "pystray._win32"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="Myna",
          icon="img/logo.ico", version="version_windows.txt", console=False, upx=False)
