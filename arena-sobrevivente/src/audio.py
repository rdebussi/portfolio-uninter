import pygame

try:
    import numpy as np
    _HAS_NUMPY = True
except Exception:
    _HAS_NUMPY = False

SAMPLE_RATE = 44100


class Audio:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        if not _HAS_NUMPY:
            return
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(32)
            self._build_sounds()
            self.enabled = True
        except Exception:
            self.enabled = False

    def _wave(self, freq, dur, wave="sine", sweep=0.0):
        n = max(1, int(SAMPLE_RATE * dur))
        t = np.linspace(0, dur, n, endpoint=False)
        f = freq + sweep * t
        phase = 2 * np.pi * f * t
        if wave == "sine":
            w = np.sin(phase)
        elif wave == "square":
            w = np.sign(np.sin(phase))
        elif wave == "saw":
            w = 2.0 * (t * freq - np.floor(0.5 + t * freq))
        elif wave == "noise":
            w = np.random.uniform(-1.0, 1.0, n)
        else:
            w = np.sin(phase)
        return w

    def _tone(self, freq, dur, vol=0.35, wave="sine", sweep=0.0, decay=True):
        w = self._wave(freq, dur, wave, sweep)
        n = w.shape[0]
        t = np.linspace(0, 1, n, endpoint=False)
        env = np.exp(-4.0 * t) if decay else np.ones(n)
        atk = max(1, int(0.004 * SAMPLE_RATE))
        env[:atk] *= np.linspace(0, 1, atk)
        samples = (w * env * vol)
        return self._to_sound(samples)

    def _chord(self, notes, vol=0.3, wave="sine", gap=0.0):
        parts = []
        for freq, dur in notes:
            w = self._wave(freq, dur, wave)
            n = w.shape[0]
            t = np.linspace(0, 1, n, endpoint=False)
            env = np.exp(-3.5 * t)
            atk = max(1, int(0.004 * SAMPLE_RATE))
            env[:atk] *= np.linspace(0, 1, atk)
            parts.append(w * env * vol)
            if gap > 0:
                parts.append(np.zeros(int(SAMPLE_RATE * gap)))
        samples = np.concatenate(parts) if parts else np.zeros(1)
        return self._to_sound(samples)

    def _to_sound(self, samples):
        samples = np.clip(samples, -1.0, 1.0)
        audio = (samples * 32767).astype(np.int16)
        stereo = np.ascontiguousarray(np.column_stack((audio, audio)))
        return pygame.sndarray.make_sound(stereo)

    def _build_sounds(self):
        self.sounds = {
            "shoot":      self._tone(720, 0.08, vol=0.18, wave="square", sweep=-2600),
            "enemy_hit":  self._tone(380, 0.05, vol=0.15, wave="noise"),
            "enemy_die":  self._tone(180, 0.22, vol=0.30, wave="saw", sweep=-220),
            "player_hurt":self._tone(180, 0.30, vol=0.40, wave="square", sweep=-260),
            "pickup":     self._tone(600, 0.16, vol=0.30, wave="sine", sweep=1800),
            "wave":       self._chord([(440, 0.10), (660, 0.14)], vol=0.28, wave="square"),
            "win":        self._chord([(523, 0.14), (659, 0.14), (784, 0.14), (1046, 0.28)], vol=0.32, wave="square"),
            "lose":       self._chord([(330, 0.22), (262, 0.22), (196, 0.40)], vol=0.34, wave="saw"),
        }

    def play(self, name):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            try:
                snd.play()
            except Exception:
                pass
