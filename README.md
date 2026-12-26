# Can a Shortest Path Visit Every Face? Complete proof and programs

Supplement to the paper "Can a Shortest Path Visit Every Face? Two Conjectures Settled" by Hanyu Yang.

**Result.** Some bipyramids have a shortest path that visits every face. Regular bipyramids, and truncated or chamfered regular solids with equal cuts, have none.

The paper explains the result and the idea of the proof. This repository has the rest.

## Files

- `proof/faces-proof.pdf`: the complete proof. The LaTeX source is next to it.
- `programs/`: the programs, the data and their description, `programs/README.md`.
- `SHA256SUMS`: checksums of all files. `./check_files.sh` compares them.

## Check the computer part

Run `cd programs && ./verify.sh WORKDIR`. Time: about a minute. What each step needs is in `programs/README.md`.

## How this was made

The arguments, the programs and the text were produced by large language models (Claude, by Anthropic), directed by the author, and reviewed by such models. No person has checked the proof. It has not been peer reviewed.

## Licence

Everything in `programs/`: MIT. Everything else: CC BY 4.0. See `LICENSE`.
