"""Minimal PCM audio handling on the standard library.

Everything is 16-bit mono at one sample rate (default 24 kHz). Providers that
return other formats are converted with ffmpeg (if present) — see ``to_pcm``.
"""

from __future__ import annotations

import io
import shutil
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path

DEFAULT_RATE = 24000


# a provider's own trim keeps this much after the speech, the most any line keeps; the renderer trims again to the line's own tail
# (``renderer.tail_for``), so the end of a line whose last sound trails off is still there to keep
PROVIDER_TAIL_MS = 200


@dataclass
class AudioClip:
    pcm: bytes  # 16-bit little-endian mono
    rate: int = DEFAULT_RATE

    @property
    def seconds(self) -> float:
        return len(self.pcm) / 2 / self.rate

    def trimmed(self, threshold: int = 300, keep_ms: int = 60, tail_ms: int = 60, fade_ms: int = 0) -> "AudioClip":
        """Strip leading/trailing near-silence so pauses are exact, not padded by TTS. Before the speech ``keep_ms`` is kept, after it
        ``tail_ms``, and the last ``fade_ms`` fade to silence (``renderer.tail_for``: a line whose last sound trails off as a breath keeps
        more of it). A clip with no sample above ``threshold`` keeps ``keep_ms`` (silence: ``renderer.looks_cut_off``)."""
        import array

        samples = array.array("h")
        samples.frombytes(self.pcm)
        n = len(samples)
        start, end = 0, n
        while start < n and abs(samples[start]) < threshold:
            start += 1
        while end > start and abs(samples[end - 1]) < threshold:
            end -= 1
        start = max(0, start - int(self.rate * keep_ms / 1000))
        end = min(n, end + int(self.rate * tail_ms / 1000))
        if start == 0 and end == n and not fade_ms:
            return self
        out = samples[start:end]  # a fade is applied even when nothing is cut: a provider's clip may already end where this tail ends
        fade = min(len(out), int(self.rate * fade_ms / 1000))
        for k in range(fade):  # the last ``fade`` samples, down to silence: no click where a breath is stopped
            i = len(out) - fade + k
            out[i] = int(out[i] * (fade - k) / fade)
        return AudioClip(out.tobytes(), self.rate)


def loudness(clip: AudioClip, floor: int = 500) -> float:
    """The clip's RMS level over its voiced samples (those above ``floor``), so a clip's silences do not lower it; 0 for silence."""
    import array

    samples = array.array("h")
    samples.frombytes(clip.pcm)
    voiced = [x for x in samples if abs(x) > floor]
    return (sum(x * x for x in voiced) / len(voiced)) ** 0.5 if voiced else 0.0


def scaled(clip: AudioClip, factor: float) -> AudioClip:
    """The clip ``factor`` times as loud, held under full scale: a factor that would clip the peak is lowered to the peak's headroom."""
    import array

    samples = array.array("h")
    samples.frombytes(clip.pcm)
    peak = max((abs(x) for x in samples), default=0)
    if peak:
        factor = min(factor, 32000 / peak)
    out = array.array("h", (int(round(x * factor)) for x in samples))
    return AudioClip(out.tobytes(), clip.rate)


def silence(seconds: float, rate: int = DEFAULT_RATE) -> AudioClip:
    n = max(0, int(round(seconds * rate)))
    return AudioClip(b"\x00\x00" * n, rate)


def concat(clips: list[AudioClip], rate: int = DEFAULT_RATE) -> AudioClip:
    buf = io.BytesIO()
    for c in clips:
        if c.rate != rate:
            c = resample(c, rate)
        buf.write(c.pcm)
    return AudioClip(buf.getvalue(), rate)


def write_wav(clip: AudioClip, path: str | Path) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(clip.rate)
        w.writeframes(clip.pcm)


def read_wav(path: str | Path) -> AudioClip:
    with wave.open(str(path), "rb") as w:
        ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if ch == 1 and sw == 2:
        return AudioClip(raw, rate)
    return to_pcm(raw, "wav", rate)


def wav_bytes_to_clip(data: bytes) -> AudioClip:
    with wave.open(io.BytesIO(data), "rb") as w:
        ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if ch == 1 and sw == 2:
        return AudioClip(raw, rate)
    return to_pcm(data, "wav", rate)


def have_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def to_pcm(data: bytes, fmt: str, rate: int = DEFAULT_RATE) -> AudioClip:
    """Convert any ffmpeg-readable audio bytes (mp3, aiff, multi-channel wav…) to our PCM."""
    if not have_ffmpeg():
        raise RuntimeError(
            f"TTS returned {fmt} audio but ffmpeg is not installed; install ffmpeg or use a provider that returns 16-bit mono WAV"
        )
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", fmt, "-i", "pipe:0", "-ac", "1", "-ar", str(rate), "-f", "s16le", "pipe:1"]
    if fmt == "auto":
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0", "-ac", "1", "-ar", str(rate), "-f", "s16le", "pipe:1"]
    out = subprocess.run(cmd, input=data, capture_output=True, check=True).stdout
    return AudioClip(out, rate)


def resample(clip: AudioClip, rate: int) -> AudioClip:
    if clip.rate == rate:
        return clip
    if have_ffmpeg():
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "s16le", "-ar", str(clip.rate), "-ac", "1", "-i", "pipe:0", "-ar", str(rate), "-f", "s16le", "pipe:1"]
        return AudioClip(subprocess.run(cmd, input=clip.pcm, capture_output=True, check=True).stdout, rate)
    # crude nearest-neighbour fallback so the lesson still renders
    import array

    src = array.array("h")
    src.frombytes(clip.pcm)
    n_out = int(len(src) * rate / clip.rate)
    dst = array.array("h", (src[min(len(src) - 1, int(i * clip.rate / rate))] for i in range(n_out)))
    return AudioClip(dst.tobytes(), rate)


def to_mp3(wav_path: str | Path, mp3_path: str | Path, bitrate: str = "64k") -> bool:
    """Encode with ffmpeg. Returns False (and leaves no file) if ffmpeg is missing."""
    if not have_ffmpeg():
        return False
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path), "-codec:a", "libmp3lame", "-b:a", bitrate, str(mp3_path)],
        check=True,
    )
    return True
