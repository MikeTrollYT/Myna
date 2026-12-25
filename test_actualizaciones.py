import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import actualizaciones as app


class Actualizaciones(unittest.TestCase):
    @patch.object(app.requests, "get")
    def test_solo_estables_mas_recientes(self, get):
        respuesta = get.return_value.__enter__.return_value
        url = f"https://github.com/{app.REPO}/releases/download/v1.10.0/Myna.exe"
        asset = {"browser_download_url": url, "digest": "sha256:" + "a"*64}
        datos = {"tag_name": "v1.10.0", "assets": [asset]}
        respuesta.json.return_value = datos
        self.assertEqual(app.buscar(), ("v1.10.0", url, "a"*64))
        datos["prerelease"] = True
        self.assertIsNone(app.buscar())
        datos["prerelease"] = False
        for tag in ("Beta", "1.0.0", "v0.9.9", "v9.0.0-rc"):
            datos["tag_name"] = tag
            self.assertIsNone(app.buscar())

    @patch.object(app.requests, "get")
    def test_integridad(self, get):
        get.return_value.__enter__.return_value.iter_content.return_value = [b"a", b"b"]
        with tempfile.TemporaryDirectory() as carpeta:
            with self.assertRaises(ValueError):
                app.descargar("simulado", "0"*64, carpeta)
            self.assertFalse(list(Path(carpeta).iterdir()))
            ruta = app.descargar("simulado", hashlib.sha256(b"ab").hexdigest(), carpeta)
            self.assertEqual(ruta.read_bytes(), b"ab")

    @patch.object(app.subprocess, "Popen")
    def test_reinicio_y_recuperacion(self, lanzar):
        with tempfile.TemporaryDirectory() as carpeta:
            actual = Path(carpeta) / "Myna.exe"
            nuevo = Path(carpeta) / "Myna-test.tmp"
            actual.write_bytes(b"anterior")
            with patch.object(app.sys, "executable", str(actual)):
                nuevo.write_bytes(b"nuevo")
                lanzar.side_effect = OSError("reinicio fallido")
                with self.assertRaises(OSError):
                    app.instalar(nuevo)
                self.assertEqual(actual.read_bytes(), b"anterior")
                nuevo.write_bytes(b"nuevo")
                lanzar.side_effect = None
                copia = app.instalar(nuevo)
                self.assertEqual(copia.read_bytes(), b"anterior")
                self.assertEqual(actual.read_bytes(), b"nuevo")
