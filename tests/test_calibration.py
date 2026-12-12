from array import array
import json
import pytest
from speech_recognition import AudioData
from asistente.infrastructure.voice.calibration import load_level, noise_floor, speech_level, threshold


def sample(frames):
    return AudioData(array('h', (x for x in frames for _ in range(400))).tobytes(), 16000, 2)


def test_noise_ignores_short_click_and_rejects_muted_input():
    assert noise_floor(sample([25] * 78 + [3000, 2000])) == 25
    with pytest.raises(ValueError):
        noise_floor(sample([0] * 80))


def test_voice_profile_separates_quiet_speech_from_background():
    voice = speech_level(sample([15] * 40 + [54] * 25 + [3000]), 15)
    assert 15 < threshold(15, voice) < voice
    with pytest.raises(ValueError):
        speech_level(sample([15] * 80 + [500]), 15)


def test_profile_ignores_other_microphones_and_corruption(tmp_path):
    path = tmp_path / 'profile.json'
    path.write_text(json.dumps(dict(device='AMD', speech=345)))
    assert load_level(path, 'AMD') == 345
    assert load_level(path, 'USB') is None
    path.write_text('{')
    assert load_level(path, 'AMD') is None
