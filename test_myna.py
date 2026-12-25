"""Pruebas locales. No abren el micro ni hacen peticiones de red."""
import json
import os
from pathlib import Path
import queue
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import myna


class PruebasMyna(unittest.TestCase):
    def test_config_antigua(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "config.json"
            ruta.write_text('{"fish_model":"s2.1-pro-free","silence_rms":null}')
            with patch.object(myna, "CONFIG_PATH", ruta), patch.dict(
                os.environ, FISH_API_KEY="ejemplo", HF_TOKEN="ejemplo"
            ):
                cfg = myna.load_config()
                self.assertEqual(cfg["fish_model"], "s3-pro-free")
                self.assertEqual(cfg["silence_rms"], myna.DEFAULTS["silence_rms"])
                self.assertEqual(cfg["fish_api_key"], "ejemplo")
                myna.save_config(cfg)
                saved = json.loads(ruta.read_text(encoding="utf-8"))
                self.assertEqual((saved["hf_token"], saved["fish_api_key"]), ("", ""))

    def test_descarga_incompleta(self):
        resp = MagicMock()
        resp.json.return_value = {"siblings": [{"rfilename": "model.bin", "size": 6}]}
        resp.__enter__.return_value = resp
        resp.iter_content.return_value = [b"abc"]
        with tempfile.TemporaryDirectory() as carpeta, patch.object(
            myna, "MODELS_DIR", carpeta
        ), patch.object(myna.requests, "get", return_value=resp) as get:
            with self.assertRaises(OSError):
                myna.download_model("base", lambda *_: None)
            archivo = Path(myna.model_dir("base")) / "model.bin"
            self.assertFalse(archivo.exists())
            resp.status_code = 206
            resp.iter_content.return_value = [b"def"]
            myna.download_model("base", lambda *_: None)
            self.assertEqual(get.call_args.kwargs["headers"]["Range"], "bytes=3-")
            self.assertEqual(archivo.read_bytes(), b"abcdef")

    @patch.object(myna.sd, "OutputStream")
    @patch.object(myna.requests.Session, "post")
    def test_voz_pcm_y_autoescucha(self, post, output):
        resp = post.return_value.__enter__.return_value
        resp.status_code = 200
        resp.iter_content.return_value = [b"\x00", b"\x40\x00\xc0"]
        altavoz, auriculares = MagicMock(), MagicMock()
        output.side_effect = [altavoz, auriculares]
        cfg = dict(myna.DEFAULTS, fish_api_key="prueba")
        stop = threading.Event()
        mensajes = []
        session = myna.requests.Session()
        self.addCleanup(session.close)
        myna.speak("Hola.", cfg, [0, 1], mensajes.append, stop, session)
        self.assertEqual(post.call_args.kwargs["headers"]["model"], "s3-pro-free")
        self.assertEqual(post.call_args.kwargs["json"]["latency"], "balanced")
        self.assertEqual(len(mensajes), 1)
        self.assertIn("Primer bloque", mensajes[0])
        resp.iter_content.assert_called_once_with(chunk_size=1024)
        self.assertEqual(output.call_args.kwargs["latency"], "low")
        for stream in (altavoz, auriculares):
            np.testing.assert_allclose(stream.write.call_args.args[0], [[0.5], [-0.5]])
            stream.close.assert_called_once()
        stop.set()
        myna.speak("Cancelado", cfg, [0], mensajes.append, stop, session)
        post.assert_called_once()

    def test_pulsar_y_soltar(self):
        motor = myna.Engine(queue.Queue())
        trabajos = queue.Queue()
        grabador = myna.Recorder(motor, queue.Queue(), trabajos)
        bloques = round(0.6 / myna.BLOCK_S)
        for _ in range(bloques):
            grabador.feed(np.full(myna.BLOCK, 0.02, dtype="float32"), True)
        grabador.feed(None, False)
        tipo, datos = trabajos.get_nowait()
        self.assertEqual((tipo, len(datos)), ("audio", myna.BLOCK * bloques))
        self.assertEqual(trabajos.get_nowait(), ("end",))
        self.assertTrue(trabajos.empty())

    def test_cancelar_durante_transcripcion(self):
        motor = myna.Engine(queue.Queue())
        stop = motor.stop_evt
        trabajos = queue.Queue()
        trabajos.put(("audio", None))
        trabajos.put(("end",))
        trabajos.put(("quit",))

        def cancel(*args):
            stop.set()
            return "No enviar"

        with patch.object(myna, "transcribe", cancel), patch.object(myna, "speak") as speak:
            motor._worker(trabajos, myna.DEFAULTS, [0], stop, None)
            speak.assert_not_called()
