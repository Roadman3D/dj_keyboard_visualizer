import math
import random

from core.audio_engine import AudioAnalysis


class SoundReactivity:
    """Apply audio analysis to visual objects and the animated background."""

    def __init__(self, config: dict) -> None:
        self.config = config
        self.reactivity_config = config.get("sound_reactivity", {})

    def apply_to_objects(self, visual_objects: list, audio: AudioAnalysis) -> None:
        if not self.reactivity_config.get("enabled", True):
            self._reset_objects(visual_objects)
            return

        if not audio.is_available:
            self._reset_objects(visual_objects)
            return

        for visual_object in visual_objects:
            self._apply_to_object(visual_object, audio)

    def apply_to_background(self, background, audio: AudioAnalysis) -> None:
        if background is None:
            return

        if not self.reactivity_config.get("background_enabled", True):
            background.set_audio_reactivity(0.0, 0.0)
            return

        if not audio.is_available:
            background.set_audio_reactivity(0.0, 0.0)
            return

        volume_strength = float(self.reactivity_config.get("background_volume_strength", 0.75))
        beat_strength = float(self.reactivity_config.get("background_beat_strength", 1.0))

        background.set_audio_reactivity(
            volume=min(1.0, audio.volume * volume_strength + audio.vocal_energy * 0.25),
            beat=min(1.0, audio.beat * beat_strength),
        )

    def _apply_to_object(self, visual_object, audio: AudioAnalysis) -> None:
        volume = audio.volume
        beat = audio.beat
        vocal = audio.vocal_energy

        if self.reactivity_config.get("object_scale_enabled", True):
            scale_strength = float(self.reactivity_config.get("object_scale_strength", 0.16))
            visual_object.audio_scale_boost = scale_strength * (volume * 0.7 + beat * 0.35)
        else:
            visual_object.audio_scale_boost = 0.0

        if self.reactivity_config.get("object_shake_enabled", True):
            max_pixels = float(self.reactivity_config.get("object_shake_max_pixels", 5))
            shake_power = max_pixels * (volume * 0.55 + beat * 0.7 + vocal * 0.35)
            shake_power = min(max_pixels, shake_power)

            angle = random.uniform(0.0, math.tau)
            visual_object.audio_shake_x = math.cos(angle) * shake_power
            visual_object.audio_shake_y = math.sin(angle) * shake_power
        else:
            visual_object.audio_shake_x = 0.0
            visual_object.audio_shake_y = 0.0

        if self.reactivity_config.get("object_flicker_enabled", True):
            flicker_strength = float(self.reactivity_config.get("object_flicker_strength", 0.22))
            visual_object.audio_opacity_multiplier = 1.0 - flicker_strength * beat
        else:
            visual_object.audio_opacity_multiplier = 1.0

    @staticmethod
    def _reset_objects(visual_objects: list) -> None:
        for visual_object in visual_objects:
            visual_object.audio_scale_boost = 0.0
            visual_object.audio_shake_x = 0.0
            visual_object.audio_shake_y = 0.0
            visual_object.audio_opacity_multiplier = 1.0
