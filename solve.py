"""Search for good solutions with AMPL: IPOPT (local) on squares.mod, CBC (LP) on squares_lp.mod, Couenne (global) on squares_poly.mod."""
import re

import numpy as np
from amplpy import AMPL

from packing import Solution, grid_packing, is_valid, separating_directions

IMPROVEMENT = 1e-6          # smallest side reduction needed to accept a new solution
NEARLY_REPAIRED = 1e-2      # total overlap below which we try to finish with the strict model


# --- Simple transformations of a solution

def is_better(candidate, best):
    """Tell whether `candidate` is valid and has a strictly smaller box than `best`."""
    return is_valid(candidate) and candidate.side < best.side - IMPROVEMENT


def random_start(n, side, rng):
    """Return n squares placed and rotated at random in a box of side `side`."""
    x = rng.uniform(0.5, side - 0.5, n)
    y = rng.uniform(0.5, side - 0.5, n)
    angle = rng.uniform(0, np.pi / 2, n)
    return Solution(x, y, angle, side)


def shake(solution, strength, rng):
    """Return the solution with positions and angles perturbed by at most `strength`."""
    n = len(solution.x)
    x = np.array(solution.x) + rng.uniform(-strength, strength, n)
    y = np.array(solution.y) + rng.uniform(-strength, strength, n)
    angle = np.clip(np.array(solution.angle) + rng.uniform(-strength, strength, n), 0, np.pi / 2)
    return Solution(x, y, angle, solution.side)


def shrink(solution, new_side):
    """Move the centers closer (scaling) to bring the solution into a box of side `new_side`."""
    ratio = new_side / solution.side
    x = [coordinate * ratio for coordinate in solution.x]
    y = [coordinate * ratio for coordinate in solution.y]
    return Solution(x, y, list(solution.angle), new_side)


# --- Talking to AMPL (model squares.mod, solver IPOPT)

def initial_lines(x, y):
    """Return, for each pair, the perpendicular bisector of the two centers as the initial separating line."""
    phi, offset = {}, {}
    n = len(x)
    for i in range(n):
        for j in range(i + 1, n):
            direction = np.arctan2(y[j] - y[i], x[j] - x[i])
            middle_x = (x[i] + x[j]) / 2
            middle_y = (y[i] + y[j]) / 2
            phi[i + 1, j + 1] = direction
            offset[i + 1, j + 1] = middle_x * np.cos(direction) + middle_y * np.sin(direction)
    return phi, offset


def load_model(start):
    """Open AMPL with squares.mod, IPOPT, the Side objective and `start` as starting point."""
    n = len(start.x)
    ampl = AMPL()
    ampl.read("squares.mod")
    ampl.param["n"] = n
    ampl.option["solver"] = "ipopt"
    ampl.option["ipopt_options"] = "max_iter=500"
    ampl.eval("objective Side;")           

    phi, offset = initial_lines(start.x, start.y)
    ampl.var["side"].set_value(start.side)
    ampl.var["x"].set_values({i + 1: start.x[i] for i in range(n)})
    ampl.var["y"].set_values({i + 1: start.y[i] for i in range(n)})
    ampl.var["angle"].set_values({i + 1: start.angle[i] for i in range(n)})
    ampl.var["phi"].set_values(phi)
    ampl.var["offset"].set_values(offset)
    return ampl


def read_solution(ampl, n):
    """Return the solution currently stored in AMPL."""
    x = [ampl.var["x"][i + 1].value() for i in range(n)]
    y = [ampl.var["y"][i + 1].value() for i in range(n)]
    angle = [ampl.var["angle"][i + 1].value() for i in range(n)]
    return Solution(x, y, angle, ampl.var["side"].value())


# --- The three uses of the model: strict, penalized, repair

def run_ipopt(start):
    """Locally optimize `start` with IPOPT (strict model) and return the resulting solution."""
    ampl = load_model(start)
    ampl.solve(verbose=False)
    solution = read_solution(ampl, len(start.x))
    ampl.close()
    return solution


def run_penalty(start, weights=(0.1, 1, 10, 100)):
    """Allow overlaps with an increasing penalty, then forbid them (strict model)."""
    ampl = load_model(start)
    ampl.param["max_overlap"] = 1
    for weight in weights:
        ampl.param["weight"] = weight
        ampl.solve(verbose=False)          # restarts from the solution of the previous weight
    ampl.param["max_overlap"] = 0
    ampl.param["weight"] = 0
    ampl.solve(verbose=False)              # final strict pass: no overlap left
    solution = read_solution(ampl, len(start.x))
    ampl.close()
    return solution


def run_repair(start):
    """In the box of `start` (fixed side), minimize the overlaps; return the solution and their sum."""
    ampl = load_model(start)
    ampl.var["side"].fix(start.side)
    ampl.param["max_overlap"] = 1
    ampl.eval("objective Total_overlap;")
    ampl.solve(verbose=False)
    solution = read_solution(ampl, len(start.x))
    total_overlap = ampl.get_value("sum {(i, j) in PAIRS} overlap[i, j]")
    ampl.close()
    return solution, total_overlap


