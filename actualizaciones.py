"""Actualizaciones de los releases estables de MikeTrollYT/Myna."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import requests

VERSION = "1.0.0"
REPO = "MikeTrollYT/Myna"


def version(tag):
    if re.fullmatch(r"v?\d+\.\d+\.\d+", tag):
        return tuple(map(int, tag.lstrip("v").split(".")))
    return (0, 0, 0)


def buscar():
    with requests.get(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=12) as r:
        if r.status_code == 404:
            return None
        r.raise_for_status()
        datos = r.json()
    tag = datos["tag_name"]
    if datos.get("prerelease") or datos.get("draft") or version(tag) <= version(VERSION):
        return None
    url = f"https://github.com/{REPO}/releases/download/{tag}/Myna.exe"
    for asset in datos["assets"]:
        digest = asset.get("digest") or ""
        if asset["browser_download_url"] == url and re.fullmatch("sha256:[0-9a-f]{64}", digest):
            return tag, url, digest[7:]
    raise ValueError("El release no incluye Myna.exe con SHA-256.")


def descargar(url, esperado, carpeta):
    ruta = None
    try:
        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            sha = hashlib.sha256()
            with tempfile.NamedTemporaryFile(dir=carpeta, prefix="Myna-", suffix=".tmp",
                                             delete=False) as f:
                ruta = Path(f.name)
                for bloque in r.iter_content(1024 * 512):
                    sha.update(bloque)
                    f.write(bloque)
        if sha.hexdigest() != esperado:
            raise ValueError("La descarga no coincide con la publicada en GitHub.")
        return ruta
    except Exception:
        if ruta:
            ruta.unlink(missing_ok=True)
        raise


def instalar(nuevo):
    actual = Path(sys.executable)
    respaldo = nuevo.with_suffix(".bak")
    actual.rename(respaldo)
    try:
        nuevo.rename(actual)
        subprocess.Popen([str(actual)], env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1",
                                                MYNA_UPDATE_PID=str(os.getpid())))
    except Exception:
        os.replace(respaldo, actual)
        raise
    return respaldo
