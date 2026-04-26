import pygame

from visuals.background import AnimatedBackground


class Renderer:
    """Renders the scene:"""

    def __init__(self, screen: pygame.Surface, config: dict) -> None:
        self.screen = screen
        self.config = config
        self.debug_font = pygame.font.SysFont("consolas", 17)
        self.background = AnimatedBackground(
            screen_size=screen.get_size(),
            config=config,
        )

    def resize(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.background.resize(screen.get_size())

    def update(self, dt: float) -> None:
        self.background.update(dt)

    def draw_background(self) -> None:
        if self.config["background"].get("enabled", True):
            self.background.draw(self.screen)
        else:
            self.screen.fill((8, 8, 18))

    def draw_debug_info(self, lines: list[str]) -> None:
        padding = 10
        line_height = 22
        box_width = 560
        box_height = padding * 2 + line_height * len(lines)

        debug_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        debug_surface.fill((0, 0, 0, 145))

        for index, line in enumerate(lines):
            text_surface = self.debug_font.render(line, True, (235, 235, 235))
            debug_surface.blit(text_surface, (padding, padding + index * line_height))

        self.screen.blit(debug_surface, (12, 12))
