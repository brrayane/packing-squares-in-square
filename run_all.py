"""Method 1 (random starts + shaking) for n = n_min..n_max; results in results/n.json."""
import sys
import time

import solve
from packing import grid_packing, is_perfect_square, save_solution


def solve_one(n):
    """Return the solution for n and its method: the grid if n is a perfect square, shaking otherwise."""
    if is_perfect_square(n):
        return grid_packing(n), "grid"
    return solve.solve_n(n, starts=2, shakes=15), "shaking"


def main(n_min, n_max):
    """Solve and save each n from n_min to n_max."""
    for n in range(n_min, n_max + 1):
        start_time = time.time()
        solution, method = solve_one(n)
        seconds = time.time() - start_time
        save_solution(f"results/{n}.json", solution, method, seconds)
        print(n, round(solution.side, 5), method, round(seconds), "s", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
