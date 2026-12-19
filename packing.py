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
