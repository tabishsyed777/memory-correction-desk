from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from desk import Desk


def replay(path, rounds=100):
    editor, assistant = Desk(path), Desk(path)
    stale = 0
    elapsed = []
    for i in range(rounds):
        city = ("Mumbai", "Pune")[i % 2]
        editor.correct("demo", "city", city, i)
        start = perf_counter()
        result = assistant.answer("demo", f"chat-{i}", "city")
        elapsed.append((perf_counter() - start) * 1000)
        stale += result != f"city: {city}"
    print("Last two answers and their sources:", editor.history("demo")[-2:])
    print(f"{stale}/{rounds} stale answers. Max first read after commit: {max(elapsed):.3f} ms")
    return stale


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        raise SystemExit(bool(replay(Path(folder) / "demo.sqlite")))
