# Memory Correction Desk

A local Python prototype for correcting assistant preferences across sessions. If you move from Mumbai to Pune, the next session checks the saved revision before reusing a cached city. Each answer records which version it used.

## Run the replay

From the repository root with Python 3.11 or later, run:

```sh
python3 demo.py
python3 -m unittest discover -s tests -v
```

The demo alternates between two cities 100 times using separate editor and reader connections. It prints the stale-answer count, maximum first-read latency after a commit and the last two answer references. It uses a temporary database and exits nonzero on stale answers.

## Try an edit

```python
from desk import Desk
desk = Desk("local.sqlite")
print(desk.history("alex"))
desk.correct("alex", "language", "Hindi", expected=0)
print(desk.answer("alex", "first", "language"))
desk.correct("alex", "language", "English", expected=1)
print(desk.answer("alex", "second", "language"))
print(desk.history("alex"))
```

Use a fresh file for this example. A stale edit raises Conflict. Passing None retires a fact from future answers while retaining previous values in history. This is a single-machine demonstration using synthetic preferences and deterministic responses. Owner IDs separate records but provide no authentication. Historical values remain in plaintext. Use sample data only.
