"""Medición local de energía con ventanas de unos 25 ms."""
from array import array
import json
from math import sqrt
from statistics import median


def levels(audio):
    samples = array('h', audio.get_raw_data(convert_width=2))
    size = max(1, audio.sample_rate // 40)
    return [sqrt(sum(x*x for x in samples[i:i+size]) / size)
            for i in range(0, len(samples) - size + 1, size)]


def noise_floor(audio):
    values = sorted(levels(audio))
    if not values or values[-1] == 0:
        raise ValueError("El micrófono solo entrega ceros. Comprueba si está silenciado.")
    return values[int(len(values) * 0.8)]


def speech_level(audio, noise):
    values = [v for v in levels(audio) if v > max(30, noise * 2)]
    if len(values) < 12:
        raise ValueError("No se distinguió suficiente voz del ruido. Acércate y repite la prueba.")
    return median(values)


def threshold(noise, speech=None):
    # Leave room for weak syllables, without letting a loud phrase raise the gate.
    margin = max(40, noise * 0.8)
    if speech is not None:
        margin = min(margin, max(12, (speech - noise) / 3))
    return round(noise + margin)


def load_level(path, device):
    if not path or not path.is_file():
        return None
    try:
        profile = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(profile, dict) and profile.get("device") == device:
            value = profile.get("speech")
            if type(value) in (int, float) and 0 < value <= 32768:
                return value
    except (ValueError, OSError):
        pass
    return None


def calibrate(settings, path):
    import speech_recognition as sr
    from .microphone_selection import resolve_input

    index, description = resolve_input(settings)
    device = description.rsplit(" · ", 1)[0]
    print(f"Micrófono seleccionado: {description}")
    print("Prueba local. Solo se guardarán el dispositivo y los niveles de sonido.")
    recorder = sr.Recognizer()
    input("Pulsa Enter y guarda silencio durante dos segundos. ")
    mic = sr.Microphone(device_index=index)
    with mic as source:
        noise = noise_floor(recorder.record(source, duration=2))
    measurements = []
    for phrase in ("dime la hora", "cuéntame un chiste", "abre YouTube"):
        input(f'Pulsa Enter y, cuando veas HABLA, di «{phrase}». ')
        with mic as source:
            print("HABLA (4 segundos)", flush=True)
            sample = recorder.record(source, duration=4)
        measurements.append(speech_level(sample, noise))
        print(f"Nivel de voz: {measurements[-1]:.0f}")
    speech = median(measurements)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(device=device, noise=noise, speech=speech)), encoding="utf-8")
    temp.replace(path)
    print(f"Perfil guardado. Ruido {noise:.0f}, voz {speech:.0f}, umbral {threshold(noise, speech)}.")
