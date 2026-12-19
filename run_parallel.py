"""Méthode 2 (squeeze) et graines supplémentaires, lancées en parallèle : une tâche par processus."""
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import solve
from packing import grid_packing, is_perfect_square, load_solution, save_solution

SEEDS = [1, 2, 3]
SEED_N = [11] + list(range(17, 36))         # les n où de nouvelles graines valent la peine


def method_1_solution(n):
    """Renvoie la solution de la méthode 1 (results/n.json), ou la grille si n n'a pas été calculé (n > 30)."""
    path = f"results/{n}.json"
    if os.path.exists(path):
        return load_solution(path)
    return grid_packing(n)


def squeeze_task(n):
    """Améliore la solution de la méthode 1 par squeeze ; sauve dans results_squeeze/."""
    start_time = time.time()
    squeezed = solve.squeeze(method_1_solution(n), step=0.1, rng=np.random.default_rng(0))
    save_solution(f"results_squeeze/{n}.json", squeezed, "squeeze", time.time() - start_time)
    return f"squeeze n={n}: {squeezed.side:.5f}"


def seed_task(n, seed):
    """Nouveaux départs aléatoires (graine `seed`) + secousses, puis squeeze ; sauve dans results_extra/seed<seed>/."""
    start_time = time.time()
    shaken = solve.solve_n(n, starts=2, shakes=15, seed=seed)
    squeezed = solve.squeeze(shaken, step=0.1, rng=np.random.default_rng(seed))
    save_solution(f"results_extra/seed{seed}/{n}.json", squeezed, f"shaking+squeeze seed {seed}", time.time() - start_time)
    return f"seed {seed} n={n}: {squeezed.side:.5f}"


def run_task(task):
    """Exécute une tâche ("seed", n, seed) ou ("squeeze", n)."""
    if task[0] == "seed":
        return seed_task(task[1], task[2])
    return squeeze_task(task[1])


def all_tasks():
    """Renvoie les tâches : les graines d'abord, puis squeeze des plus grands n aux plus petits (grilles exclues)."""
    seed_tasks = [("seed", n, seed) for seed in SEEDS for n in SEED_N if not is_perfect_square(n)]
    squeeze_tasks = [("squeeze", n) for n in range(100, 1, -1) if not is_perfect_square(n)]
    return seed_tasks + squeeze_tasks


if __name__ == "__main__":
    workers = int(sys.argv[1])
    with Pool(workers) as pool:
        for message in pool.imap_unordered(run_task, all_tasks()):
            print(message, flush=True)
