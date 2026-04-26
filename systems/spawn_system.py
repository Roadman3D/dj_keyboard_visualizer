import math
import random
from pathlib import Path

import pygame

from utils.color_utils import hex_to_rgb
from utils.key_utils import pygame_key_to_binding_name
from visuals.image_object import ImageObject
from visuals.shape_object import ShapeObject
from visuals.text_object import TextObject


class SpawnSystem:
    """Создаёт визуальные объекты по входным событиям."""

    def __init__(self, config: dict) -> None:
        self.config = config

    def spawn_from_key(self, pygame_key: int, mouse_position: tuple[int, int]):
        key_name = pygame_key_to_binding_name(pygame_key)
        binding = self.config["bindings"].get(key_name)

        if binding is None:
            return None

        common_args = self._create_common_object_args(mouse_position)

        if binding["type"] == "text":
            return TextObject(binding["value"], **common_args)

        if binding["type"] == "shape":
            return ShapeObject(binding["value"], **common_args)

        if binding["type"] == "image":
            image_path = self._resolve_asset_path(binding["value"])

            if image_path is None:
                return None

            try:
                return ImageObject(str(image_path), **common_args)
            except (FileNotFoundError, pygame.error):
                return None

        return None

    def _create_common_object_args(self, mouse_position: tuple[int, int]) -> dict:
        visuals_config = self.config["visuals"]

        x, y = self._choose_spawn_position(mouse_position)
        color = self._choose_color()
        size = self._random_from_range(visuals_config["object_size"])
        lifetime = self._random_from_range(visuals_config["object_lifetime"])

        speed = self._random_from_range(visuals_config["movement_speed"])
        angle = random.uniform(0, math.tau)
        velocity = (
            math.cos(angle) * speed,
            math.sin(angle) * speed,
        )

        rotation_speed = self._random_from_range(visuals_config["rotation_speed"])

        flicker_config = visuals_config["flicker"]
        flicker_speed = random.uniform(
            flicker_config["speed_min"],
            flicker_config["speed_max"],
        )

        return {
            "x": x,
            "y": y,
            "size": size,
            "color": color,
            "lifetime": lifetime,
            "velocity": velocity,
            "rotation_speed": rotation_speed,
            "flicker_enabled": flicker_config["enabled"],
            "flicker_strength": flicker_config["strength"],
            "flicker_speed": flicker_speed,
        }

    def _choose_spawn_position(self, mouse_position: tuple[int, int]) -> tuple[float, float]:
        visuals_config = self.config["visuals"]
        window_config = self.config["window"]
        width = window_config.get("active_width", window_config["width"])
        height = window_config.get("active_height", window_config["height"])

        mode = visuals_config.get("spawn_position_mode", "random")

        if mode == "cursor":
            mouse_x, mouse_y = mouse_position
            return (
                mouse_x + random.uniform(-35, 35),
                mouse_y + random.uniform(-35, 35),
            )

        margin = 90
        return (
            random.uniform(margin, width - margin),
            random.uniform(margin, height - margin),
        )

    def _choose_color(self) -> tuple[int, int, int]:
        visuals_config = self.config["visuals"]
        palette_name = visuals_config["default_palette"]
        palette = visuals_config["palettes"][palette_name]

        return hex_to_rgb(random.choice(palette))

    def _resolve_asset_path(self, configured_path: str) -> Path | None:
        path = Path(configured_path)

        if path.is_absolute() and path.exists():
            return path

        relative_path = Path.cwd() / path

        if relative_path.exists():
            return relative_path

        return None

    @staticmethod
    def _random_from_range(range_config: dict) -> float:
        return random.uniform(range_config["min"], range_config["max"])
