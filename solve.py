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
