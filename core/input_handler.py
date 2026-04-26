from dataclasses import dataclass, field

import pygame


@dataclass
class KeyHoldState:
    key: int
    started_at: float
    last_spawn_at: float
    stream_started: bool = False


@dataclass
class InputFrame:
    """Results from input from a frame"""

    instant_spawn_keys: list[int] = field(default_factory=list)
    held_spawn_keys: list[int] = field(default_factory=list)
    short_presses: list[str] = field(default_factory=list)
    long_presses: list[str] = field(default_factory=list)
    mouse_position: tuple[int, int] = (0, 0)
    reset_requested: bool = False
    exit_requested: bool = False


class InputHandler:
    """Seperate input handler.

    Currently works with the keyboard.
    In the future MIDI/DJ-controller can be added,
    without changing SpawnSystem and visual objects.
    Сейчас он работает с клавиатурой.
    """

    def __init__(self, config: dict) -> None:
        self.long_press_threshold = config["long_press_threshold_sec"]
        self.hold_spawn_start_delay = config["hold_spawn_start_delay_sec"]
        self.hold_spawn_interval = config["hold_spawn_interval_sec"]

        self.held_keys: dict[int, KeyHoldState] = {}

    def update(self, events: list[pygame.event.Event], current_time: float) -> InputFrame:
        frame = InputFrame()
        frame.mouse_position = pygame.mouse.get_pos()

        for event in events:
            if event.type == pygame.QUIT:
                frame.exit_requested = True

            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key, current_time, frame)

            elif event.type == pygame.KEYUP:
                self._handle_keyup(event.key, current_time, frame)

        self._handle_held_keys(current_time, frame)

        return frame

    def _handle_keydown(self, key: int, current_time: float, frame: InputFrame) -> None:
        if key == pygame.K_ESCAPE:
            frame.exit_requested = True
            return

        if key == pygame.K_r:
            frame.reset_requested = True
            return

        if key in self.held_keys:
            return

        self.held_keys[key] = KeyHoldState(
            key=key,
            started_at=current_time,
            last_spawn_at=current_time,
        )

        frame.instant_spawn_keys.append(key)

    def _handle_keyup(self, key: int, current_time: float, frame: InputFrame) -> None:
        state = self.held_keys.pop(key, None)

        if state is None:
            return

        press_duration = current_time - state.started_at
        key_name = pygame.key.name(key)

        if press_duration >= self.long_press_threshold:
            frame.long_presses.append(key_name)
        else:
            frame.short_presses.append(key_name)

    def _handle_held_keys(self, current_time: float, frame: InputFrame) -> None:
        for state in self.held_keys.values():
            held_duration = current_time - state.started_at

            if held_duration < self.hold_spawn_start_delay:
                continue

            time_since_last_spawn = current_time - state.last_spawn_at

            if time_since_last_spawn >= self.hold_spawn_interval:
                frame.held_spawn_keys.append(state.key)
                state.last_spawn_at = current_time
                state.stream_started = True
