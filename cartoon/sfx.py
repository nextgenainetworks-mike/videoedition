"""Procedural (synthesized) sound effects + mix under the narration. No samples, no downloads."""
import math
import subprocess
import numpy as np
from scipy import signal

SR = 44100


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.01, r=0.3, d=None):
    t = np.arange(n) / SR
    d = d or n / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / max(r, 1e-4))
    return e


def _bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], "band")
    return signal.lfilter(b, a, x)


def _lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def _hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def saw(f, t):
    return 2 * ((f * t) % 1) - 1


R = np.random.default_rng(3)


def noise(d):
    return R.standard_normal(int(d * SR))


def whoosh(d=0.45):
    n = noise(d)
    t = _t(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    lo = _bp(n, 300, 1200) * np.clip(1 - t / d * 1.6, 0, 1)
    hi = _bp(n, 1200, 5000) * np.clip(t / d * 1.4, 0, 1)
    return (lo + hi) * env * 0.6


def hit():
    t = _t(0.6)
    f = 70 + 80 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    x += _hp(noise(0.6), 2000) * np.exp(-t * 60) * 0.4
    return x


def chime(base=880, d=1.4):
    t = _t(d)
    x = sum(a * np.sin(2 * np.pi * base * k * t) * np.exp(-t * (2.5 + k)) for k, a in ((1, 1), (2.01, 0.5), (3.0, 0.3), (4.2, 0.15)))
    return x * np.minimum(t / 0.004, 1) * 0.5


def glint():
    return chime(2400, 0.5) * 0.6


def pop():
    t = _t(0.1)
    f = 300 + 6000 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)


def sting(low=False):
    d = 1.6 if low else 1.0
    t = _t(d)
    fs = (110, 116.5, 164.8) if low else (220, 233.1, 311.1, 466)
    x = sum(saw(f, t) for f in fs) / len(fs)
    x = _lp(x, 900 if low else 2500)
    a = 0.25 if low else 0.01
    return x * np.minimum(t / a, 1) * np.exp(-t * (1.5 if low else 3.2)) * 0.8


def waves(d=3.0):
    t = _t(d)
    x = _lp(noise(d), 700) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 2.6 - 1.5)) * 1.5
    return x * np.minimum(t / 0.6, 1) * np.minimum((d - t) / 0.8, 1)


def creak():
    t = _t(0.7)
    f = 140 + 40 * np.sin(2 * np.pi * 3 * t) + 10 * R.standard_normal(len(t)).cumsum() / 200
    x = saw(1, np.cumsum(f) / SR)
    return _bp(x, 200, 1600) * np.sin(np.pi * t / 0.7) * 0.5


def bell(d=3.0, base=330):
    t = _t(d)
    parts = ((0.5, 0.6), (1, 1), (1.19, 0.6), (1.56, 0.4), (2.0, 0.35), (2.74, 0.25), (3.76, 0.15))
    x = sum(a * np.sin(2 * np.pi * base * p * t) * np.exp(-t * (0.9 + p * 0.6)) for p, a in parts)
    return x * np.minimum(t / 0.003, 1) * 0.35


def door():
    return np.concatenate([creak()[: int(0.4 * SR)] * 0.6, hit()[: int(0.4 * SR)]])


def buzz(d=1.4):
    t = _t(d)
    f = 560 + 40 * np.sin(2 * np.pi * 7 * t) + 30 * np.sin(2 * np.pi * 0.8 * t)
    x = saw(1, np.cumsum(f) / SR)
    x = _bp(x, 400, 4000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    return x * np.minimum(t / 0.2, 1) * np.minimum((d - t) / 0.2, 1) * 0.35


def slap():
    t = _t(0.15)
    return _hp(noise(0.15), 1200) * np.exp(-t * 45)


def heartbeat():
    t = _t(0.25)
    th = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18)
    out = np.zeros(int(0.6 * SR))
    out[: len(th)] += th
    out[int(0.22 * SR): int(0.22 * SR) + len(th)] += th * 0.7
    return out


def drip():
    t = _t(0.15)
    f = 1400 * np.exp(-t * 10) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25)


def trumpet():
    out = []
    for f, d in ((392, 0.18), (523, 0.18), (659, 0.4)):
        t = _t(d)
        x = _lp(saw(f, t) + 0.4 * saw(2 * f, t), 2500) * np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.03, 1)
        out.append(x)
    return np.concatenate(out) * 0.35


def jungle(d=2.4):
    x = _bp(noise(d), 3000, 7000) * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * _t(d)))
    for k in range(5):
        st = int(R.uniform(0, d - 0.3) * SR)
        t = _t(0.18)
        f = R.uniform(1800, 3200) + 1500 * np.sin(np.pi * t / 0.18)
        x[st:st + len(t)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18) * 0.35
    return x