# --- Method 1: random starts + shaking (basin hopping)

def improve_by_shaking(solution, shakes, strength, rng):
    """Shake the solution and re-optimize it `shakes` times, keeping only improvements."""
    best = solution
    for _ in range(shakes):
        candidate = run_ipopt(shake(best, strength, rng))
        if is_better(candidate, best):
            best = candidate
    return best


def local_start(n, rng, penalty):
    """Return a first local minimum: loose start + IPOPT, or tight start + penalty (penalty=True)."""
    if penalty:
        return run_penalty(random_start(n, np.sqrt(n), rng))
    return run_ipopt(random_start(n, np.ceil(np.sqrt(n)) + 1, rng))


def solve_n(n, starts, shakes, strength=0.3, seed=0, penalty=False):
    """Return the best valid solution: several random starts, each improved by shaking."""
    rng = np.random.default_rng(seed)
    best = grid_packing(n)
    for _ in range(starts):
        solution = local_start(n, rng, penalty)
        if not is_valid(solution):
            continue
        solution = improve_by_shaking(solution, shakes, strength, rng)
        if is_better(solution, best):
            best = solution
    return best


# --- Method 2: shrink the box, allow overlaps, repair (squeeze)

def polish(repaired, side):
    """Finish an almost repaired solution with strict IPOPT; return it if it is valid and fits in `side`, else None."""
    polished = run_ipopt(repaired)         # the quadratic penalty is not exact: finish with the strict model
    if is_valid(polished) and polished.side <= side + IMPROVEMENT:
        return polished
    return None


def repair(solution, attempts, strength, rng):
    """Look for a valid configuration in the box of `solution`; return None on failure."""
    current = solution
    least_overlapping, smallest_overlap = None, np.inf
    for _ in range(attempts):
        repaired, total_overlap = run_repair(current)
        if total_overlap < smallest_overlap:
            least_overlapping, smallest_overlap = repaired, total_overlap
        if total_overlap < NEARLY_REPAIRED:
            polished = polish(repaired, solution.side)
            if polished is not None:
                return polished
        current = shake(least_overlapping, strength, rng)
    return None


def squeeze(solution, step, rng, min_step=0.005, attempts=20, strength=0.5):
    """Shrink the box by `step` and repair; halve the step when the repair fails."""
    best = solution
    while step >= min_step:
        repaired = repair(shrink(best, best.side - step), attempts, strength, rng)
        if repaired is None:
            step /= 2
        else:
            best = repaired
    return best


# --- Linear polishing: fixed angles and lines, LP solved by CBC (model squares_lp.mod)

def run_lp_polish(solution):
    """Fix the angles and the directions of the separating lines, then minimize the side with an LP solved by CBC."""
    n = len(solution.x)
    ampl = AMPL()
    ampl.read("squares_lp.mod")
    ampl.param["n"] = n
    ampl.param["angle"] = {i + 1: solution.angle[i] for i in range(n)}
    if n > 1:
        ampl.param["phi"] = separating_directions(solution)
    ampl.option["solver"] = "cbc"
    ampl.solve(verbose=False)
    x = [ampl.var["x"][i + 1].value() for i in range(n)]
    y = [ampl.var["y"][i + 1].value() for i in range(n)]
    polished = Solution(x, y, list(solution.angle), ampl.var["side"].value())
    ampl.close()
    return polished


# --- Comparison: global solver Couenne (model squares_poly.mod)

def write_couenne_options(time_limit):
    """Write couenne.opt, the file where Couenne reads its time limit."""
    with open("couenne.opt", "w") as file:
        file.write(f"time_limit {time_limit}\n")


def read_poly_solution(ampl, n):
    """Return the solution of squares_poly.mod, recovering the angle from (cos, sin) = (c, s)."""
    x = [ampl.var["x"][i + 1].value() for i in range(n)]
    y = [ampl.var["y"][i + 1].value() for i in range(n)]
    angle = [np.arctan2(ampl.var["s"][i + 1].value(), ampl.var["c"][i + 1].value()) for i in range(n)]
    return Solution(x, y, angle, ampl.var["side"].value())


def run_couenne(n, time_limit):
    """Solve squares_poly.mod with Couenne; return the solution and the proven lower bound."""
    write_couenne_options(time_limit)
    ampl = AMPL()
    ampl.read("squares_poly.mod")
    ampl.param["n"] = n
    ampl.option["solver"] = "couenne"
    report = ampl.get_output("solve;")
    lower_bound = float(re.search(r"Lower bound:\s+(\S+)", report).group(1))
    solution = read_poly_solution(ampl, n)
    ampl.close()
    return solution, lower_bound
