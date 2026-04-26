import random


def random_range(range_config: dict) -> float:
    return random.uniform(range_config["min"], range_config["max"])
