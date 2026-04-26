from __future__ import annotations

from dataclasses import dataclass
import math
from queue import Empty, Queue
import time

import numpy as np


@dataclass
class AudioAnalysis:
    """Audio data normalized for the visual engine."""

    volume: float = 0.0
    beat: float = 0.0
    vocal_energy: float = 0.0
    is_available: bool = False
    error_message: str | None = None


class AudioEngine:
    """Capture and analyze microphone input."""

    def __init__(self, config: dict) -> None:
        self.config = config
        self.audio_config = config.get("audio", {})
        self.enabled = bool(self.audio_config.get("enabled", True))

        self.sample_rate = int(self.audio_config.get("sample_rate", 44100))
        self.block_size = int(self.audio_config.get("block_size", 1024))
        self.volume_smoothing = float(self.audio_config.get("volume_smoothing", 0.18))
        self.beat_sensitivity = float(self.audio_config.get("beat_sensitivity", 1.55))
        self.beat_cooldown_sec = float(self.audio_config.get("beat_cooldown_sec", 0.22))
        self.silence_floor = float(self.audio_config.get("silence_floor", 0.012))

        self.stream = None
        self.queue: Queue[np.ndarray] = Queue(maxsize=8)

        self.current_volume = 0.0
        self.current_beat = 0.0
        self.current_vocal_energy = 0.0

        self.volume_history: list[float] = []
        self.max_history_length = 43
        self.last_beat_time = 0.0

        self.is_available = False
        self.error_message: str | None = None

        if self.enabled:
            self.start()

    def start(self) -> None:
        """Start microphone input without crashing the app if audio is unavailable."""

        try:
            import sounddevice as sd

            self.stream = sd.InputStream(
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.block_size,
                callback=self._audio_callback,
            )
            self.stream.start()
            self.is_available = True
            self.error_message = None

        except Exception as exc:  # noqa: BLE001
            self.stream = None
            self.is_available = False
            self.error_message = f"Audio unavailable: {exc}"

    def stop(self) -> None:
        if self.stream is None:
            return

        try:
            self.stream.stop()
            self.stream.close()
        finally:
            self.stream = None
            self.is_available = False

    def _audio_callback(self, indata, frames, time_info, status) -> None:
        mono_data = np.array(indata[:, 0], dtype=np.float32)

        if self.queue.full():
            try:
                self.queue.get_nowait()
            except Empty:
                pass

        self.queue.put_nowait(mono_data)

    def update(self) -> AudioAnalysis:
        """Process queued audio blocks and return the latest analysis."""

        if not self.enabled:
            return AudioAnalysis(is_available=False, error_message="Audio disabled")

        if not self.is_available:
            return AudioAnalysis(
                volume=0.0,
                beat=0.0,
                vocal_energy=0.0,
                is_available=False,
                error_message=self.error_message,
            )

        latest_block = None

        while True:
            try:
                latest_block = self.queue.get_nowait()
            except Empty:
                break

        if latest_block is None:
            self.current_beat *= 0.82
            return self._analysis()

        instant_volume = self._calculate_volume(latest_block)
        vocal_energy = self._calculate_vocal_energy(latest_block)

        self.current_volume = self._smooth(
            previous=self.current_volume,
            target=instant_volume,
            smoothing=self.volume_smoothing,
        )
        self.current_vocal_energy = self._smooth(
            previous=self.current_vocal_energy,
            target=vocal_energy,
            smoothing=0.24,
        )

        self.current_beat = self._detect_pseudo_beat(self.current_volume)
        return self._analysis()

    def _calculate_volume(self, samples: np.ndarray) -> float:
        rms = float(np.sqrt(np.mean(np.square(samples))))
        normalized = (rms - self.silence_floor) * 9.0
        return self._clamp01(normalized)

    def _calculate_vocal_energy(self, samples: np.ndarray) -> float:
        """Approximate mid-frequency energy, useful as a visual signal."""

        if len(samples) == 0:
            return 0.0

        window = np.hanning(len(samples))
        spectrum = np.abs(np.fft.rfft(samples * window))
        frequencies = np.fft.rfftfreq(len(samples), d=1.0 / self.sample_rate)

        total_energy = float(np.sum(spectrum)) + 1e-9
        vocal_mask = (frequencies >= 300) & (frequencies <= 3400)
        vocal_energy = float(np.sum(spectrum[vocal_mask])) / total_energy

        rms = float(np.sqrt(np.mean(np.square(samples))))
        return self._clamp01(vocal_energy * rms * 18.0)

    def _detect_pseudo_beat(self, volume: float) -> float:
        now = time.perf_counter()
        self.volume_history.append(volume)

        if len(self.volume_history) > self.max_history_length:
            self.volume_history.pop(0)

        if len(self.volume_history) < 12:
            return max(0.0, self.current_beat * 0.82)

        average_volume = sum(self.volume_history) / len(self.volume_history)
        enough_time_passed = (now - self.last_beat_time) >= self.beat_cooldown_sec
        is_peak = volume > max(self.silence_floor, average_volume * self.beat_sensitivity)
        is_loud_enough = volume > 0.12

        if enough_time_passed and is_peak and is_loud_enough:
            self.last_beat_time = now
            return 1.0

        return max(0.0, self.current_beat * 0.82)

    def _analysis(self) -> AudioAnalysis:
        return AudioAnalysis(
            volume=self._clamp01(self.current_volume),
            beat=self._clamp01(self.current_beat),
            vocal_energy=self._clamp01(self.current_vocal_energy),
            is_available=self.is_available,
            error_message=self.error_message,
        )

    @staticmethod
    def _smooth(previous: float, target: float, smoothing: float) -> float:
        smoothing = max(0.0, min(1.0, smoothing))
        return previous + (target - previous) * smoothing

    @staticmethod
    def _clamp01(value: float) -> float:
        if math.isnan(value) or math.isinf(value):
            return 0.0

        return max(0.0, min(1.0, value))
