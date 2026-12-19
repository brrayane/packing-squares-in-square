# Même modèle que squares.mod, mais polynomial (sans sin/cos) et entièrement borné,
# pour le solveur global Couenne. Un angle est remplacé par un vecteur unitaire (c, s).
# Les coins sont écrits en entier dans les contraintes : avec des variables définies
# (var corner_x = ...), Couenne renvoyait des solutions « optimales » qui violaient les contraintes.
#
# Coin (a, b) du carré i :  ( x[i] + (a*c[i] - b*s[i]) / 2 ,  y[i] + (a*s[i] + b*c[i]) / 2 )

param n;
param side_max = ceil(sqrt(n));       # la grille donne toujours une solution de ce côté

set SQUARES = 1..n;
set PAIRS = {i in SQUARES, j in SQUARES: i < j};
set SIGNS = {-1, 1};

# --- Variables de décision (toutes bornées : nécessaire au branch-and-bound spatial)
var side >= 1, <= side_max;
var x {SQUARES} >= 0.5, <= side_max - 0.5;
var y {SQUARES} >= 0.5, <= side_max - 0.5;
var c {SQUARES} >= 0, <= 1;           # (c, s) = (cos angle, sin angle) du carré i
var s {SQUARES} >= 0, <= 1;
var nx {PAIRS} >= -1, <= 1;           # normale (nx, ny) de la droite qui sépare i et j
var ny {PAIRS} >= -1, <= 1;
var offset {PAIRS} >= -2 * side_max, <= 2 * side_max;

minimize Side: side;

subject to unit_angle {i in SQUARES}: c[i] ^ 2 + s[i] ^ 2 = 1;
subject to unit_normal {(i, j) in PAIRS}: nx[i, j] ^ 2 + ny[i, j] ^ 2 = 1;

# --- Chaque coin dans la boîte [0, side]²
subject to inside_left   {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + (a * c[i] - b * s[i]) / 2 >= 0;
subject to inside_right  {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + (a * c[i] - b * s[i]) / 2 <= side;
subject to inside_bottom {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + (a * s[i] + b * c[i]) / 2 >= 0;
subject to inside_top    {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + (a * s[i] + b * c[i]) / 2 <= side;

# --- La droite (nx, ny, offset) sépare i et j
subject to i_below_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[i] + (a * c[i] - b * s[i]) / 2) * nx[i, j] + (y[i] + (a * s[i] + b * c[i]) / 2) * ny[i, j] <= offset[i, j];
subject to j_above_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[j] + (a * c[j] - b * s[j]) / 2) * nx[i, j] + (y[j] + (a * s[j] + b * c[j]) / 2) * ny[i, j] >= offset[i, j];
