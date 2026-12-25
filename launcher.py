"""Entrada de Windows sin consola y prueba de la distribución."""
import multiprocessing
import os
from pathlib import Path
import sys
import traceback


def instancia_principal():
    """Un evento por sesión de Windows, compartido por el EXE y el script."""
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateEventW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.CreateEventW.restype = wintypes.HANDLE
    kernel.SetEvent.argtypes = (wintypes.HANDLE,)
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)

    # El actualizador lanza la nueva versión justo antes de salir.
    anterior = os.environ.pop("MYNA_UPDATE_PID", "")
    if anterior.isdecimal():
        import _winapi
        try:
            proceso = _winapi.OpenProcess(0x00100000, False, int(anterior))  # SYNCHRONIZE
        except OSError:
            pass  # Ya terminó.
        else:
            try:
                _winapi.WaitForSingleObject(proceso, 15000)
            finally:
                _winapi.CloseHandle(proceso)

    # Creación atómica. Si el primer proceso aún carga Tk, la señal queda pendiente.
    ctypes.set_last_error(0)
    evento = kernel.CreateEventW(None, False, False, r"Local\MynaSTT.Desktop.Activate")
    error = ctypes.get_last_error()
    if not evento:
        raise ctypes.WinError(error)
    if error == 183:  # ERROR_ALREADY_EXISTS
        try:
            if not kernel.SetEvent(evento):
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            kernel.CloseHandle(evento)
        return None

    # Windows libera el último identificador al salir, incluso tras un cierre inesperado.
    def pedido():
        return kernel.WaitForSingleObject(evento, 0) == 0

    return pedido


def comprobar(app, myna):
    import keyboard
    import pystray
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import get_speech_timestamps

    app.withdraw()
    app.wizard()
    app.wizard(1)
    app.wizard(2)
    app.views.pop("wizard").destroy()
    myna.estilos.aplicar(app, True)
    for vista in ("settings", "library", "main"):
        app.show(vista)
        app.update()
    myna.list_devices()
    get_speech_timestamps(myna.np.zeros(myna.SR, dtype="float32"))
    if len(sys.argv) > 2:
        modelo = WhisperModel(myna.model_dir("base"), device="cpu", compute_type="int8",
                              local_files_only=True)
        texto = myna.transcribe(modelo, decode_audio(sys.argv[2]))
        if not texto:
            raise RuntimeError("Whisper no detectó voz en la muestra.")
        print(texto)
    app.destroy()


def main(myna=None):
    prueba = sys.argv[1:2] == ["--self-test"]
    carpeta = Path(os.environ["LOCALAPPDATA"]) / "MynaSTT"
    carpeta.mkdir(parents=True, exist_ok=True)
    # En modo windowed algunas bibliotecas intentan escribir en una consola inexistente.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    try:
        pedido = None
        if not prueba and os.name == "nt":
            pedido = instancia_principal()
            if pedido is None:
                return
        if myna is None:
            import myna
        myna.cargar_fuentes()
        app = myna.App()
        if prueba:
            comprobar(app, myna)
        else:
            app.pedido_activacion = pedido
            app.mainloop()
    except Exception:
        ruta = carpeta / "inicio.log"
        ruta.write_text(traceback.format_exc(), encoding="utf-8")
        if not prueba:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                None, f"No se ha podido abrir Myna.\nConsulta el diagnóstico en {ruta}",
                "Myna", 16)
        raise SystemExit(1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
