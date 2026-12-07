from pathlib import Path

_PATH = Path(__file__).parent / "highscore.txt"


def load_high_score() -> int:
    try:
        return int(_PATH.read_text())
    except (OSError, ValueError):
        return 0  # file assente o illeggibile


def save_high_score(score: int) -> None:
    try:
        _PATH.write_text(str(score))
    except OSError as error:
        print(f"Impossibile salvare il record: {error}")