def fan(d=2.2):
    t = _t(d)
    return _lp(noise(d), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t)) * 0.8 + 0.15 * np.sin(2 * np.pi * 60 * t)


def drop():
    return hit() * 0.5 + np.concatenate([np.zeros(int(0.08 * SR)), slap()[: int(0.12 * SR)] * 0.5, np.zeros(int(0.4 * SR))])[: len(hit())]


def wind(d=2.6):
    t = _t(d)
    x = _bp(noise(d), 200, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 1.7) ** 2)
    return x * np.minimum(t / 0.5, 1) * np.minimum((d - t) / 0.5, 1) * 1.2


def cough():
    out = np.zeros(int(0.7 * SR))
    for st in (0.0, 0.3):
        t = _t(0.2)
        x = _bp(noise(0.2), 300, 1800) * np.exp(-t * 14)
        out[int(st * SR): int(st * SR) + len(x)] += x
    return out


def bark():
    t = _t(0.18)
    f = 520 * np.exp(-t * 3)
    x = saw(1, np.cumsum(f) / SR)
    x = _bp(x, 600, 2600) * np.minimum(t / 0.01, 1) * np.exp(-t * 14)
    return np.concatenate([x, np.zeros(int(0.08 * SR)), x * 0.8])


def sled(d=2.0):
    t = _t(d)
    return _bp(noise(d), 2500, 8000) * 0.4 * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * t)) * np.minimum(t / 0.2, 1) * np.minimum((d - t) / 0.3, 1)


def scribble(d=1.2):
    x = np.zeros(int(d * SR))
    for k in range(8):
        st = int(k * d / 8 * SR)
        t = _t(0.11)
        x[st:st + len(t)] += _bp(noise(0.11), 2000, 6000) * np.sin(np.pi * t / 0.11) * 0.5
    return x


def crack():
    t = _t(0.8)
    return _hp(noise(0.8), 1500) * np.exp(-t * 50) + _lp(noise(0.8), 120) * np.exp(-t * 5) * 1.5


def choir(d=2.4):
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 5 * t)) for f in (220, 277.2, 329.6, 440))
    return x / 4 * np.minimum(t / 0.8, 1) * np.minimum((d - t) / 0.6, 1) * 0.6


SFX = dict(whoosh=whoosh, hit=hit, chime=chime, glint=glint, pop=pop, sting=sting, sting_low=lambda: sting(True), waves=waves, creak=creak,
           bell=bell, door=door, buzz=buzz, slap=slap, heartbeat=heartbeat, drip=drip, trumpet=trumpet, jungle=jungle, fan=fan, drop=drop,
           wind=wind, cough=cough, bark=bark, sled=sled, scribble=scribble, crack=crack, choir=choir)
LEVEL = dict(whoosh=0.5, hit=0.9, chime=0.45, glint=0.4, pop=0.4, sting=0.55, sting_low=0.6, waves=0.35, creak=0.3, bell=0.5, door=0.5, buzz=0.35,
             slap=0.5, heartbeat=0.8, drip=0.4, trumpet=0.35, jungle=0.4, fan=0.3, drop=0.6, wind=0.35, cough=0.5, bark=0.45, sled=0.35,
             scribble=0.4, crack=0.7, choir=0.4)
PEAK_ALIGN = {"hit", "pop", "sting", "slap", "crack", "drop", "bark", "glint", "chime", "bell", "heartbeat", "drip"}


def load_voice(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def mix(events, voice_path, total_s, out_wav):
    """events: [(time_s, name)]. Impact sounds have their peak aligned to the event time; ducked under the voice."""
    n = int(total_s * SR) + SR
    bus = np.zeros(n)
    for t0, name in events:
        x = SFX[name]()
        x = x / (np.abs(x).max() + 1e-9) * LEVEL[name]
        off = int(np.argmax(np.abs(x))) if name in PEAK_ALIGN else int(0.25 * len(x)) if name == "whoosh" else 0
        st = int(t0 * SR) - off
        a, b = max(st, 0), min(st + len(x), n)
        if b > a:
            bus[a:b] += x[a - st:b - st]
    v = load_voice(voice_path)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    env = np.abs(signal.hilbert(_lp(v, 50))) if False else _lp(np.abs(v), 8)
    env = env / (env.max() + 1e-9)
    duck = 1 - 0.55 * np.clip(env * 3, 0, 1)
    out = v * 0.95 + bus * 0.42 * duck
    out = out / max(1.0, np.abs(out).max() / 0.97)
    pcm = (out[: int(total_s * SR)] * 32767).astype(np.int16)
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return out_wav
