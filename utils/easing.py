import math


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def ease_out_cubic(value: float) -> float:
    value = clamp01(value)
    return 1.0 - pow(1.0 - value, 3)


def ease_in_out_sine(value: float) -> float:
    value = clamp01(value)
    return -(math.cos(math.pi * value) - 1.0) / 2.0


def ease_out_back(value: float) -> float:
    value = clamp01(value)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * pow(value - 1.0, 3) + c1 * pow(value - 1.0, 2)
