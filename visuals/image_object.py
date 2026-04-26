import pygame

from visuals.visual_object import VisualObject


class ImageObject(VisualObject):
    """Visual object backed by a PNG/JPG image."""

    def __init__(self, image_path: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.image_path = image_path
        self.original_image = pygame.image.load(image_path).convert_alpha()

    def draw(self, surface: pygame.Surface) -> None:
        size = max(1, int(self.size))
        scaled = pygame.transform.smoothscale(self.original_image, (size, size))
        scaled.set_alpha(self.opacity)
        rotated = pygame.transform.rotate(scaled, self.rotation)
        rect = rotated.get_rect(center=self.get_draw_position())
        surface.blit(rotated, rect)
