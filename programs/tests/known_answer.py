"""known_answer.py    Dudeney's spider and fly: check_a.py must find length 40, over five sides, in exactly two ways."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "paths"))
from check_a import run, ONE
path, best, found, chains, faces = run(os.path.join(HERE, "room.txt"), 40 * ONE + (ONE >> 40))
assert len(found) == 2 and path in [c for c, _ in found] and all(len(c) == 5 and l.l <= 40 * ONE <= l.h and l.h - l.l < ONE >> 100 for c, l in found)
print("DUDENEY'S ROOM: 40 feet, five sides, two ways: OK")
