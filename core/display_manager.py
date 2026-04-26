from __future__ import annotations

import pygame


class DisplayManager:
    """Manage fullscreen/windowed display modes and active screen size."""

    def __init__(self, config: dict) -> None:
        self.config = config

    def create_screen(self) -> pygame.Surface:
        window_config = self.config["window"]
        fullscreen = bool(window_config.get("fullscreen", False))

        if fullscreen:
            flags = pygame.FULLSCREEN

            if window_config.get("use_current_display_size", True):
                display_info = pygame.display.Info()
                width = display_info.current_w
                height = display_info.current_h
            else:
                width = int(window_config.get("width", 1920))
                height = int(window_config.get("height", 1080))
        else:
            flags = 0
            width = int(window_config.get("width", 1280))
            height = int(window_config.get("height", 720))

        screen = pygame.display.set_mode((width, height), flags)
        pygame.display.set_caption(window_config.get("title", "Keyboard VJ Visualizer"))

        window_config["active_width"] = screen.get_width()
        window_config["active_height"] = screen.get_height()

        return screen

    def toggle_fullscreen(self) -> pygame.Surface:
        window_config = self.config["window"]
        window_config["fullscreen"] = not bool(window_config.get("fullscreen", False))
        return self.create_screen()

    def cycle_windowed_resolution(self) -> pygame.Surface:
        window_config = self.config["window"]
        resolutions = window_config.get(
            "windowed_resolutions",
            [[1280, 720], [1600, 900], [1920, 1080]],
        )

        if not resolutions:
            resolutions = [[1280, 720]]

        current_index = int(window_config.get("current_windowed_resolution_index", 0))
        next_index = (current_index + 1) % len(resolutions)
        width, height = resolutions[next_index]

        window_config["current_windowed_resolution_index"] = next_index
        window_config["width"] = int(width)
        window_config["height"] = int(height)
        window_config["fullscreen"] = False

        return self.create_screen()

    def get_display_status_text(self) -> str:
        window_config = self.config["window"]

        if window_config.get("fullscreen", False):
            active_width = window_config.get("active_width", "?")
            active_height = window_config.get("active_height", "?")
            return f"Fullscreen {active_width}x{active_height}"

        return f"Window {window_config.get('width', '?')}x{window_config.get('height', '?')}"
