# Asistente de voz para Windows

**Modo actual: comandos directos, sin decir Navi.** En `config.json`,
`require_wake_word` está en `false`. Di “abre YouTube”, “cuéntame un chiste”
o “qué hora es”. El asistente procesará las frases que escuche mientras esté
abierto. El borrado sigue exigiendo confirmación. Para recuperar el comportamiento
con palabra de activación descrito en los ejemplos siguientes, cambia ese valor
a `true` y reinicia.

Proyecto en Python basado en `Roadmap_Asistente_de_Voz.docx`. Esta entrega implementa las funcionalidades de los sprints **0 a 4** y prepara la instalación y aceptación del **sprint 5**. Incluye programas, juegos configurados y archivos con papelera. La validación en otra PC, el video y el reconocimiento con la voz del usuario siguen pendientes. Consulta [acciones y portabilidad](docs/sprints-4-5.md).

## Arrancar en esta computadora

Abre PowerShell en esta carpeta y ejecuta:

```powershell
.\scripts\start.ps1
```

Espera a que aparezca `Escuchando…` y di **“Navi, abre YouTube”**. También puedes decir “Navi”, esperar “Te escucho” y dar el comando dentro de 8 segundos. Termina con “Navi, salir” o `Ctrl+C`.

Para probar sin micrófono, escribe comandos sin decir Navi:

```powershell
.\scripts\start.ps1 -Text
```

Para una demostración sin abrir navegador ni reproducir sonido:

```powershell
.\scripts\start.ps1 -Text -DryRun
```

Si PowerShell bloquea el script, puedes iniciar directamente, sin cambiar políticas del sistema:

```powershell
.\.venv\Scripts\python.exe -m asistente.main
```

## Instalar en otra PC

