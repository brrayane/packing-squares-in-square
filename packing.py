"""Géométrie du problème : ce qu'est une solution, comment la vérifier, la sauver, la dessiner."""
import json
import os
from typing import NamedTuple

import numpy as np

TOLERANCE = 1e-6            # dépassement et chevauchement acceptés (précision numérique)


class Solution(NamedTuple):
    """N carrés unitaires de centres (x[i], y[i]) et de rotations angle[i] (radians), dans la boîte [0, side]²."""
    x: list
    y: list
    angle: list
    side: float


def square_axes(angle):
    """Renvoie les deux directions (u, v) des côtés d'un carré tourné de `angle`."""
    u = np.array([np.cos(angle), np.sin(angle)])
    v = np.array([-np.sin(angle), np.cos(angle)])
    return u, v


def square_corners(x, y, angle):
    """Renvoie les 4 coins (tableau 4x2) du carré unitaire de centre (x, y)."""
    u, v = square_axes(angle)
    center = np.array([x, y])
    return np.array([center + u / 2 + v / 2,
                     center - u / 2 + v / 2,
                     center - u / 2 - v / 2,
                     center + u / 2 - v / 2])


def overflow(corners, side):
    """Renvoie de combien un coin dépasse au maximum de la boîte [0, side]²."""
    return max(0.0, -corners.min(), corners.max() - side)


def projection_overlap(corners_a, corners_b, axis):
    """Renvoie le recouvrement des projections de deux carrés sur `axis` (< 0 : séparés)."""
    projection_a = corners_a @ axis
    projection_b = corners_b @ axis
    return min(projection_a.max(), projection_b.max()) - max(projection_a.min(), projection_b.min())


def penetration(corners_a, angle_a, corners_b, angle_b):
    """Renvoie la profondeur de chevauchement de deux carrés (<= 0 : disjoints), par le théorème de l'axe séparateur."""
    axes = [*square_axes(angle_a), *square_axes(angle_b)]
    return min(projection_overlap(corners_a, corners_b, axis) for axis in axes)


def separation_gap(corners_a, corners_b, axis):
    """Renvoie l'écart le long de `axis` entre le carré a (avant) et le carré b (après) ; >= 0 si l'axe les sépare."""
    return (corners_b @ axis).min() - (corners_a @ axis).max()


def separating_direction(corners_a, angle_a, corners_b, angle_b):
    """Renvoie l'angle de l'axe (normale d'un côté, dans un sens ou l'autre) qui sépare le mieux a de b."""
    normals = [*square_axes(angle_a), *square_axes(angle_b)]
    candidates = normals + [-normal for normal in normals]
    best_axis = max(candidates, key=lambda axis: separation_gap(corners_a, corners_b, axis))
    return np.arctan2(best_axis[1], best_axis[0])


def all_corners(solution):
    """Renvoie la liste des coins de chaque carré de la solution."""
    return [square_corners(x, y, angle) for x, y, angle in zip(solution.x, solution.y, solution.angle)]


def separating_directions(solution):
    """Renvoie, pour chaque paire (i, j) numérotée comme dans AMPL, l'angle de l'axe qui sépare le mieux i de j."""
    corners = all_corners(solution)
    phi = {}
    for i in range(len(corners)):
        for j in range(i + 1, len(corners)):
            phi[i + 1, j + 1] = separating_direction(corners[i], solution.angle[i], corners[j], solution.angle[j])
    return phi


def verify(solution):
    """Mesure le dépassement et le chevauchement maximaux ; la solution est valide si les deux sont <= TOLERANCE."""
    corners = all_corners(solution)
    max_overflow = max(overflow(square, solution.side) for square in corners)
    max_overlap = 0.0
    for i in range(len(corners)):
        for j in range(i + 1, len(corners)):
            depth = penetration(corners[i], solution.angle[i], corners[j], solution.angle[j])
            max_overlap = max(max_overlap, depth)
    ok = bool(max_overflow <= TOLERANCE and max_overlap <= TOLERANCE)
    return {"ok": ok, "side": float(solution.side), "overflow": float(max_overflow), "overlap": float(max_overlap)}


def is_valid(solution):
    """Dit si la solution passe le vérificateur."""
    return verify(solution)["ok"]


def is_perfect_square(n):
    """Dit si n est un carré parfait (la grille est alors optimale)."""
    k = int(round(np.sqrt(n)))
    return k * k == n


def grid_packing(n):
    """Renvoie la solution de base : grille k x k avec k = ceil(sqrt(n))."""
    k = int(np.ceil(np.sqrt(n)))
    x = [i % k + 0.5 for i in range(n)]
    y = [i // k + 0.5 for i in range(n)]
    return Solution(x, y, [0.0] * n, float(k))


def packing_5():
    """Renvoie la solution optimale connue pour n = 5 (un carré à 45° au centre)."""
    side = 2 + 1 / np.sqrt(2)
    low, high, middle = 0.5, side - 0.5, side / 2
    x = [low, high, low, high, middle]
    y = [low, low, high, high, middle]
    angle = [0, 0, 0, 0, np.pi / 4]
    return Solution(x, y, angle, side)


def save_solution(path, solution, method, seconds):
    """Écrit la solution, la méthode, le temps de calcul et le verdict du vérificateur dans le fichier JSON `path`."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    result = {"n": len(solution.x), "side": float(solution.side), "method": method, "seconds": round(seconds, 1),
              "x": [float(value) for value in solution.x],
              "y": [float(value) for value in solution.y],
              "angle": [float(value) for value in solution.angle],
              "check": verify(solution)}
    with open(path, "w") as file:
        json.dump(result, file, indent=1)


def load_solution(path):
    """Lit une solution écrite par save_solution."""
    with open(path) as file:
        result = json.load(file)
    return Solution(result["x"], result["y"], result["angle"], result["side"])


def is_straight(angle):
    """Dit si un carré tourné de `angle` a ses côtés parallèles à la boîte (angle multiple de 90°, à 0.001 rad près)."""
    remainder = angle % (np.pi / 2)
    return min(remainder, np.pi / 2 - remainder) < 1e-3


def draw(solution, ax=None):
    """Dessine la solution : carrés droits en bleu, carrés tournés en orange."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    if ax is None:
        _, ax = plt.subplots(figsize=(4, 4))
    for x, y, angle in zip(solution.x, solution.y, solution.angle):
        color = "tab:blue" if is_straight(angle) else "tab:orange"
        ax.add_patch(Polygon(square_corners(x, y, angle), facecolor=color, edgecolor="black", alpha=0.7))
    side = solution.side
    ax.plot([0, side, side, 0, 0], [0, 0, side, side, 0], "k-")
    ax.set_aspect("equal")
    ax.set_xlim(-0.1, side + 0.1)
    ax.set_ylim(-0.1, side + 0.1)
    ax.set_title(f"n = {len(solution.x)},  side = {side:.5f}")
    return ax
