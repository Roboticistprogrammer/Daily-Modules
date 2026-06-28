import datetime
import json
import pathlib
from zoneinfo import ZoneInfo

CURRICULUM = pathlib.Path(__file__).parent / "curriculum_7days.json"
TIMEZONE = ZoneInfo("Europe/Istanbul")


def get_lesson(day: int | None = None) -> dict:
    data = json.loads(CURRICULUM.read_text(encoding="utf-8"))
    if not data:
        raise ValueError("The curriculum is empty")

    if day is not None:
        if day < 1 or day > len(data):
            raise ValueError(f"day must be between 1 and {len(data)}")
        return data[day - 1]

    day_of_year = datetime.datetime.now(TIMEZONE).timetuple().tm_yday
    return data[(day_of_year - 1) % len(data)]


def get_today_lesson() -> dict:
    return get_lesson()
