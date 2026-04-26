import pygame


_SPECIAL_KEY_NAMES = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_SPACE: "space",
    pygame.K_RETURN: "enter",
    pygame.K_TAB: "tab",
}


def pygame_key_to_binding_name(pygame_key: int) -> str:
    """Convert a pygame key code into a binding name used by settings.json."""

    if pygame_key in _SPECIAL_KEY_NAMES:
        return _SPECIAL_KEY_NAMES[pygame_key]

    return pygame.key.name(pygame_key).lower()