Requisitos: Windows 10/11, Python **3.11 o 3.12 de 64 bits**, micrófono y salida de audio. Instala Python desde [python.org](https://www.python.org/downloads/windows/), incluyendo pip. Luego, desde la raíz:

```powershell
.\scripts\install.ps1
.\scripts\start.ps1
```

Si `python` abre Microsoft Store o no se encuentra, pasa la ubicación de tu instalación:

```powershell
.\scripts\install.ps1 -Python 'C:\ruta\a\python.exe'
```

El instalador crea `.venv` y registra el paquete local. No requiere activar el entorno ni modificar la política global de PowerShell. No copies `.venv` entre computadoras: recréalo con el script. El entorno preparado durante el desarrollo utiliza Python 3.12 del runtime de Codex; si ese runtime cambia o se elimina, recréalo con tu instalación normal de Python.

Para pruebas y reconocimiento offline:

```powershell
.\scripts\install.ps1 -Dev -Offline
```

## Comandos

En modo voz antepone la palabra de activación configurada (por defecto `navi`).

| Comando | Resultado |
| --- | --- |
| abre youtube / abrir youtube | Abre YouTube |
| abre google | Abre Google |
| busca en google café & té | Busca el texto conservando símbolos y tildes |
| busca C++ | Búsqueda breve |
| cuéntame un chiste | Chiste aleatorio del JSON |
| qué hora es | Hora local de Windows |
| tararea / toca una melodía | Reproduce la melodía. También acepta «área» y «tarea» como comandos completos. |
| ayuda | Enumera las opciones |
| salir / adiós | Detiene el asistente |

No interpreta lenguaje libre ni ejecuta instrucciones arbitrarias. Una frase como “abre youtube y borra archivos” no coincide con el comando de abrir YouTube.

## Google y Vosk

El valor inicial `recognition.engine = "google"` usa [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) y necesita internet. No requiere configurar una API de pago, pero su servicio gratuito no garantiza disponibilidad. **Los fragmentos capturados se envían a Google antes de detectar “Navi”**: la activación se comprueba sobre la transcripción, no con un detector local de palabra clave. La aplicación no guarda grabaciones del micrófono ni transcripciones en disco.

Para reconocimiento local utiliza [Vosk](https://alphacephei.com/vosk/). Instala su dependencia y descarga el [modelo oficial pequeño en español](https://alphacephei.com/vosk/models), `vosk-model-small-es-0.42` (39 MB, Apache 2.0):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-offline.txt
.\scripts\download_model.ps1
.\scripts\start.ps1 -Engine vosk
```

También puedes cambiar `recognition.engine` a `vosk` en `config.json`. El modelo se descarga una vez y queda en `models/`, ignorado por Git. Con Vosk, el reconocimiento y la voz funcionan sin internet; abrir páginas y hacer búsquedas sigue necesitando conexión. No hay cambio automático de Vosk a Google para evitar enviar audio inesperadamente.

La elección definitiva depende de tu acento y tu micrófono. Repite cinco veces “Navi, abre YouTube” y “Navi, busca en Google recetas de arepas” con cada motor. Compara aciertos y demora, primero en silencio y luego con ruido. Las pruebas con audio sintético no sustituyen esa comparación.

## Configuración y diagnóstico

Para calibrar el micrófono, cierra el asistente y ejecuta
`.\scripts\start.ps1 -Calibrate`. Sigue las indicaciones en silencio y luego
pronuncia las tres frases a tu distancia habitual. La prueba funciona sin red y
no ejecuta las órdenes. Guarda solo el dispositivo y los niveles en
`personal/microphone.json`, fuera de Git. Si una muestra falla, se conserva
el perfil anterior. Para volver al ajuste automático, retira ese archivo.

Cada arranque mide dos segundos de ruido ambiente. Guarda silencio hasta ver
“Escuchando…”. El umbral se mantiene fijo durante la sesión. Si cambia mucho
el ruido, reinicia. Usa `.\scripts\start.ps1 -DebugVoice` para ver si se cargó
el perfil. Esta prueba ajusta la sensibilidad, sin entrenar el modelo de idioma.

`wake_aliases: ["navy"]` permite activar Navi cuando el reconocedor transcribe
su nombre como “navy”. Se comparan palabras completas; “vi”, “me vi” y “happy”
no activan el asistente. Estos alias no corrigen fallos de red o de transcripción.

En esta laptop `recognition.microphone_name` selecciona `Microphone Array`, el
micrófono integrado AMD. Se configuró `microphone_api: "MME"` como prueba ante la distorsión reportada con WASAPI; la calidad audible aún requiere validación. El dispositivo elegido se muestra
al arrancar. La selección por nombre tolera cambios de índice al conectar audífonos.
En otra PC, cambia el nombre o usa `null` para seguir el predeterminado de Windows.
`microphone_index` y `--microphone` tienen prioridad si se especifican. Si el nombre
no existe, se muestra un error en lugar de elegir otro micrófono silenciosamente.
Reinicia el asistente después de cambiar la configuración o el dispositivo.

`config.json` contiene palabra clave, ventana de activación, idioma, índice del micrófono, tiempos máximos, voz y sitios. `programs` y `games` contienen nombres y rutas de ejecutables; `allowed_folder` limita las acciones de archivos. Los comandos nuevos se detallan en [sprints 4 y 5](docs/sprints-4-5.md). Las rutas relativas del modelo se resuelven respecto al archivo de configuración. Los recursos de la aplicación se resuelven respecto al proyecto, independientemente del directorio actual.

Puedes copiar la configuración a `config.local.json` (ignorado por Git) y pasar `--config config.local.json`.

```powershell
.\.venv\Scripts\python.exe -m asistente.main --check
.\.venv\Scripts\python.exe -m asistente.main --list-microphones
.\.venv\Scripts\python.exe -m asistente.main --list-voices
.\.venv\Scripts\python.exe -m asistente.main --command 'qué hora es' --mute
```

Si no capta audio, revisa Configuración de Windows > Privacidad y seguridad > Micrófono > Permitir que aplicaciones de escritorio accedan al micrófono. Elige un índice de entrada de `--list-microphones`; algunos índices enumerados corresponden a salidas. Guarda silencio durante la calibración inicial y prueba cerca del micrófono.

La voz usa [pyttsx3](https://pypi.org/project/pyttsx3/) y SAPI de Windows. Se elige una voz española instalada; si falta, se avisa y usa la predeterminada. Puedes instalar español desde Configuración > Hora e idioma > Voz y volver a iniciar. `voice_id` permite fijar un identificador de `--list-voices`. Si falla el motor de voz, se mantiene la respuesta por texto. `--mute` silencia la voz; `--dry-run` también simula la melodía y el navegador.

Los registros están en `logs/asistente.log`, con rotación de 1 MB y tres copias. No se guardan comandos ni consultas, aunque una excepción de terceros podría incluir información de su contexto. Los fallos de red se muestran en consola y la escucha vuelve a intentarlo con una pausa. Si se desconecta el micrófono, la sesión termina con error para que puedas corregirlo y reiniciar.

La escucha corre en un hilo; las acciones y SAPI se ejecutan en el principal. Se pausa la captura durante las respuestas y la melodía para reducir la realimentación. No es un servicio de Windows: mantén abierta la consola. La bandeja y el personaje corresponden a sprints posteriores.

## Estructura y extensión

```text
src/asistente/
  domain/           Entidades y puertos (Protocol), sin dependencias externas
  application/      Normalización, router, activación y casos de uso
  infrastructure/   JSON, logs, micrófono, Google/Vosk, SAPI y navegador
  main.py           Composición, registro de comandos y consola
data/               Frases y chistes editables
assets/sounds/      Melodía original incluida
scripts/            Instalación, arranque, modelo y diagnóstico
tests/              Pruebas sin micrófono ni red
```

Para añadir un comando, crea un caso de uso en `application/use_cases/` que reciba puertos y devuelva `CommandResult`. Regístralo en `build_service()` en `main.py`:

```python
router.register(("saluda", "di hola"), Saludar())
```

Si recibe un argumento, usa `parameterized=True`; el router pasa el resto de la frase sin eliminar sus tildes ni símbolos. Los alias sí se normalizan. Los alias duplicados se rechazan. El dominio y la aplicación no importan librerías de audio, navegador ni adaptadores. Los puertos se agruparon en `domain/ports.py` y los casos de uso afines en módulos cortos; se respeta la dirección de dependencias del roadmap.

## Verificación

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

Prueba opcional de hardware y audio sintético (requiere Vosk y modelo):

```powershell
.\.venv\Scripts\python.exe scripts\verify_audio.py
# Además envía solo el WAV sintético de prueba a Google:
.\.venv\Scripts\python.exe scripts\verify_audio.py --google
```

Ese diagnóstico abre brevemente el micrófono y descarta sus muestras; guarda únicamente una frase sintetizada en `logs/synthetic_test.wav`. Comprueba síntesis, transcripción y ciclo de vida del hilo. No certifica que tu voz se reconozca ni que escuches bien los altavoces.

Consulta `docs/estado.md` para los resultados de esta entrega y la prueba manual pendiente. No se ha publicado en GitHub ni creado un ejecutable. La instalación en otra PC y el video de demo siguen siendo tareas del sprint 5.
