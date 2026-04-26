import pygame

from visuals.visual_object import VisualObject


class TextObject(VisualObject):
    def __init__(self, text: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.text = text
        self.font_name = "arial"

    def draw(self, surface: pygame.Surface) -> None:
        font_size = max(12, int(self.size))
        font = pygame.font.SysFont(self.font_name, font_size, bold=True)

        text_surface = font.render(self.text, True, self.color)
        text_surface.set_alpha(self.opacity)

        rotated = pygame.transform.rotate(text_surface, self.rotation)
        rect = rotated.get_rect(center=self.get_draw_position())

        surface.blit(rotated, rect)
