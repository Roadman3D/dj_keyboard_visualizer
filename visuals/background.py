import math

import numpy as np
import pygame

from utils.color_utils import hex_to_rgb


class AnimatedBackground:
    """Smooth procedural screensaver background.

    This is not a real fluid simulation or real Perlin noise.
    Visually, it provides a light, smooth, and readable procedural background.
    """

    def __init__(self, screen_size: tuple[int, int], config: dict) -> None:
        self.screen_width, self.screen_height = screen_size
        self.config = config
        self.background_config = config["background"]

        self.low_width = int(self.background_config["low_resolution_width"])
        self.low_height = int(self.background_config["low_resolution_height"])

        self.time = 0.0
        self.audio_volume = 0.0
        self.audio_beat = 0.0

        self.palette = self._load_palette()
        self._x_grid, self._y_grid = self._create_coordinate_grid()
        self._vignette = self._create_vignette_mask()

        self.low_surface = pygame.Surface((self.low_width, self.low_height))

    def _load_palette(self) -> np.ndarray:
        visuals_config = self.config["visuals"]
        palette_name = visuals_config["default_palette"]
        self.palette_name = palette_name
        palette_hex = visuals_config["palettes"][palette_name]
        rgb_colors = [hex_to_rgb(color) for color in palette_hex]
        return np.array(rgb_colors, dtype=np.float32)

    def _create_coordinate_grid(self) -> tuple[np.ndarray, np.ndarray]:
        x = np.linspace(-1.0, 1.0, self.low_width, dtype=np.float32)
        y = np.linspace(-1.0, 1.0, self.low_height, dtype=np.float32)

        # indexing='ij' creates arrays shaped as (width, height),
        # which is convenient for pygame.surfarray.
        return np.meshgrid(x, y, indexing="ij")

    def _create_vignette_mask(self) -> np.ndarray:
        distance = np.sqrt(self._x_grid ** 2 + self._y_grid ** 2)
        vignette = 1.0 - np.clip(distance, 0.0, 1.0)
        strength = float(self.background_config["vignette_strength"])
        return (1.0 - strength) + strength * vignette

    def resize(self, screen_size: tuple[int, int]) -> None:
        self.screen_width, self.screen_height = screen_size

    def set_audio_reactivity(self, volume: float, beat: float) -> None:
        """Placeholder for the future audio-reactive stage.

        volume: 0.0 ... 1.0
        beat: 0.0 ... 1.0
        """

        self.audio_volume = max(0.0, min(1.0, volume))
        self.audio_beat = max(0.0, min(1.0, beat))

    def update(self, dt: float) -> None:
        current_palette_name = self.config["visuals"]["default_palette"]
        if current_palette_name != self.palette_name:
            self.palette = self._load_palette()

        animation_speed = float(self.background_config["animation_speed"])
        self.time += dt * animation_speed

        if self.background_config.get("pseudo_music_enabled", True):
            self._update_fake_audio_reactivity()

    def _update_fake_audio_reactivity(self) -> None:
        """Temporary simulation of a light musical pulse."""

        pulse = 0.5 + 0.5 * math.sin(self.time * 5.2)
        slow = 0.5 + 0.5 * math.sin(self.time * 1.4 + 1.7)

        self.audio_volume = 0.35 * pulse + 0.2 * slow

        beat_wave = math.sin(self.time * 8.0)
        self.audio_beat = max(0.0, beat_wave) ** 8

    def draw(self, screen: pygame.Surface) -> None:
        color_array = self._generate_color_array()
        pygame.surfarray.blit_array(self.low_surface, color_array)

        scaled = pygame.transform.smoothscale(
            self.low_surface,
            (self.screen_width, self.screen_height),
        )
        screen.blit(scaled, (0, 0))

    def _generate_color_array(self) -> np.ndarray:
        cfg = self.background_config

        zoom = float(cfg["zoom"])
        wave_strength = float(cfg["wave_strength"])
        wave_speed = float(cfg["wave_speed"])
        color_shift_speed = float(cfg["color_shift_speed"])
        brightness = float(cfg["brightness"])
        contrast = float(cfg["contrast"])
        pulse_strength = float(cfg["pulse_strength"])

        t = self.time
        audio_wave_boost = self.audio_volume * 0.45 + self.audio_beat * 0.65

        x = self._x_grid * zoom
        y = self._y_grid * zoom

        wave_x = np.sin((y * 3.2) + t * wave_speed * 3.0)
        wave_y = np.cos((x * 2.8) - t * wave_speed * 2.6)

        distorted_x = x + wave_x * (wave_strength + audio_wave_boost * 0.08)
        distorted_y = y + wave_y * (wave_strength + audio_wave_boost * 0.08)

        layer_a = np.sin(distorted_x * 2.1 + t * 1.6)
        layer_b = np.cos(distorted_y * 2.7 - t * 1.2)
        layer_c = np.sin((distorted_x + distorted_y) * 3.4 + t * 1.1)
        layer_d = np.cos(np.sqrt(distorted_x ** 2 + distorted_y ** 2) * 5.3 - t * 2.0)

        field = (
            layer_a * 0.34
            + layer_b * 0.28
            + layer_c * 0.22
            + layer_d * 0.16
        )

        field = (field + 1.0) * 0.5
        field = (field - 0.5) * contrast + 0.5
        field = np.clip(field, 0.0, 1.0)
        field = (field + t * color_shift_speed + self.audio_beat * 0.04) % 1.0

        color_array = self._map_values_to_palette(field)

        pulse = 1.0 + pulse_strength * self.audio_volume + 0.05 * self.audio_beat
        color_array *= brightness * pulse
        color_array *= self._vignette[:, :, np.newaxis]

        return np.clip(color_array, 0, 255).astype(np.uint8)

    def _map_values_to_palette(self, values: np.ndarray) -> np.ndarray:
        color_count = len(self.palette)

        scaled_values = values * color_count
        lower_indices = np.floor(scaled_values).astype(np.int32) % color_count
        upper_indices = (lower_indices + 1) % color_count

        blend = scaled_values - np.floor(scaled_values)
        blend = blend[:, :, np.newaxis]

        lower_colors = self.palette[lower_indices]
        upper_colors = self.palette[upper_indices]

        return lower_colors * (1.0 - blend) + upper_colors * blend
