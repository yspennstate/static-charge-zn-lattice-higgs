The programs are in `code/` and need Python 3 with numpy and scipy.

- `transfer.py`: the exact transfer matrix of the Z2 model on a small spatial grid, with and without a static
  charge, and the one-particle model it is compared with.
- `run_checks.py`: checks of the Walsh formula and the comparison with the one-particle model.
- `data.py`: computes the numbers behind the figures and writes them to `data/*.json`. It takes a few minutes.
- `figures.py`: writes the pictures in `figs/` from the files in `data/`.
- `magnetic_figures.py`: the two pictures of the section on magnetic charges (standard library only).
