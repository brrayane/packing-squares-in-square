"""Recherche de bonnes solutions avec AMPL : IPOPT (local) sur squares.mod, CBC (LP) sur squares_lp.mod, Couenne (global) sur squares_poly.mod."""
import re

import numpy as np
from amplpy import AMPL

from packing import Solution, grid_packing, is_valid, separating_directions

IMPROVEMENT = 1e-6          # gain minimal sur le côté pour accepter une nouvelle solution
NEARLY_REPAIRED = 1e-2      # chevauchement total en dessous duquel on tente de finir en strict


# --- Transformations simples d'une solution

def is_better(candidate, best):
    """Dit si `candidate` est valide et a une boîte strictement plus petite que `best`."""
    return is_valid(candidate) and candidate.side < best.side - IMPROVEMENT


def random_start(n, side, rng):
    """Renvoie n carrés placés et tournés au hasard dans une boîte de côté `side`."""
    x = rng.uniform(0.5, side - 0.5, n)
    y = rng.uniform(0.5, side - 0.5, n)
    angle = rng.uniform(0, np.pi / 2, n)
    return Solution(x, y, angle, side)


def shake(solution, strength, rng):
    """Renvoie la solution avec les positions et les angles perturbés d'au plus `strength`."""
    n = len(solution.x)
    x = np.array(solution.x) + rng.uniform(-strength, strength, n)
    y = np.array(solution.y) + rng.uniform(-strength, strength, n)
    angle = np.clip(np.array(solution.angle) + rng.uniform(-strength, strength, n), 0, np.pi / 2)
    return Solution(x, y, angle, solution.side)


def shrink(solution, new_side):
    """Rapproche les centres (homothétie) pour faire entrer la solution dans une boîte de côté `new_side`."""
    ratio = new_side / solution.side
    x = [coordinate * ratio for coordinate in solution.x]
    y = [coordinate * ratio for coordinate in solution.y]
    return Solution(x, y, list(solution.angle), new_side)


# --- Dialogue avec AMPL (modèle squares.mod, solveur IPOPT)

def initial_lines(x, y):
    """Renvoie, pour chaque paire, la médiatrice des deux centres comme droite séparatrice de départ."""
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
    """Ouvre AMPL avec squares.mod, IPOPT, l'objectif Side et `start` comme point de départ."""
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
    """Renvoie la solution actuellement stockée dans AMPL."""
    x = [ampl.var["x"][i + 1].value() for i in range(n)]
    y = [ampl.var["y"][i + 1].value() for i in range(n)]
    angle = [ampl.var["angle"][i + 1].value() for i in range(n)]
    return Solution(x, y, angle, ampl.var["side"].value())


# --- Les trois usages du modèle : strict, pénalisé, réparation

def run_ipopt(start):
    """Optimise localement `start` avec IPOPT (modèle strict) et renvoie la solution obtenue."""
    ampl = load_model(start)
    ampl.solve(verbose=False)
    solution = read_solution(ampl, len(start.x))
    ampl.close()
    return solution


def run_penalty(start, weights=(0.1, 1, 10, 100)):
    """Autorise les chevauchements en les pénalisant de plus en plus, puis les interdit (modèle strict)."""
    ampl = load_model(start)
    ampl.param["max_overlap"] = 1
    for weight in weights:
        ampl.param["weight"] = weight
        ampl.solve(verbose=False)          # repart de la solution du poids précédent
    ampl.param["max_overlap"] = 0
    ampl.param["weight"] = 0
    ampl.solve(verbose=False)              # dernier passage strict : plus aucun chevauchement
    solution = read_solution(ampl, len(start.x))
    ampl.close()
    return solution


def run_repair(start):
    """Dans la boîte de `start` (côté fixé), minimise les chevauchements ; renvoie la solution et leur somme."""
    ampl = load_model(start)
    ampl.var["side"].fix(start.side)
    ampl.param["max_overlap"] = 1
    ampl.eval("objective Total_overlap;")
    ampl.solve(verbose=False)
    solution = read_solution(ampl, len(start.x))
    total_overlap = ampl.get_value("sum {(i, j) in PAIRS} overlap[i, j]")
    ampl.close()
    return solution, total_overlap


# --- Méthode 1 : départs aléatoires + secousses (basin hopping)

def improve_by_shaking(solution, shakes, strength, rng):
    """Secoue la solution puis la ré-optimise `shakes` fois, en ne gardant que les améliorations."""
    best = solution
    for _ in range(shakes):
        candidate = run_ipopt(shake(best, strength, rng))
        if is_better(candidate, best):
            best = candidate
    return best


def local_start(n, rng, penalty):
    """Renvoie un premier minimum local : départ large + IPOPT, ou départ serré + pénalité (penalty=True)."""
    if penalty:
        return run_penalty(random_start(n, np.sqrt(n), rng))
    return run_ipopt(random_start(n, np.ceil(np.sqrt(n)) + 1, rng))


def solve_n(n, starts, shakes, strength=0.3, seed=0, penalty=False):
    """Renvoie la meilleure solution valide : plusieurs départs aléatoires, chacun amélioré par secousses."""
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


# --- Méthode 2 : rétrécir la boîte, autoriser les chevauchements, réparer (squeeze)

def polish(repaired, side):
    """Finit une solution presque réparée avec IPOPT strict ; la renvoie si elle est valide et tient dans `side`, sinon None."""
    polished = run_ipopt(repaired)         # la pénalité quadratique n'est pas exacte : on finit en strict
    if is_valid(polished) and polished.side <= side + IMPROVEMENT:
        return polished
    return None


def repair(solution, attempts, strength, rng):
    """Cherche une configuration valide dans la boîte de `solution` ; renvoie None si échec."""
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
    """Rétrécit la boîte de `step` et répare ; divise le pas par 2 quand la réparation échoue."""
    best = solution
    while step >= min_step:
        repaired = repair(shrink(best, best.side - step), attempts, strength, rng)
        if repaired is None:
            step /= 2
        else:
            best = repaired
    return best


# --- Polissage linéaire : angles et droites fixés, LP résolu par CBC (modèle squares_lp.mod)

def run_lp_polish(solution):
    """Fixe les angles et les droites séparatrices, puis minimise le côté par un LP résolu avec CBC."""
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


# --- Comparaison : solveur global Couenne (modèle squares_poly.mod)

def write_couenne_options(time_limit):
    """Écrit couenne.opt, le fichier où Couenne lit sa limite de temps."""
    with open("couenne.opt", "w") as file:
        file.write(f"time_limit {time_limit}\n")


def read_poly_solution(ampl, n):
    """Renvoie la solution de squares_poly.mod, l'angle étant retrouvé à partir de (cos, sin) = (c, s)."""
    x = [ampl.var["x"][i + 1].value() for i in range(n)]
    y = [ampl.var["y"][i + 1].value() for i in range(n)]
    angle = [np.arctan2(ampl.var["s"][i + 1].value(), ampl.var["c"][i + 1].value()) for i in range(n)]
    return Solution(x, y, angle, ampl.var["side"].value())


def run_couenne(n, time_limit):
    """Résout squares_poly.mod avec Couenne ; renvoie la solution et la borne inférieure prouvée."""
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
