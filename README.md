<div align="center">

<img src="img/logo.svg" alt="Myna STT" width="140">

# Myna STT

**Habla con tu micrófono y que otra voz lo diga por ti.**

Reconocimiento de voz local con Whisper + síntesis de voz con IA mediante Fish Audio.

![Python](https://img.shields.io/badge/Python-3.10%2B-2D7A68?style=flat-square&logo=python&logoColor=white)
![Plataforma](https://img.shields.io/badge/Windows-0078D4?style=flat-square&logo=windows&logoColor=white)
![Whisper](https://img.shields.io/badge/Whisper-local-D9826B?style=flat-square)
![Fish Audio](https://img.shields.io/badge/Fish%20Audio-TTS-236251?style=flat-square)

</div>

---

## ¿Qué es?

Myna STT es una aplicación de escritorio con interfaz gráfica que funciona como un *push-to-talk* con voz de IA:

1. Mantienes pulsada una tecla (o el botón de la ventana) y hablas.
2. Mientras hablas, **Whisper** transcribe tu voz en local, por trozos.
3. Al soltar, el texto se envía a **Fish Audio**, que lo convierte en la voz que hayas elegido.
4. El audio se reproduce en el dispositivo de salida que configures, normalmente un cable virtual como **VB-Cable**, para usarlo como micrófono en Discord, OBS, juegos, etc.

## Características

- Transcripción **local** con Whisper (`base`, `small`, `medium` o `large-v3-turbo`), sin enviar tu audio a ningún servidor.
- **Biblioteca de voces** con fotos: guarda tantas voces de Fish Audio como quieras y cambia entre ellas con un clic.
- Tecla para hablar configurable (por defecto `F9`).
- **Autoescucha**: oye también en tus auriculares lo que se genera.
- Medidor de nivel del micrófono y sensibilidad ajustable para detectar el silencio.
- Descarga automática de los modelos Whisper, con barra de progreso y reanudación si se corta.
- Botón **Probar voz** para comprobar la salida sin hablar.
- Registro de actividad en la propia ventana.

## Requisitos

- **Windows x64** para el ejecutable. Python 3.12 x64 si quieres compilar desde el código.
- Una cuenta en [Fish Audio](https://fish.audio) con su clave API.
- Un cable de audio virtual, como [VB-Cable](https://vb-audio.com/Cable/), si quieres usar la voz generada como micrófono en otras aplicaciones.

## Instalación en Windows

[Descarga Myna.exe para Windows x64](https://github.com/MikeTrollYT/Myna/releases/download/v1.0.0/Myna.exe) y ábrelo desde una carpeta en la que puedas escribir. La versión 1.0.0 incluye Python, las bibliotecas de audio y los recursos de la interfaz. Necesitas conexión para descargar el modelo la primera vez y para sintetizar con Fish Audio.

El asistente te guía para configurar la clave de Fish Audio, los dispositivos de audio y Whisper. Puedes omitirlo y volver a abrirlo desde **Ajustes → Aplicación**. Si ya tienes una clave configurada, Myna conserva tu configuración.

### Preferencias de la aplicación

- **Modo oscuro** cambia la apariencia al instante y se recuerda al volver a abrir Myna.
- **Enviar a la bandeja con la X** mantiene Myna en segundo plano y conserva activa la tecla de voz. El botón de minimizar siempre deja la ventana en la barra de tareas. Haz clic en el icono para volver o pulsa el botón derecho y elige **Salir** para cerrar Myna. Si desactivas la opción, la X cierra la aplicación.
- **Buscar versiones al iniciar** consulta el último release estable de GitHub. Si hay una versión más reciente, puedes aceptar la descarga y el reinicio o aplazarlos. También puedes pulsar **Buscar actualización**. El ejecutable comprueba el SHA-256 y guarda la versión anterior como `Myna-*.bak` en la misma carpeta. Desde el código fuente, la búsqueda manual abre la página de releases.

Los ajustes, modelos y portadas se guardan en `%LOCALAPPDATA%\MynaSTT`. Las claves escritas en la interfaz se guardan en `config.json` en texto plano. Evita compartirlo. Si el arranque falla, revisa `%LOCALAPPDATA%\MynaSTT\inicio.log` si se ha generado.

## Ejecutar desde el código

1. Descarga o clona el proyecto:

   ```bash
   git clone https://github.com/MikeTrollYT/Myna.git
   cd Myna
   ```

2. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

3. Ejecuta la aplicación:

   ```bash
   python myna.py
   ```

## Compilar y comprobar el EXE

Desde PowerShell, en la raíz del proyecto con Python 3.12 x64, usa un entorno virtual limpio.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-windows.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath dist\1.0.0 Myna.spec
$prueba = Start-Process .\dist\1.0.0\Myna.exe -ArgumentList '--self-test' -Wait -PassThru
$prueba.ExitCode
```

La prueba devuelve 0 si se pueden cargar la interfaz, el audio y el detector de voz. Para comprobar también la transcripción local con el modelo `base` ya descargado, añade la ruta del audio como segundo argumento, por ejemplo `-ArgumentList '--self-test','docs/public/audio/voz-myna.mp3'`. La prueba no usa la API de Fish Audio ni graba el micrófono.

## Claves y tokens

La clave de Fish Audio es obligatoria y el token de Hugging Face es opcional. Puedes introducirlos en **Ajustes** o usar variables de entorno.

| Clave | Dónde conseguirla | ¿Obligatoria? | Variable de entorno |
| --- | --- | --- | --- |
| **API de Fish Audio** | [fish.audio/es/app/api-keys](https://fish.audio/es/app/api-keys/) | Sí | `FISH_API_KEY` |
| **Token de Hugging Face** | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) | No, pero acelera la descarga de modelos | `HF_TOKEN` |

## Cómo se usa

### 1. Configuración inicial

Abre **Ajustes** y revisa estos apartados.

| Sección | Qué hacer |
| --- | --- |
| **Fish Audio** | Pega tu clave API. El modelo por defecto es `s3-pro-free`. |
| **Dispositivos de audio** | Elige tu **micrófono** de entrada y como **salida** el cable virtual (por ejemplo, *CABLE Input*). Si conectas algo nuevo, pulsa *Actualizar lista*. |
| **Autoescucha** | Actívala si quieres oír también lo que se genera, y elige tus auriculares o altavoces. |
| **Entrada de voz** | Cambia la tecla para hablar con *Cambiar* y ajusta la **sensibilidad**. Con la app iniciada, el medidor te ayuda a colocar el umbral por encima del ruido de fondo. |
| **Controles de audio** | Opcionales: normalización de volumen y de texto. *Restablecer a normal* las desactiva. |
| **Reconocimiento de voz (Whisper)** | Elige el modelo y, si quieres, pega tu token de Hugging Face. |

Los ajustes se guardan solos.

### 2. Elegir una voz

Pulsa **Elegir voz** en la ventana principal para abrir la **Biblioteca de voces**.

- **+ Añadir voz**: escribe un nombre y pega el **ID o el enlace** de la voz de Fish Audio. Se guarda en la biblioteca con su foto.
- **Usar**: activa esa voz. La voz en uso se marca con **● EN USO**.
- **✕**: elimina la voz de la biblioteca.
- La **Voz por defecto** usa la referencia de Fish Audio incluida en Myna.

Las voces se muestran en cuadritos que se reorganizan solos según el ancho de la ventana.

### 3. Hablar

1. En la ventana principal pulsa **Iniciar**. La primera vez se descargará el modelo Whisper elegido y verás una barra de progreso.
2. Mantén pulsada la **tecla para hablar** o el **micrófono amarillo** y di lo que quieras.
3. Suelta la tecla. La voz de IA dirá el texto por la salida configurada.
4. Pulsa **Detener** cuando termines.

### 4. Usarlo en otras aplicaciones

Para que Discord, OBS, juegos o videollamadas oigan la voz de IA:

1. En Myna STT, elige como **salida** el cable virtual (*CABLE Input*).
2. En la otra aplicación, elige como **micrófono** el otro extremo del cable (*CABLE Output*).
3. Activa la **autoescucha** para oír tú mismo lo que se envía.

### 5. Probar sin hablar

En la ventana principal, escribe un texto debajo de la voz activa y pulsa **Probar voz** (o `Ctrl + Enter` desde el campo de texto) para comprobar la voz y la salida de audio. Si el texto no termina en `.`, `?` o `!`, se añade automáticamente un punto antes de enviarlo a Fish Audio. Myna reutiliza la sesión HTTP entre frases y reproduce PCM por bloques de 1024 bytes. Con `s3-pro-free` solicita latencia equilibrada y con `s3-pro` solicita latencia baja. El modelo elegido se conserva.

En **Actividad**, el tiempo del primer bloque se mide desde el envío de la petición hasta la primera escritura en la salida de audio. No incluye el reconocimiento de Whisper ni el retardo posterior del dispositivo.

## Modelos Whisper

| Modelo | Velocidad | Precisión |
| --- | --- | --- |
| `base` | Muy rápida | Básica |
| `small` | Rápida | Buena (por defecto) |
| `medium` | Media | Muy buena |
| `large-v3-turbo` | Más lenta | La mejor |

Se descargan desde Hugging Face a la carpeta `models/` la primera vez que se usan. Si la descarga se corta o la cancelas, continúa por donde iba.

## Estructura del proyecto

```
.
├── fonts/
├── img/
├── .gitignore
├── README.md
├── estilos.py
├── myna.py
├── launcher.py
├── actualizaciones.py
├── test_actualizaciones.py
├── version_windows.txt
├── Myna.spec
├── test_myna.py
├── requirements-windows.txt
└── requirements.txt
```

## Tecnologías

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper): reconocimiento de voz local
- [Fish Audio](https://fish.audio): síntesis de voz con IA
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter): interfaz gráfica
- [sounddevice](https://python-sounddevice.readthedocs.io/): audio
- [keyboard](https://github.com/boppreh/keyboard): tecla global para hablar
