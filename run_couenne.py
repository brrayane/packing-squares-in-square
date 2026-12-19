"""Compare the global solver Couenne (limited time) with IPOPT for n = 1..n_max; summary in results_couenne.json."""
import json
import sys
import time

import solve
from packing import verify


def main(n_max, time_limit):
    """Run Couenne on each n, verify its solution, then finish it with strict IPOPT."""
    summary = []
    for n in range(1, n_max + 1):
        start_time = time.time()
        solution, lower_bound = solve.run_couenne(n, time_limit)
        seconds = time.time() - start_time
        check = verify(solution)
        polished = solve.run_ipopt(solution)     # Couenne's tolerance is looser than ours
        row = {"n": n, "upper_bound": solution.side, "lower_bound": lower_bound, "seconds": round(seconds, 1),
               "valid": check["ok"], "overlap": check["overlap"],
               "polished_side": polished.side, "polished_valid": verify(polished)["ok"]}
        summary.append(row)
        print(row, flush=True)
        with open("results_couenne.json", "w") as file:
            json.dump(summary, file, indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
