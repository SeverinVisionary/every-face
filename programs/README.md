# Can a Shortest Path Visit Every Face? Programs and data

In this folder "the paper" means the complete proof, `../proof/faces-proof.pdf`. Numbers of lemmas and propositions are those of that text.

This folder belongs to the paper of the same name by Hanyu Yang. The complete proof is in the folder `proof/`; the number of Proposition 5 below is the one there. The proofs of the theorems do not use these programs. The programs confirm the examples, and they give the numbers in Table 1.

**One command repeats every check:** `./verify.sh WORKDIR`. It needs g++ and Python 3 (standard library only) and takes about a minute. The last line must be `ALL OK`. The output of one run is in `results/verify.txt`.

The programs and this text were produced by large language models (Claude, by Anthropic), directed by the author. At the time of writing no person has checked them.

| folder | what it holds |
|---|---|
| `paths/` | Solids with exact corners, two points on each, and the faces that the shortest path between them visits. `triangle.txt` is the bipyramid drawn in the paper. `solid.py` explains the files and tests the solids exactly. `check_a.py` proves that the path is the only shortest one, with whole numbers that enclose the true values. `check_b.cpp` does the same with pairs of doubles and another way of unfolding; that the faces are exactly flat is tested only by `solid.py` |
| `mirrors/` | `count_a.py`: the upper bounds of Table 1, from the lists of faces alone. `count_b.py`: the same numbers from exact mirror planes; it reads the lists of faces through `solid.py`, does its own walks, and compares its numbers with those of `count_a.py` |
| `tests/` | `known_answer.py`: Dudeney's room, 40 feet over five sides. `damaged.py`: planted errors; both checkers must refuse all of them. `random_bipyramids.py`: random bipyramids to which Proposition 5 applies; the predicted order of all faces must be right |

License: MIT, see `LICENSE`.
