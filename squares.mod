# Packing de n carrés unitaires dans un carré de côté minimal.

param n;
param pi = 4 * atan(1);
param weight default 0;               # prix d'une unité de chevauchement (version pénalisée)
param max_overlap default 0;          # 0 = modèle strict, > 0 = chevauchements autorisés

set SQUARES = 1..n;
set PAIRS = {i in SQUARES, j in SQUARES: i < j};
set SIGNS = {-1, 1};                  # un coin = centre + a*u/2 + b*v/2, a et b dans SIGNS

# --- Variables de décision
var side >= 0;                        # côté de la grande boîte
var x {SQUARES};                      # centre du carré i
var y {SQUARES};
var angle {SQUARES} >= 0, <= pi / 2;  # rotation du carré i
var phi {PAIRS};                      # direction de la droite qui sépare i et j
var offset {PAIRS};                   # position de cette droite
var overlap {PAIRS} >= 0, <= max_overlap;  # de combien i et j peuvent passer la droite

# --- Coins des carrés (calculés à partir des variables, pas choisis)
var corner_x {i in SQUARES, a in SIGNS, b in SIGNS} =
    x[i] + (a * cos(angle[i]) - b * sin(angle[i])) / 2;
var corner_y {i in SQUARES, a in SIGNS, b in SIGNS} =
    y[i] + (a * sin(angle[i]) + b * cos(angle[i])) / 2;

# --- Objectif
minimize Side: side + weight * sum {(i, j) in PAIRS} overlap[i, j];

# Objectif de réparation (côté fixé) : le carré répartit le chevauchement sur toutes les paires
minimize Total_overlap: sum {(i, j) in PAIRS} overlap[i, j] ^ 2;

# --- Chaque coin reste dans la boîte [0, side]²
subject to inside_left   {i in SQUARES, a in SIGNS, b in SIGNS}: corner_x[i, a, b] >= 0;
subject to inside_right  {i in SQUARES, a in SIGNS, b in SIGNS}: corner_x[i, a, b] <= side;
subject to inside_bottom {i in SQUARES, a in SIGNS, b in SIGNS}: corner_y[i, a, b] >= 0;
subject to inside_top    {i in SQUARES, a in SIGNS, b in SIGNS}: corner_y[i, a, b] <= side;

# --- Pas de chevauchement : le carré i est d'un côté de la droite, le carré j de l'autre
#     (chacun peut déborder de overlap[i, j], qui vaut 0 dans le modèle strict)
subject to i_below_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    corner_x[i, a, b] * cos(phi[i, j]) + corner_y[i, a, b] * sin(phi[i, j]) <= offset[i, j] + overlap[i, j];
subject to j_above_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    corner_x[j, a, b] * cos(phi[i, j]) + corner_y[j, a, b] * sin(phi[i, j]) >= offset[i, j] - overlap[i, j];
