"""Compare le solveur global Couenne (temps limité) avec IPOPT pour n = 1..n_max ; résumé dans results_couenne.json."""
import json
import sys
import time

import solve
from packing import verify


def main(n_max, time_limit):
    """Lance Couenne sur chaque n, vérifie sa solution, puis la finit avec IPOPT strict."""
    summary = []
    for n in range(1, n_max + 1):
        start_time = time.time()
        solution, lower_bound = solve.run_couenne(n, time_limit)
        seconds = time.time() - start_time
        check = verify(solution)
        polished = solve.run_ipopt(solution)     # la tolérance de Couenne est plus lâche que la nôtre
        row = {"n": n, "upper_bound": solution.side, "lower_bound": lower_bound, "seconds": round(seconds, 1),
               "valid": check["ok"], "overlap": check["overlap"],
               "polished_side": polished.side, "polished_valid": verify(polished)["ok"]}
        summary.append(row)
        print(row, flush=True)
        with open("results_couenne.json", "w") as file:
            json.dump(summary, file, indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
