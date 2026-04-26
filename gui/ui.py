from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil
from typing import Any

import pygame

from utils.key_utils import pygame_key_to_binding_name


@dataclass
class UIFrame:
    """Result of UI processing for one frame."""

    reset_requested: bool = False
    save_requested: bool = False
    keyboard_consumed: bool = False
    toggle_fullscreen_requested: bool = False
    cycle_resolution_requested: bool = False


class Slider:
    """Simple horizontal slider for numeric runtime settings."""

    def __init__(
        self,
        label: str,
        config: dict,
        path: tuple[str, ...],
        min_value: float,
        max_value: float,
        rect: pygame.Rect,
        decimals: int = 2,
    ) -> None:
        self.label = label
        self.config = config
        self.path = path
        self.min_value = min_value
        self.max_value = max_value
        self.rect = rect
        self.decimals = decimals

    def get_value(self) -> float:
        target: Any = self.config

        for key in self.path:
            target = target[key]

        return float(target)

    def set_value(self, value: float) -> None:
        value = max(self.min_value, min(self.max_value, value))
        target: Any = self.config

        for key in self.path[:-1]:
            target = target[key]

        target[self.path[-1]] = round(value, self.decimals)

    def set_from_mouse_x(self, mouse_x: int) -> None:
        ratio = (mouse_x - self.rect.left) / max(1, self.rect.width)
        ratio = max(0.0, min(1.0, ratio))
        value = self.min_value + ratio * (self.max_value - self.min_value)
        self.set_value(value)

    def get_knob_x(self) -> int:
        value = self.get_value()
        ratio = (value - self.min_value) / max(0.0001, self.max_value - self.min_value)
        return int(self.rect.left + ratio * self.rect.width)


