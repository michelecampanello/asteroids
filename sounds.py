"""Effetti sonori in stile arcade, sintetizzati all'avvio (nessun file audio)."""

import math
import random
from array import array

import pygame

_SAMPLE_RATE = 22050
_THRUST_CHANNEL = 0  # canale riservato al motore, che suona in loop

_sounds: dict[str, pygame.mixer.Sound] = {}
_muted = False


def _to_sound(samples: list[float], volume: float) -> pygame.mixer.Sound:
    # Normalizza i campioni e li converte in interi a 16 bit
    peak = max(abs(sample) for sample in samples)
    data = array("h", (int(sample / peak * 32767) for sample in samples))
    sound = pygame.mixer.Sound(buffer=data.tobytes())
    sound.set_volume(volume)
    return sound


def _sweep(start_hz: float, end_hz: float, seconds: float) -> list[float]:
    """Onda quadra che scivola da una frequenza all'altra, sfumando."""
    count = int(_SAMPLE_RATE * seconds)
    samples = []
    phase = 0.0
    for i in range(count):
        progress = i / count
        phase += (start_hz + (end_hz - start_hz) * progress) / _SAMPLE_RATE
        samples.append((1 if phase % 1 < 0.5 else -1) * (1 - progress) ** 2)
    return samples


def _noise(seconds: float, cutoff_hz: float) -> list[float]:
    """Rumore filtrato: più basso è il taglio, più il suono è cupo."""
    smoothing = 1 - math.exp(-2 * math.pi * cutoff_hz / _SAMPLE_RATE)
    samples = []
    value = 0.0
    for _ in range(int(_SAMPLE_RATE * seconds)):
        value += smoothing * (random.uniform(-1, 1) - value)
        samples.append(value)
    return samples


def _explosion(seconds: float, cutoff_hz: float) -> list[float]:
    samples = _noise(seconds, cutoff_hz)
    count = len(samples)
    return [sample * (1 - i / count) ** 3 for i, sample in enumerate(samples)]


def _engine_loop(seconds: float) -> list[float]:
    samples = _noise(seconds, 200)
    # Fonde la coda con l'inizio, così il loop non produce "click"
    fade = len(samples) // 5
    tail = samples[-fade:]
    body = samples[:-fade]
    for i in range(fade):
        mix = i / fade
        body[i] = body[i] * mix + tail[i] * (1 - mix)
    return body


def pre_init_sounds() -> None:
    """Da chiamare prima di pygame.init(): mono, 16 bit, bassa latenza."""
    pygame.mixer.pre_init(_SAMPLE_RATE, -16, 1, 256, allowedchanges=0)


def load_sounds() -> None:
    if not pygame.mixer.get_init():
        print("Audio non disponibile: si gioca senza suoni")
        return
    pygame.mixer.set_num_channels(16)
    pygame.mixer.set_reserved(_THRUST_CHANNEL + 1)
    _sounds.update(
        {
            "shoot": _to_sound(_sweep(900, 200, 0.15), 0.12),
            "explosion_1": _to_sound(_explosion(0.3, 2500), 0.3),
            "explosion_2": _to_sound(_explosion(0.45, 1200), 0.4),
            "explosion_3": _to_sound(_explosion(0.7, 500), 0.5),
            "player_hit": _to_sound(_explosion(1.0, 300), 0.8),
            "game_over": _to_sound(_sweep(400, 60, 1.2), 0.2),
            "thrust": _to_sound(_engine_loop(1.0), 0.25),
        }
    )


def play(name: str) -> None:
    if name in _sounds and not _muted:
        _sounds[name].play()


def set_thrust(active: bool) -> None:
    if not _sounds:
        return
    channel = pygame.mixer.Channel(_THRUST_CHANNEL)
    if active and not _muted:
        if not channel.get_busy():
            channel.play(_sounds["thrust"], loops=-1)
    elif channel.get_busy():
        channel.stop()


def toggle_mute() -> None:
    global _muted
    _muted = not _muted
    if _muted and _sounds:
        pygame.mixer.stop()


def is_muted() -> bool:
    return _muted
