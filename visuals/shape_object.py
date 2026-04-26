import pygame

from visuals.visual_object import VisualObject


class ShapeObject(VisualObject):
    def __init__(self, shape: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.shape = shape

    def draw(self, surface: pygame.Surface) -> None:
        canvas_size = max(4, int(self.size * 2.4))
        temp_surface = pygame.Surface((canvas_size, canvas_size), pygame.SRCALPHA)

        center = (canvas_size // 2, canvas_size // 2)
        radius = max(2, int(self.size / 2))
        color = (*self.color, self.opacity)

        if self.shape == "circle":
            pygame.draw.circle(temp_surface, color, center, radius)

        elif self.shape == "square":
            rect = pygame.Rect(0, 0, radius * 2, radius * 2)
            rect.center = center
            pygame.draw.rect(temp_surface, color, rect, border_radius=max(2, radius // 8))

        elif self.shape == "triangle":
            points = [
                (center[0], center[1] - radius),
                (center[0] - radius, center[1] + radius),
                (center[0] + radius, center[1] + radius),
            ]
            pygame.draw.polygon(temp_surface, color, points)

        elif self.shape == "diamond":
            points = [
                (center[0], center[1] - radius),
                (center[0] + radius, center[1]),
                (center[0], center[1] + radius),
                (center[0] - radius, center[1]),
            ]
            pygame.draw.polygon(temp_surface, color, points)

        else:
            pygame.draw.circle(temp_surface, color, center, radius)

        rotated = pygame.transform.rotate(temp_surface, self.rotation)
        rect = rotated.get_rect(center=self.get_draw_position())
        surface.blit(rotated, rect)
