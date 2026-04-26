import pygame

from core.audio_engine import AudioAnalysis, AudioEngine
from core.display_manager import DisplayManager
from core.input_handler import InputHandler
from core.renderer import Renderer
from gui.ui import UI
from systems.spawn_system import SpawnSystem
from systems.sound_reactivity import SoundReactivity
from utils.config_loader import load_config
from utils.config_saver import save_config


class Engine:
    """Главный класс приложения."""

    def __init__(self, config_path: str) -> None:
        pygame.init()

        self.config_path = config_path
        self.config = load_config(config_path)
        self.display_manager = DisplayManager(self.config)
        self.screen = self.display_manager.create_screen()

        self.clock = pygame.time.Clock()
        self.running = True

        self.input_handler = InputHandler(self.config["input"])
        self.spawn_system = SpawnSystem(self.config)
        self.renderer = Renderer(self.screen, self.config)
        self.ui = UI(self.config, self.screen.get_size())
        self.audio_engine = AudioEngine(self.config)
        self.sound_reactivity = SoundReactivity(self.config)
        self.audio_analysis = AudioAnalysis()

        self.visual_objects = []
        self.last_input_debug = "No key yet"

    def run(self) -> None:
        target_fps = self.config["window"]["fps"]

        while self.running:
            dt = self.clock.tick(target_fps) / 1000.0
            current_time = pygame.time.get_ticks() / 1000.0

            events = pygame.event.get()
            ui_frame = self.ui.process_events(events)
            input_events = self._filter_events_for_input(events, ui_frame)
            input_frame = self.input_handler.update(input_events, current_time)

            self.handle_system_actions(input_frame)
            self.handle_ui_actions(ui_frame)
            self.spawn_objects_from_input(input_frame)
            self.update(dt)
            self.draw()

        self.audio_engine.stop()
        pygame.quit()

    @staticmethod
    def _filter_events_for_input(events: list[pygame.event.Event], ui_frame) -> list[pygame.event.Event]:
        if not ui_frame.keyboard_consumed:
            return events

        return [
            event
            for event in events
            if event.type not in (pygame.KEYDOWN, pygame.KEYUP)
        ]

    def handle_system_actions(self, input_frame) -> None:
        if input_frame.exit_requested:
            self.running = False

        if input_frame.reset_requested:
            self.visual_objects.clear()

        if input_frame.short_presses:
            self.last_input_debug = f"Short press: {input_frame.short_presses[-1]}"

        if input_frame.long_presses:
            self.last_input_debug = f"Long press: {input_frame.long_presses[-1]}"

    def handle_ui_actions(self, ui_frame) -> None:
        if ui_frame.reset_requested:
            self.visual_objects.clear()
            self.last_input_debug = "Scene reset from UI"

        if ui_frame.save_requested:
            save_config(self.config_path, self.config)
            self.ui.set_status("Saved settings.json")
            self.last_input_debug = "Settings saved"

        if ui_frame.toggle_fullscreen_requested:
            self.screen = self.display_manager.toggle_fullscreen()
            self._resize_screen_dependants()
            self.ui.set_status(self.display_manager.get_display_status_text())
            self.last_input_debug = "Display mode changed"

        if ui_frame.cycle_resolution_requested:
            self.screen = self.display_manager.cycle_windowed_resolution()
            self._resize_screen_dependants()
            self.ui.set_status(self.display_manager.get_display_status_text())
            self.last_input_debug = "Window resolution changed"

    def _resize_screen_dependants(self) -> None:
        self.renderer.resize(self.screen)
        self.ui.resize(self.screen.get_size())

    def spawn_objects_from_input(self, input_frame) -> None:
        keys_to_spawn = input_frame.instant_spawn_keys + input_frame.held_spawn_keys

        for key in keys_to_spawn:
            new_object = self.spawn_system.spawn_from_key(
                key,
                mouse_position=input_frame.mouse_position,
            )

            if new_object is not None:
                self.add_visual_object(new_object)

    def add_visual_object(self, visual_object) -> None:
        max_objects = self.config["visuals"]["max_objects"]

        if len(self.visual_objects) >= max_objects:
            self.visual_objects.pop(0)

        self.visual_objects.append(visual_object)

    def update(self, dt: float) -> None:
        self.audio_analysis = self.audio_engine.update()
        self.sound_reactivity.apply_to_background(self.renderer.background, self.audio_analysis)
        self.renderer.update(dt)

        self.sound_reactivity.apply_to_objects(self.visual_objects, self.audio_analysis)

        for visual_object in self.visual_objects:
            visual_object.update(dt)

        self.visual_objects = [
            visual_object
            for visual_object in self.visual_objects
            if not visual_object.is_dead
        ]

    def draw(self) -> None:
        self.renderer.draw_background()

        for visual_object in self.visual_objects:
            visual_object.draw(self.screen)

        audio_line = self._build_audio_debug_line()
        debug_lines = [
            f"FPS: {self.clock.get_fps():.1f}",
            f"Display: {self.display_manager.get_display_status_text()}",
            f"Objects: {len(self.visual_objects)} / {self.config['visuals']['max_objects']}",
            audio_line,
            "Hold W/A/S/D or Arrow Keys to spawn stream",
            "R: reset | Esc: exit",
            self.last_input_debug,
        ]
        self.renderer.draw_debug_info(debug_lines)
        self.ui.draw(self.screen)

        pygame.display.flip()

    def _build_audio_debug_line(self) -> str:
        if not self.config.get("audio", {}).get("debug", True):
            return "Audio debug disabled"

        if not self.audio_analysis.is_available:
            message = self.audio_analysis.error_message or "Audio unavailable"
            return f"Audio: OFF | {message}"

        return (
            f"Audio: ON | volume={self.audio_analysis.volume:.2f} "
            f"beat={self.audio_analysis.beat:.2f} "
            f"vocal={self.audio_analysis.vocal_energy:.2f}"
        )
