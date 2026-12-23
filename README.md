# Minesweeper Logic Blitz: Fastest Safe-Cell Solver

My entry for make.fun's
[Minesweeper Logic Blitz: Fastest Safe-Cell Solver](https://make.fun/bounty/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af)
($26.74 pool, top 5).

[![make.fun · u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af](https://make.fun/badge/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af.svg)](https://make.fun/bounty/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af)
[![rank](https://make.fun/badge/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af/him6794/makefun-minesweeper-fd1e26af/rank.svg)](https://make.fun/bounty/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af)
[![reward](https://make.fun/badge/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af/him6794/makefun-minesweeper-fd1e26af/reward.svg)](https://make.fun/bounty/u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minesweeper-logic-blitz-fastest-safe-cell-fd1e26af)

## Approach

`main.py` finds the unknown cells that are mines (or safe) in
every placement of exactly `M` mines consistent with all
revealed digits. Unknown cells next to a digit form the
frontier; the rest are free. The frontier splits into connected
components linked by shared digits, and each component is
enumerated by backtracking with unit propagation (a digit that
still needs all its remaining neighbours forces them to be
mines; one that needs none forces them safe). Per component it
records, for each possible mine count, the AND/OR masks of
cells that are mines in all / some solutions, stopping early
once every relevant count is saturated. A DP over components
then combines counts against `M` and the free cells, so a cell
is forced only when every globally feasible combination agrees
on it. It reads each `/input/<id>.in` and writes
`/output/<id>.out`, honouring `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR`. Verified against all 3 public examples
(the 28-board practice file solves in ~3.7 s). License: MIT —
see `LICENSE`.
