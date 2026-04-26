import math
import random

import pygame

from utils.easing import ease_in_out_sine, ease_out_back, ease_out_cubic


class VisualObject:
    def __init__(
        self,
        x: float,
        y: float,
        size: float,
        color: tuple[int, int, int],
        lifetime: float,
        velocity: tuple[float, float],
        rotation_speed: float,
        flicker_enabled: bool,
        flicker_strength: float,
        flicker_speed: float,
    ) -> None:
        self.x = x
        self.y = y

        self.base_size = size
        self.size = 0.0

        self.color = color
        self.lifetime = lifetime
        self.age = 0.0

        self.vx, self.vy = velocity
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = rotation_speed

        self.opacity = 0
        self.is_dead = False

        self.flicker_enabled = flicker_enabled
        self.flicker_strength = flicker_strength
        self.flicker_speed = flicker_speed
        self.flicker_phase = random.uniform(0, math.tau)

        self.audio_scale_boost = 0.0
        self.audio_shake_x = 0.0
        self.audio_shake_y = 0.0
        self.audio_opacity_multiplier = 1.0

    def update(self, dt: float) -> None:
        self.age += dt

        if self.age >= self.lifetime:
            self.is_dead = True
            return

        progress = self.age / self.lifetime

        self._update_movement(dt)
        self._update_rotation(dt)
        self._update_opacity(progress)
        self._update_scale(progress)

    def _update_movement(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt

    def _update_rotation(self, dt: float) -> None:
        self.rotation += self.rotation_speed * dt
        self.rotation %= 360

    def _update_opacity(self, progress: float) -> None:
        fade_in_end = 0.18
        fade_out_start = 0.72

        if progress < fade_in_end:
            alpha = ease_out_cubic(progress / fade_in_end)
        elif progress > fade_out_start:
            fade_progress = (progress - fade_out_start) / (1.0 - fade_out_start)
            alpha = 1.0 - ease_in_out_sine(fade_progress)
        else:
            alpha = 1.0

        if self.flicker_enabled:
            flicker_wave = math.sin(self.age * self.flicker_speed + self.flicker_phase)
            flicker_multiplier = 1.0 - self.flicker_strength * ((flicker_wave + 1.0) / 2.0)
            alpha *= flicker_multiplier

        alpha *= self.audio_opacity_multiplier
        self.opacity = int(max(0.0, min(1.0, alpha)) * 255)

    def _update_scale(self, progress: float) -> None:
        appear_progress = min(progress / 0.25, 1.0)
        disappear_progress = max((progress - 0.72) / 0.28, 0.0)

        appear_scale = ease_out_back(appear_progress)
        disappear_scale = 1.0 - 0.35 * ease_in_out_sine(disappear_progress)

        breathing = 1.0 + 0.04 * math.sin(progress * math.tau * 2.0)

        final_scale = appear_scale * disappear_scale * breathing
        final_scale += self.audio_scale_boost

        self.size = max(1.0, self.base_size * final_scale)

    def get_draw_position(self) -> tuple[int, int]:
        return (
            int(self.x + self.audio_shake_x),
            int(self.y + self.audio_shake_y),
        )

    def draw(self, surface: pygame.Surface) -> None:
        raise NotImplementedError
