"""Method 2 (squeeze) and extra seeds, run in parallel: one task per process."""
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import solve
from packing import grid_packing, is_perfect_square, load_solution, save_solution

SEEDS = [1, 2, 3]
SEED_N = [11] + list(range(17, 36))         # the n where new seeds are worth trying


def method_1_solution(n):
    """Return the solution of method 1 (results/n.json), or the grid if n was not computed (n > 30)."""
    path = f"results/{n}.json"
    if os.path.exists(path):
        return load_solution(path)
    return grid_packing(n)


def squeeze_task(n):
    """Improve the solution of method 1 with squeeze; save it in results_squeeze/."""
    start_time = time.time()
    squeezed = solve.squeeze(method_1_solution(n), step=0.1, rng=np.random.default_rng(0))
    save_solution(f"results_squeeze/{n}.json", squeezed, "squeeze", time.time() - start_time)
    return f"squeeze n={n}: {squeezed.side:.5f}"


def seed_task(n, seed):
    """New random starts (seed `seed`) + shaking, then squeeze; save in results_extra/seed<seed>/."""
    start_time = time.time()
    shaken = solve.solve_n(n, starts=2, shakes=15, seed=seed)
    squeezed = solve.squeeze(shaken, step=0.1, rng=np.random.default_rng(seed))
    save_solution(f"results_extra/seed{seed}/{n}.json", squeezed, f"shaking+squeeze seed {seed}", time.time() - start_time)
    return f"seed {seed} n={n}: {squeezed.side:.5f}"


def run_task(task):
    """Run a task ("seed", n, seed) or ("squeeze", n)."""
    if task[0] == "seed":
        return seed_task(task[1], task[2])
    return squeeze_task(task[1])


def all_tasks():
    """Return the tasks: seeds first, then squeeze from the largest n to the smallest (grids excluded)."""
    seed_tasks = [("seed", n, seed) for seed in SEEDS for n in SEED_N if not is_perfect_square(n)]
    squeeze_tasks = [("squeeze", n) for n in range(100, 1, -1) if not is_perfect_square(n)]
    return seed_tasks + squeeze_tasks


if __name__ == "__main__":
    workers = int(sys.argv[1])
    with Pool(workers) as pool:
        for message in pool.imap_unordered(run_task, all_tasks()):
            print(message, flush=True)