class UI:
    """Overlay GUI with runtime settings and a binding editor."""

    def __init__(self, config: dict, screen_size: tuple[int, int]) -> None:
        self.config = config
        self.screen_width, self.screen_height = screen_size

        ui_config = self.config.get("ui", {})
        self.enabled = ui_config.get("enabled", True)
        self.visible = ui_config.get("start_visible", False)
        self.bindings_per_page = int(ui_config.get("bindings_per_page", 7))

        binding_editor_config = self.config.get("binding_editor", {})
        self.available_shapes = binding_editor_config.get(
            "available_shapes",
            ["circle", "square", "triangle", "diamond"],
        )
        self.selected_shape = binding_editor_config.get("default_shape", "circle")

        self.font = pygame.font.SysFont("consolas", 15)
        self.small_font = pygame.font.SysFont("consolas", 12)
        self.title_font = pygame.font.SysFont("consolas", 20, bold=True)

        self.panel_width = int(ui_config.get("panel_width", 500))
        self.panel_alpha = int(ui_config.get("panel_alpha", 218))

        self.status_message = "Ready"
        self.waiting_for_key_mode: str | None = None
        self.bindings_page = 0

        self.sliders: list[Slider] = []
        self.dragging_slider: Slider | None = None

        self._build_layout()
        self._create_sliders()

    def resize(self, screen_size: tuple[int, int]) -> None:
        self.screen_width, self.screen_height = screen_size
        self._build_layout()
        self._create_sliders()

    def _build_layout(self) -> None:
        ui_config = self.config.get("ui", {})
        self.panel_width = int(ui_config.get("panel_width", self.panel_width))

        self.settings_button_rect = pygame.Rect(18, self.screen_height - 58, 130, 40)
        self.panel_rect = pygame.Rect(
            18,
            50,
            self.panel_width,
            max(660, self.screen_height - 66),
        )

        if self.panel_rect.bottom > self.screen_height - 10:
            self.panel_rect.height = self.screen_height - self.panel_rect.top - 10

        left = self.panel_rect.left + 18
        top = self.panel_rect.top + 46
        width = self.panel_width - 36
        gap = 8
        button_height = 30
        half_width = (width - gap) // 2

        self.close_button_rect = pygame.Rect(
            self.panel_rect.right - 40,
            self.panel_rect.top + 10,
            28,
            28,
        )

        self.reset_button_rect = pygame.Rect(left, top, half_width, button_height)
        self.save_button_rect = pygame.Rect(left + half_width + gap, top, half_width, button_height)

        y = top + 38
        self.palette_button_rect = pygame.Rect(left, y, half_width, button_height)
        self.audio_toggle_rect = pygame.Rect(left + half_width + gap, y, half_width, button_height)

        y += 38
        self.display_mode_button_rect = pygame.Rect(left, y, half_width, button_height)
        self.resolution_button_rect = pygame.Rect(left + half_width + gap, y, half_width, button_height)

        y += 38
        self.bind_text_button_rect = pygame.Rect(left, y, half_width, button_height)
        self.bind_shape_button_rect = pygame.Rect(left + half_width + gap, y, half_width, button_height)

        y += 38
        self.bind_image_button_rect = pygame.Rect(left, y, half_width, button_height)
        self.delete_bind_button_rect = pygame.Rect(left + half_width + gap, y, half_width, button_height)

        y += 38
        self.shape_button_rect = pygame.Rect(left, y, half_width, button_height)
        self.bindings_page_button_rect = pygame.Rect(left + half_width + gap, y, half_width, button_height)

        self.status_rect = pygame.Rect(left, y + 40, width, 20)
        self.bindings_list_rect = pygame.Rect(left, y + 66, width, 118)
        self.sliders_top = self.bindings_list_rect.bottom + 35

    def _create_sliders(self) -> None:
        left = self.panel_rect.left + 26
        top = self.sliders_top
        width = self.panel_width - 52
        row_height = 32

        slider_specs = [
            ("Obj min", ("visuals", "object_size", "min"), 8, 220, 0),
            ("Obj max", ("visuals", "object_size", "max"), 16, 260, 0),
            ("Life max", ("visuals", "object_lifetime", "max"), 0.5, 5.0, 2),
            ("BG speed", ("background", "animation_speed"), 0.0, 2.0, 2),
            ("BG zoom", ("background", "zoom"), 0.7, 6.0, 2),
            ("BG contrast", ("background", "contrast"), 0.4, 2.4, 2),
            ("BG bright", ("background", "brightness"), 0.2, 1.4, 2),
            ("BG waves", ("background", "wave_strength"), 0.0, 1.0, 2),
            ("Audio scale", ("sound_reactivity", "object_scale_strength"), 0.0, 0.5, 2),
        ]

        self.sliders.clear()

        for index, (label, path, min_value, max_value, decimals) in enumerate(slider_specs):
            rect = pygame.Rect(left, top + index * row_height + 15, width, 7)
            self.sliders.append(
                Slider(
                    label=label,
                    config=self.config,
                    path=path,
                    min_value=float(min_value),
                    max_value=float(max_value),
                    rect=rect,
                    decimals=int(decimals),
                )
            )

    def process_events(self, events: list[pygame.event.Event]) -> UIFrame:
        frame = UIFrame()

        if not self.enabled:
            return frame

        for event in events:
            if event.type == pygame.KEYDOWN and self.waiting_for_key_mode is not None:
                frame.keyboard_consumed = True
                self._handle_waiting_key(event.key)
                return frame

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_mouse_down(event.pos, frame)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_slider = None
                self._normalize_dependent_values()

            elif event.type == pygame.MOUSEMOTION and self.dragging_slider is not None:
                self.dragging_slider.set_from_mouse_x(event.pos[0])
                self._normalize_dependent_values()

        return frame

    def _handle_mouse_down(self, position: tuple[int, int], frame: UIFrame) -> None:
        if self.settings_button_rect.collidepoint(position):
            self.visible = not self.visible
            return

        if not self.visible:
            return

        if self.close_button_rect.collidepoint(position):
            self.visible = False
            return

        if self.reset_button_rect.collidepoint(position):
            frame.reset_requested = True
            self.status_message = "Scene reset"
            return

        if self.save_button_rect.collidepoint(position):
            frame.save_requested = True
            return

        if self.palette_button_rect.collidepoint(position):
            self._cycle_palette()
            return

        if self.audio_toggle_rect.collidepoint(position):
            self._toggle_audio_reactivity()
            return

        if self.display_mode_button_rect.collidepoint(position):
            frame.toggle_fullscreen_requested = True
            return

        if self.resolution_button_rect.collidepoint(position):
            frame.cycle_resolution_requested = True
            return

        if self.bind_text_button_rect.collidepoint(position):
            self._start_waiting_for_key("text")
            return

        if self.bind_shape_button_rect.collidepoint(position):
            self._start_waiting_for_key("shape")
            return

        if self.bind_image_button_rect.collidepoint(position):
            self._start_waiting_for_key("image")
            return

        if self.delete_bind_button_rect.collidepoint(position):
            self._start_waiting_for_key("delete")
            return

        if self.shape_button_rect.collidepoint(position):
            self._cycle_shape()
            return

        if self.bindings_page_button_rect.collidepoint(position):
            self._next_bindings_page()
            return

        for slider in self.sliders:
            interaction_rect = slider.rect.inflate(18, 22)

            if interaction_rect.collidepoint(position):
                self.dragging_slider = slider
                slider.set_from_mouse_x(position[0])
                self._normalize_dependent_values()
                return

    def _start_waiting_for_key(self, mode: str) -> None:
        self.waiting_for_key_mode = mode

        if mode == "text":
            self.status_message = "Press key: bind TEXT"
        elif mode == "shape":
            self.status_message = f"Press key: bind SHAPE {self.selected_shape}"
        elif mode == "image":
            self.status_message = "Press key: bind IMAGE"
        elif mode == "delete":
            self.status_message = "Press key: DELETE bind"

    def _handle_waiting_key(self, pygame_key: int) -> None:
        if pygame_key == pygame.K_ESCAPE:
            self.waiting_for_key_mode = None
            self.status_message = "Binding cancelled"
            return

        mode = self.waiting_for_key_mode
        self.waiting_for_key_mode = None
        key_name = pygame_key_to_binding_name(pygame_key)

        if mode == "text":
            self._bind_text(key_name)
        elif mode == "shape":
            self._bind_shape(key_name)
        elif mode == "image":
            self._bind_image(key_name)
        elif mode == "delete":
            self._delete_bind(key_name)

    def _bind_text(self, key_name: str) -> None:
        value = key_name.upper() if len(key_name) == 1 else key_name.upper().replace(" ", "_")
        self.config.setdefault("bindings", {})
        self.config["bindings"][key_name] = {
            "type": "text",
            "value": value,
        }
        self.status_message = f"Bound TEXT '{value}' to {key_name}"

    def _bind_shape(self, key_name: str) -> None:
        self.config.setdefault("bindings", {})
        self.config["bindings"][key_name] = {
            "type": "shape",
            "value": self.selected_shape,
        }
        self.status_message = f"Bound SHAPE {self.selected_shape} to {key_name}"

    def _bind_image(self, key_name: str) -> None:
        selected_file = self._open_image_dialog()

        if selected_file is None:
            self.status_message = f"No image selected for {key_name}"
            return

        copied_path = self._copy_image_to_assets(selected_file)
        self.config.setdefault("bindings", {})
        self.config["bindings"][key_name] = {
            "type": "image",
            "value": copied_path,
        }
        self.status_message = f"Bound IMAGE to {key_name}"

    def _delete_bind(self, key_name: str) -> None:
        bindings = self.config.setdefault("bindings", {})

        if key_name in bindings:
            del bindings[key_name]
            self.status_message = f"Deleted bind: {key_name}"
        else:
            self.status_message = f"No bind found: {key_name}"

    def _open_image_dialog(self) -> Path | None:
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)

            file_path = filedialog.askopenfilename(
                title="Select PNG/JPG image",
                filetypes=[
                    ("Image files", "*.png *.jpg *.jpeg"),
                    ("PNG", "*.png"),
                    ("JPEG", "*.jpg *.jpeg"),
                    ("All files", "*.*"),
                ],
            )

            root.destroy()

        except Exception as exc:  # noqa: BLE001
            self.status_message = f"File dialog error: {exc}"
            return None

        if not file_path:
            return None

        return Path(file_path)

    def _copy_image_to_assets(self, source_path: Path) -> str:
        assets_dir = Path("assets") / "images"
        assets_dir.mkdir(parents=True, exist_ok=True)

        destination = assets_dir / source_path.name

        if destination.exists():
            stem = source_path.stem
            suffix = source_path.suffix
            index = 1

            while destination.exists():
                destination = assets_dir / f"{stem}_{index}{suffix}"
                index += 1

        shutil.copy2(source_path, destination)
        return destination.as_posix()

    def _toggle_audio_reactivity(self) -> None:
        sound_reactivity = self.config.get("sound_reactivity", {})
        sound_reactivity["enabled"] = not sound_reactivity.get("enabled", True)

    def _cycle_palette(self) -> None:
        visuals = self.config["visuals"]
        palette_names = list(visuals["palettes"].keys())
        current_palette = visuals["default_palette"]

        try:
            current_index = palette_names.index(current_palette)
        except ValueError:
            current_index = 0

        next_index = (current_index + 1) % len(palette_names)
        visuals["default_palette"] = palette_names[next_index]
        self.status_message = f"Palette: {visuals['default_palette']}"

    def _cycle_shape(self) -> None:
        if not self.available_shapes:
            self.available_shapes = ["circle", "square", "triangle", "diamond"]

        try:
            current_index = self.available_shapes.index(self.selected_shape)
        except ValueError:
            current_index = 0

        next_index = (current_index + 1) % len(self.available_shapes)
        self.selected_shape = self.available_shapes[next_index]

        self.config.setdefault("binding_editor", {})
        self.config["binding_editor"]["default_shape"] = self.selected_shape
        self.status_message = f"Shape selected: {self.selected_shape}"

    def _next_bindings_page(self) -> None:
        page_count = self._get_bindings_page_count()
        self.bindings_page = (self.bindings_page + 1) % max(1, page_count)
        self.status_message = f"Bindings page {self.bindings_page + 1}/{max(1, page_count)}"

    def _get_bindings_page_count(self) -> int:
        bindings_count = len(self.config.get("bindings", {}))
        return max(1, (bindings_count + self.bindings_per_page - 1) // self.bindings_per_page)

    def _normalize_dependent_values(self) -> None:
        object_size = self.config["visuals"]["object_size"]
        object_lifetime = self.config["visuals"]["object_lifetime"]

        if object_size["min"] > object_size["max"]:
            object_size["max"] = object_size["min"]

        if object_lifetime["min"] > object_lifetime["max"]:
            object_lifetime["max"] = object_lifetime["min"]

    def set_status(self, message: str) -> None:
        self.status_message = message

    def draw(self, screen: pygame.Surface) -> None:
        if not self.enabled:
            return

        self._draw_button(
            screen,
            self.settings_button_rect,
            "Settings",
            selected=self.visible,
        )

        if self.visible:
            self._draw_panel(screen)

    def _draw_panel(self, screen: pygame.Surface) -> None:
        panel_surface = pygame.Surface(self.panel_rect.size, pygame.SRCALPHA)
        panel_surface.fill((0, 0, 0, self.panel_alpha))
        pygame.draw.rect(
            panel_surface,
            (245, 245, 245, 220),
            panel_surface.get_rect(),
            width=2,
            border_radius=14,
        )
        screen.blit(panel_surface, self.panel_rect.topleft)

        title = self.title_font.render("Visualizer Settings", True, (255, 255, 255))
        screen.blit(title, (self.panel_rect.left + 18, self.panel_rect.top + 12))

        self._draw_button(screen, self.close_button_rect, "X")
        self._draw_button(screen, self.reset_button_rect, "Reset")
        self._draw_button(screen, self.save_button_rect, "Save")

        palette_name = self.config["visuals"]["default_palette"]
        self._draw_button(screen, self.palette_button_rect, f"Palette: {palette_name}")

        audio_enabled = self.config.get("sound_reactivity", {}).get("enabled", True)
        audio_label = "Audio: ON" if audio_enabled else "Audio: OFF"
        self._draw_button(screen, self.audio_toggle_rect, audio_label, selected=audio_enabled)

        fullscreen = self.config["window"].get("fullscreen", False)
        display_label = "Display: Fullscreen" if fullscreen else "Display: Window"
        self._draw_button(screen, self.display_mode_button_rect, display_label, selected=fullscreen)

        resolution_label = self._build_resolution_label()
        self._draw_button(screen, self.resolution_button_rect, resolution_label)

        self._draw_button(
            screen,
            self.bind_text_button_rect,
            "Bind text",
            selected=self.waiting_for_key_mode == "text",
        )
        self._draw_button(
            screen,
            self.bind_shape_button_rect,
            "Bind shape",
            selected=self.waiting_for_key_mode == "shape",
        )
        self._draw_button(
            screen,
            self.bind_image_button_rect,
            "Bind image",
            selected=self.waiting_for_key_mode == "image",
        )
        self._draw_button(
            screen,
            self.delete_bind_button_rect,
            "Delete bind",
            selected=self.waiting_for_key_mode == "delete",
        )
        self._draw_button(screen, self.shape_button_rect, f"Shape: {self.selected_shape}")
        self._draw_button(screen, self.bindings_page_button_rect, "Bindings page")

        status = self.small_font.render(self.status_message, True, (230, 230, 230))
        screen.blit(status, self.status_rect.topleft)

        self._draw_bindings_list(screen)

        hint = self.small_font.render(
            "ESC cancels binding. Save writes settings.json.",
            True,
            (205, 205, 205),
        )
        screen.blit(hint, (self.panel_rect.left + 20, self.bindings_list_rect.bottom + 8))

        for slider in self.sliders:
            self._draw_slider(screen, slider)

    def _build_resolution_label(self) -> str:
        window_config = self.config["window"]

        if window_config.get("fullscreen", False):
            active_width = window_config.get("active_width", "?")
            active_height = window_config.get("active_height", "?")
            return f"Res: {active_width}x{active_height}"

        width = window_config.get("width", "?")
        height = window_config.get("height", "?")
        return f"Res: {width}x{height}"

    def _draw_bindings_list(self, screen: pygame.Surface) -> None:
        bindings = self.config.get("bindings", {})
        binding_items = sorted(bindings.items(), key=lambda item: item[0])

        page_count = self._get_bindings_page_count()
        self.bindings_page = min(self.bindings_page, page_count - 1)

        start = self.bindings_page * self.bindings_per_page
        end = start + self.bindings_per_page
        page_items = binding_items[start:end]

        list_surface = pygame.Surface(self.bindings_list_rect.size, pygame.SRCALPHA)
        list_surface.fill((10, 10, 16, 150))
        pygame.draw.rect(
            list_surface,
            (210, 210, 220, 170),
            list_surface.get_rect(),
            width=1,
            border_radius=8,
        )

        title = f"Bindings {self.bindings_page + 1}/{page_count}"
        title_surface = self.small_font.render(title, True, (245, 245, 245))
        list_surface.blit(title_surface, (10, 6))

        if not page_items:
            empty = self.small_font.render("No bindings yet", True, (210, 210, 210))
            list_surface.blit(empty, (10, 28))
        else:
            for index, (key_name, binding) in enumerate(page_items):
                value = str(binding.get("value", ""))
                if len(value) > 30:
                    value = "..." + value[-27:]

                line = f"{key_name}: {binding.get('type', '?')} -> {value}"
                line_surface = self.small_font.render(line, True, (225, 225, 225))
                list_surface.blit(line_surface, (10, 26 + index * 13))

        screen.blit(list_surface, self.bindings_list_rect.topleft)

    def _draw_button(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        selected: bool = False,
    ) -> None:
        fill_color = (30, 30, 42, 225) if not selected else (72, 72, 108, 238)
        border_color = (245, 245, 245, 235)

        button_surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        button_surface.fill((0, 0, 0, 0))

        local_rect = button_surface.get_rect()
        pygame.draw.rect(button_surface, fill_color, local_rect, border_radius=8)
        pygame.draw.rect(button_surface, border_color, local_rect, width=2, border_radius=8)

        text = self.font.render(label, True, (255, 255, 255))
        text_rect = text.get_rect(center=local_rect.center)
        button_surface.blit(text, text_rect)

        screen.blit(button_surface, rect.topleft)

    def _draw_slider(self, screen: pygame.Surface, slider: Slider) -> None:
        label_text = f"{slider.label}: {slider.get_value():.{slider.decimals}f}"
        label_surface = self.small_font.render(label_text, True, (255, 255, 255))

        screen.blit(label_surface, (slider.rect.left, slider.rect.top - 14))

        pygame.draw.rect(screen, (82, 82, 98), slider.rect, border_radius=4)

        knob_x = slider.get_knob_x()
        active_rect = pygame.Rect(
            slider.rect.left,
            slider.rect.top,
            knob_x - slider.rect.left,
            slider.rect.height,
        )
        pygame.draw.rect(screen, (235, 235, 245), active_rect, border_radius=4)

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (knob_x, slider.rect.centery),
            7,
        )
        pygame.draw.circle(
            screen,
            (35, 35, 45),
            (knob_x, slider.rect.centery),
            7,
            width=2,
        )
