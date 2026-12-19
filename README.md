# Packing unit squares in a square

Project for the course LINMA2471 (Optimization methods, UCLouvain, fall 2026).

**The problem.** Fit $N$ squares of side 1, without overlap and with rotations allowed, into the smallest possible square box, for each $N$ from 1 to 100.

**The approach.** A smooth and exact model written in AMPL, a local solver (IPOPT) restarted by random exploration, and an independent verifier that decides whether a solution is valid.

![Squeeze on N = 11: shaken solution, shrunk box with overlaps, repaired solution](figures/squeeze.png)

*The squeeze method on $N = 11$: start from a valid solution, shrink the box until squares overlap (red), then repair.*

## Results

My methods beat the $\lceil\sqrt N\rceil \times \lceil\sqrt N\rceil$ grid for 9 values of $N$ and recover the known optimum for $N = 5$ and $N = 10$:

| N | grid | my methods | best known side |
|---|---|---|---|
| 5 | 3 | **2.70711** | 2.70711 |
| 10 | 4 | **3.70711** | 3.70711 |
| 11 | 4 | 3.88675 | 3.87708 |
| 17 | 5 | 4.70711 | 4.67553 |
| 18 | 5 | 4.82776 | 4.82288 |
| 19 | 5 | 4.97657 | 4.88562 |
| 26 | 6 | 5.68383 | 5.62132 |
| 27 | 6 | 5.87694 | 5.70711 |
| 28 | 6 | 5.94281 | 5.82444 |

Beyond $N = 28$, they do no better than the grid.

`final_sides.csv` gives the best valid side for each $N$, with its origin: 66 values come from my methods and **34 are published records, imported and verified, which are not mine** (see [Sources](#sources)).

## The model

Two squares are disjoint if and only if a line separates them. For each pair $i < j$, the solver therefore chooses a line with direction $\varphi_{ij}$ and position $c_{ij}$:

$$
\begin{aligned}
\min \quad & s \\
\text{s.t.} \quad & 0 \le \text{corners of } i \le s \\
& \langle \text{corners of } i,\, n_{ij} \rangle \le c_{ij} \le \langle \text{corners of } j,\, n_{ij} \rangle, \quad n_{ij} = (\cos\varphi_{ij}, \sin\varphi_{ij})
\end{aligned}
$$

The formulation is exact, smooth and free of binary variables, with $O(N^2)$ constraints. It is still nonconvex: IPOPT only gives local minima.

## The methods

1. **Shaking (basin hopping)**: start from a random placement, optimize with IPOPT, perturb, repeat, and keep only verified improvements.
2. **Squeeze**: shrink the box, accept overlaps, repair them by minimizing $\sum o_{ij}^2$ with the side fixed, then finish with the strict model.
3. **L1 penalty**: allow overlaps at an increasing price. This variant explores less well than shaking.
4. **Linear polishing**: with fixed angles and separating directions, the problem becomes an LP, solved by CBC. The gain is about $10^{-8}$.
5. **Comparison with a global solver**: in 60 s per $N$, Couenne only proves optimality for $N = 1$.

## The files

| File | Role |
|---|---|
| `Barakate-Rayane.ipynb` | report: ideas, code, results and comments |
| `packing.py` | geometry, verifier, saving and drawing a solution |
| `solve.py` | all the solution methods |
| `squares.mod` | main model (IPOPT), strict or with overlaps |
| `squares_lp.mod` | linear model with fixed angles (CBC) |
| `squares_poly.mod` | polynomial, bounded model (Couenne) |
| `run_all.py` | runs method 1 |
| `run_parallel.py` | runs squeeze and extra seeds in parallel |
| `run_couenne.py` | runs the comparison with Couenne |
| `records.py` | best known sides |
| `import_records.py` | imports and verifies the published records |
| `results_external/` | imported records, one JSON file per $N$ |
| `results_couenne.json` | Couenne results |
| `figures/` | image shown in this README |
| `final_sides.csv` | final answer for $N = 1, \dots, 100$ |

The folders `results/`, `results_squeeze/`, `results_extra/` and `external_records/` are not versioned. The first three are recreated by the scripts. `external_records/` contains the records converted to text; it is only needed to rerun `import_records.py`, whose header explains how to obtain it. The notebook reads the first three: without them, it can be read with its saved results, but not fully re-executed.

## Usage

Installation (Python 3):

```bash
pip install numpy matplotlib amplpy
python -m amplpy.modules install coin   # IPOPT, CBC and Couenne
```

An AMPL license may be required for large $N$, since the demo version limits the size of the models.

Example:

```python
from packing import draw, verify
from solve import solve_n

solution = solve_n(10, starts=2, shakes=15)
print(verify(solution))     # side, overflow, overlap
draw(solution)
```

Rerunning the experiments:

```bash
python run_all.py 1 30          # method 1 for N = 1..30
python run_parallel.py 8        # squeeze and seeds, on 8 processes (long)
python run_couenne.py 5 60      # Couenne for N = 1..5, 60 s each
```

## Sources

- E. Friedman, [*Packing Unit Squares in Squares*](https://erich-friedman.github.io/papers/squares/squares.html), Electronic Journal of Combinatorics, DS7.
- [*Squares in Squares*](https://kingbird.myphotos.cc/packing/squares_in_squares.html), E. Friedman's page maintained by D. Ellsworth: sides in `records.py` and packings in `results_external/`.
- D. Ellsworth, [`parse_svg_packing.py`](https://github.com/Davidebyzero/packing_squares_in_squares__tools): conversion of the published packings to coordinates.
- [`jcottaar/packing`](https://github.com/jcottaar/packing) and the Kaggle contest [*Santa 2025*](https://www.kaggle.com/competitions/santa-2025/discussion).
- A. Wächter and L. T. Biegler, Mathematical Programming 106 (2006): IPOPT.
- D. J. Wales and J. P. K. Doye, J. Phys. Chem. A 101 (1997): basin hopping.
