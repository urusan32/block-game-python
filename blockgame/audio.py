"""Chiptune music and sound effects, synthesized in code (square + triangle waves).

All melodies here are original compositions for Block Game.
"""

from array import array

NOTE_SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi_number(name):
    """'A4' -> 69, 'C#5' -> 73, 'Bb3' -> 58."""
    semis = NOTE_SEMITONES[name[0]]
    i = 1
    while name[i] in "#b":
        semis += 1 if name[i] == "#" else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + semis


def frequency(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def parse_track(text):
    """'A4:0.5 R:1 C5:2' -> [(69, 0.5), (None, 1), (72, 2)]  (lengths in beats)."""
    notes = []
    for token in text.split():
        name, beats = token.split(":")
        notes.append((None if name == "R" else midi_number(name), float(beats)))
    return notes


def square(duty):
    return lambda phase: 1.0 if phase < duty else -1.0


def triangle(phase):
    return 4.0 * abs(phase - 0.5) - 1.0


def render_voice(notes, bpm, rate, wave, volume, legato=0.88):
    seconds_per_beat = 60.0 / bpm
    total_beats = sum(beats for _, beats in notes)
    out = [0.0] * int(total_beats * seconds_per_beat * rate)
    attack = max(1, int(0.004 * rate))
    release = max(1, int(0.025 * rate))
    position = 0.0
    for midi, beats in notes:
        start = int(position * seconds_per_beat * rate)
        position += beats
        if midi is None:
            continue
        length = int(beats * seconds_per_beat * rate * legato)
        step = frequency(midi) / rate
        phase = 0.0
        for i in range(min(length, len(out) - start)):
            if i < attack:
                env = i / attack
            elif i > length - release:
                env = (length - i) / release
            else:
                env = 1.0
            out[start + i] += volume * env * wave(phase)
            phase += step
            if phase >= 1.0:
                phase -= 1.0
    return out


def mix(*voices):
    length = max(len(v) for v in voices)
    out = [0.0] * length
    for v in voices:
        for i, s in enumerate(v):
            out[i] += s
    return out


def render_effect(segments, rate):
    """segments: list of (start Hz, end Hz, seconds, wave, volume), played in order."""
    out = []
    for f0, f1, seconds, wave, volume in segments:
        n = int(seconds * rate)
        fade = max(1, min(n // 4, int(0.01 * rate)))
        phase = 0.0
        for i in range(n):
            f = f0 + (f1 - f0) * i / n
            env = min(1.0, i / fade, (n - i) / fade)
            out.append(volume * env * wave(phase))
            phase = (phase + f / rate) % 1.0
    return out


# --- music ---------------------------------------------------------------

GAME_BPM = 150
GAME_LEAD = """
A4:0.5 C5:0.5 E5:0.5 A5:0.5 G5:1 E5:1
F5:0.5 E5:0.5 D5:0.5 C5:0.5 D5:1 B4:1
C5:0.5 E5:0.5 G5:0.5 C6:0.5 B5:1 G5:1
A5:1.5 G5:0.5 E5:2
F5:0.5 A5:0.5 C6:0.5 A5:0.5 G5:0.5 E5:0.5 C5:1
D5:0.5 F5:0.5 A5:0.5 F5:0.5 E5:1 C5:1
B4:0.5 D5:0.5 E5:0.5 G#5:0.5 B5:1 G#5:1
A5:2 R:1 E5:1
"""
GAME_BASS_ROOTS = ["A2", "F2", "C3", "A2", "F2", "D2", "E2", "A2"]

MENU_BPM = 96
MENU_LEAD = """
E5:1 G5:1 C6:1.5 B5:0.5
A5:1 G5:1 E5:2
F5:1 A5:1 G5:1.5 E5:0.5
D5:3 R:1
E5:1 G5:1 C6:1 D6:1
E6:1.5 D6:0.5 C6:2
A5:1 F5:1 G5:1 B4:1
C5:3 R:1
"""
MENU_BASS_ROOTS = ["C3", "F2", "F2", "G2", "C3", "A2", "F2", "C3"]


def game_bass():
    notes = []
    for root in GAME_BASS_ROOTS:
        m = midi_number(root)
        notes += [(m, 0.5), (m + 12, 0.5)] * 4
    return notes


def menu_bass():
    notes = []
    for root in MENU_BASS_ROOTS:
        m = midi_number(root)
        notes += [(m, 1), (m + 7, 1), (m + 12, 1), (m + 7, 1)]
    return notes


def game_theme(rate):
    return mix(
        render_voice(parse_track(GAME_LEAD), GAME_BPM, rate, square(0.25), 0.16),
        render_voice(game_bass(), GAME_BPM, rate, triangle, 0.30, legato=0.8),
    )


def menu_theme(rate):
    return mix(
        render_voice(parse_track(MENU_LEAD), MENU_BPM, rate, square(0.5), 0.12),
        render_voice(menu_bass(), MENU_BPM, rate, triangle, 0.28, legato=0.95),
    )


# --- sound effects ---------------------------------------------------------

def _notes(names, seconds, wave, volume):
    return [(frequency(midi_number(n)),) * 2 + (seconds, wave, volume) for n in names]


def effects(rate):
    sq = square(0.5)
    thin = square(0.125)
    return {
        "move": render_effect([(620, 620, 0.025, thin, 0.18)], rate),
        "rotate": render_effect([(700, 1050, 0.045, sq, 0.16)], rate),
        "lock": render_effect([(160, 90, 0.07, triangle, 0.5)], rate),
        "clear": render_effect(_notes(["C6", "E6", "G6"], 0.05, sq, 0.2), rate),
        "clear4": render_effect(
            _notes(["C6", "E6", "G6", "C7", "E6", "G6", "C7"], 0.055, sq, 0.2)
            + _notes(["E7"], 0.2, sq, 0.2),
            rate,
        ),
        "levelup": render_effect(
            _notes(["G5", "A5", "B5", "D6"], 0.06, thin, 0.2) + _notes(["G6"], 0.18, thin, 0.2),
            rate,
        ),
        "gameover": render_effect(
            _notes(["E5", "C5", "A4", "F4"], 0.16, sq, 0.18)
            + _notes(["D4"], 0.5, triangle, 0.4),
            rate,
        ),
    }


# --- pygame playback -----------------------------------------------------

class Audio:
    """Plays the synthesized audio through pygame.mixer. Silent if no audio device."""

    def __init__(self):
        self.enabled = False
        self.current_track = None
        self.paused = False
        try:
            import pygame

            self.pygame = pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            rate, size, channels = pygame.mixer.get_init()
        except Exception:
            return
        if abs(size) != 16:
            return
        self.channels = channels
        pygame.mixer.set_num_channels(8)
        pygame.mixer.set_reserved(1)
        self.music_channel = pygame.mixer.Channel(0)
        self.effects = {name: self._sound(s) for name, s in effects(rate).items()}
        self.tracks = {"menu": self._sound(menu_theme(rate)), "game": self._sound(game_theme(rate))}
        self.enabled = True

    def _sound(self, samples):
        data = array("h", (int(max(-1.0, min(1.0, s)) * 30000) for s in samples))
        if self.channels == 2:
            stereo = array("h", bytes(len(data) * 4))
            stereo[0::2] = data
            stereo[1::2] = data
            data = stereo
        return self.pygame.mixer.Sound(buffer=data.tobytes())

    def play_effect(self, name):
        if self.enabled and name in self.effects:
            self.effects[name].play()

    def sync_music(self, track, paused, volume):
        """Bring the music in line with what the app wants. Call once per frame."""
        if not self.enabled:
            return
        if track != self.current_track:
            self.music_channel.stop()
            self.current_track = track
            self.paused = False
            if track is not None:
                self.music_channel.play(self.tracks[track], loops=-1)
        if track is not None and paused != self.paused:
            if paused:
                self.music_channel.pause()
            else:
                self.music_channel.unpause()
            self.paused = paused
        self.music_channel.set_volume(volume / 10)
