"""Meilleurs côtés connus pour N = 1..100.

Source : E. Friedman, « Squares in Squares » (Erich's Packing Center), page maintenue par David Ellsworth :
https://kingbird.myphotos.cc/packing/squares_in_squares.html.
La page indique que, pour tout N non listé, la grille ceil(sqrt(N)) x ceil(sqrt(N)) est le meilleur packing connu.
"""
import numpy as np

SQRT2 = np.sqrt(2)
SQRT7 = np.sqrt(7)

# N -> côté, seulement pour les N où la page donne mieux que la grille ou une preuve d'optimalité
LISTED = {
    5: 2 + SQRT2 / 2,               # Göbel 1979, prouvé
    10: 3 + SQRT2 / 2,              # Göbel 1979, prouvé par Stromquist 2003
    11: 3.87708359002281,           # Trump 1979
    17: 4.67553009360455,           # Bidwell 1998
    18: 7 / 2 + SQRT7 / 2,          # Hämäläinen 1980
    19: 3 + 4 * SQRT2 / 3,          # Wainwright 1979
    26: 7 / 2 + 3 * SQRT2 / 2,      # Friedman 1997
    27: 5 + SQRT2 / 2,              # Göbel 1979
    28: 5.82444461667405,           # Ellsworth 2025
    29: 5.93383346267692,           # Schadt / Ellsworth 2025
    37: 6.59861960924436,           # Cantrell 2002
    38: 6 + SQRT2 / 2,              # Göbel 1979
    39: 6.81072208306864,           # Schadt / Ellsworth 2026
    40: 4 + 2 * SQRT2,              # Göbel 1979
    41: 6.92669309446880,           # Schadt / Ellsworth 2025
    50: 7 + 4 / 7,                  # Schadt / Ellsworth 2025
    51: 7.70079923541701,           # Schadt / Ellsworth 2026
    52: 7 + SQRT2 / 2,              # Göbel 1979
    53: 13 / 2 + SQRT7 / 2,         # Cantrell / Ellsworth
    54: 7.84666719284348,           # Cantrell 2005 / DeVincentis 2014
    55: 7.94577100750391,           # Schadt / Ellsworth 2026
    65: 5 + 5 * SQRT2 / 2,          # Göbel 1979
    66: 3 + 4 * SQRT2,              # Stenlund 1980
    67: 8 + SQRT2 / 2,              # Stenlund 1980
    68: 8.7987961402601,            # Brendberg 2023 et améliorations jusqu'en 2026
    69: 8.82719465572973,           # Morandi 2010 / Cantrell / Ellsworth 2026
    70: 8.88166675700900,           # DeVincentis 2014
    71: 8.94407155757031,           # Schadt / Ellsworth 2026
    82: 6 + 5 * SQRT2 / 2,          # Göbel 1979
    83: 9.63475764863108,           # Hajba 2024 / Chang / Ellsworth 2026
    84: 9 + SQRT2 / 2,              # Stenlund 1980
    85: 11 / 2 + 3 * SQRT2,         # Friedman 1997
    86: 17 / 2 + SQRT7 / 2,         # Friedman 1997
    87: 9.83881526994826,           # Ellsworth / Cantrell / Chang 2026
    88: 9.88815305375857,           # Ellsworth / Cantrell 2025
    89: 5 + 7 * SQRT2 / 2,          # Stenlund 1980
}


def record_side(n):
    """Renvoie le meilleur côté connu pour n (la grille si la page ne liste pas mieux)."""
    return float(LISTED.get(n, np.ceil(np.sqrt(n))))
