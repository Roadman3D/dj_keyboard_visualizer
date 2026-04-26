from core.engine import Engine


def main() -> None:
    engine = Engine(config_path="config/settings.json")
    engine.run()


if __name__ == "__main__":
    main()
