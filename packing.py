"""Geometry of the problem: what a solution is, and how to verify, save and draw it."""
import json
import os
from typing import NamedTuple

import numpy as np

TOLERANCE = 1e-6            # accepted overflow and overlap (numerical precision)


class Solution(NamedTuple):
    """N unit squares with centers (x[i], y[i]) and rotations angle[i] (radians), in the box [0, side]²."""
    x: list
    y: list
    angle: list
    side: float


def square_axes(angle):
    """Return the two side directions (u, v) of a square rotated by `angle`."""
    u = np.array([np.cos(angle), np.sin(angle)])
    v = np.array([-np.sin(angle), np.cos(angle)])
    return u, v


def square_corners(x, y, angle):
    """Return the 4 corners (4x2 array) of the unit square centered at (x, y)."""
    u, v = square_axes(angle)
    center = np.array([x, y])
    return np.array([center + u / 2 + v / 2,
                     center - u / 2 + v / 2,
                     center - u / 2 - v / 2,
                     center + u / 2 - v / 2])


def overflow(corners, side):
    """Return how far a corner sticks out of the box [0, side]², at most."""
    return max(0.0, -corners.min(), corners.max() - side)


def projection_overlap(corners_a, corners_b, axis):
    """Return the overlap of the projections of two squares on `axis` (< 0: separated)."""
    projection_a = corners_a @ axis
    projection_b = corners_b @ axis
    return min(projection_a.max(), projection_b.max()) - max(projection_a.min(), projection_b.min())


def penetration(corners_a, angle_a, corners_b, angle_b):
    """Return the overlap depth of two squares (<= 0: disjoint), by the separating axis theorem."""
    axes = [*square_axes(angle_a), *square_axes(angle_b)]
    return min(projection_overlap(corners_a, corners_b, axis) for axis in axes)


def separation_gap(corners_a, corners_b, axis):
    """Return the gap along `axis` between square a (before) and square b (after); >= 0 if the axis separates them."""
    return (corners_b @ axis).min() - (corners_a @ axis).max()


def separating_direction(corners_a, angle_a, corners_b, angle_b):
    """Return the angle of the axis (normal of a side, in either direction) that best separates a from b."""
    normals = [*square_axes(angle_a), *square_axes(angle_b)]
    candidates = normals + [-normal for normal in normals]
    best_axis = max(candidates, key=lambda axis: separation_gap(corners_a, corners_b, axis))
    return np.arctan2(best_axis[1], best_axis[0])


def all_corners(solution):
    """Return the list of corners of each square of the solution."""
    return [square_corners(x, y, angle) for x, y, angle in zip(solution.x, solution.y, solution.angle)]


def separating_directions(solution):
    """Return, for each pair (i, j) numbered as in AMPL, the angle of the axis that best separates i from j."""
    corners = all_corners(solution)
    phi = {}
    for i in range(len(corners)):
        for j in range(i + 1, len(corners)):
            phi[i + 1, j + 1] = separating_direction(corners[i], solution.angle[i], corners[j], solution.angle[j])
    return phi


def verify(solution):
    """Measure the largest overflow and overlap; the solution is valid if both are <= TOLERANCE."""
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
    """Tell whether the solution passes the verifier."""
    return verify(solution)["ok"]


def is_perfect_square(n):
    """Tell whether n is a perfect square (the grid is then optimal)."""
    k = int(round(np.sqrt(n)))
    return k * k == n


def grid_packing(n):
    """Return the baseline solution: a k x k grid with k = ceil(sqrt(n))."""
    k = int(np.ceil(np.sqrt(n)))
    x = [i % k + 0.5 for i in range(n)]
    y = [i // k + 0.5 for i in range(n)]
    return Solution(x, y, [0.0] * n, float(k))


def packing_5():
    """Return the known optimal solution for n = 5 (one square at 45° in the center)."""
    side = 2 + 1 / np.sqrt(2)
    low, high, middle = 0.5, side - 0.5, side / 2
    x = [low, high, low, high, middle]
    y = [low, low, high, high, middle]
    angle = [0, 0, 0, 0, np.pi / 4]
    return Solution(x, y, angle, side)


def save_solution(path, solution, method, seconds):
    """Write the solution, the method, the computing time and the verifier's verdict to the JSON file `path`."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    result = {"n": len(solution.x), "side": float(solution.side), "method": method, "seconds": round(seconds, 1),
              "x": [float(value) for value in solution.x],
              "y": [float(value) for value in solution.y],
              "angle": [float(value) for value in solution.angle],
              "check": verify(solution)}
    with open(path, "w") as file:
        json.dump(result, file, indent=1)


def load_solution(path):
    """Read a solution written by save_solution."""
    with open(path) as file:
        result = json.load(file)
    return Solution(result["x"], result["y"], result["angle"], result["side"])


def is_straight(angle):
    """Tell whether a square rotated by `angle` has its sides parallel to the box (multiple of 90°, within 0.001 rad)."""
    remainder = angle % (np.pi / 2)
    return min(remainder, np.pi / 2 - remainder) < 1e-3


def draw(solution, ax=None):
    """Draw the solution: straight squares in blue, rotated squares in orange."""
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
