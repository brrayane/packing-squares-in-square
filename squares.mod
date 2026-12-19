# Packing n unit squares in a square of minimal side.

param n;
param pi = 4 * atan(1);
param weight default 0;               # price of one unit of overlap (penalized version)
param max_overlap default 0;          # 0 = strict model, > 0 = overlaps allowed

set SQUARES = 1..n;
set PAIRS = {i in SQUARES, j in SQUARES: i < j};
set SIGNS = {-1, 1};                  # a corner = center + a*u/2 + b*v/2, a and b in SIGNS

# --- Decision variables
var side >= 0;                        # side of the enclosing box
var x {SQUARES};                      # center of square i
var y {SQUARES};
var angle {SQUARES} >= 0, <= pi / 2;  # rotation of square i
var phi {PAIRS};                      # direction of the line separating i and j
var offset {PAIRS};                   # position of this line
var overlap {PAIRS} >= 0, <= max_overlap;  # how far i and j may cross the line

# --- Corners of the squares (computed from the variables, not chosen)
var corner_x {i in SQUARES, a in SIGNS, b in SIGNS} =
    x[i] + (a * cos(angle[i]) - b * sin(angle[i])) / 2;
var corner_y {i in SQUARES, a in SIGNS, b in SIGNS} =
    y[i] + (a * sin(angle[i]) + b * cos(angle[i])) / 2;

# --- Objective
minimize Side: side + weight * sum {(i, j) in PAIRS} overlap[i, j];

# Repair objective (fixed side): squaring spreads the overlap over all pairs
minimize Total_overlap: sum {(i, j) in PAIRS} overlap[i, j] ^ 2;

# --- Each corner stays in the box [0, side]²
subject to inside_left   {i in SQUARES, a in SIGNS, b in SIGNS}: corner_x[i, a, b] >= 0;
subject to inside_right  {i in SQUARES, a in SIGNS, b in SIGNS}: corner_x[i, a, b] <= side;
subject to inside_bottom {i in SQUARES, a in SIGNS, b in SIGNS}: corner_y[i, a, b] >= 0;
subject to inside_top    {i in SQUARES, a in SIGNS, b in SIGNS}: corner_y[i, a, b] <= side;

# --- No overlap: square i is on one side of the line, square j on the other
#     (each may cross by overlap[i, j], which is 0 in the strict model)
subject to i_below_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    corner_x[i, a, b] * cos(phi[i, j]) + corner_y[i, a, b] * sin(phi[i, j]) <= offset[i, j] + overlap[i, j];
subject to j_above_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    corner_x[j, a, b] * cos(phi[i, j]) + corner_y[j, a, b] * sin(phi[i, j]) >= offset[i, j] - overlap[i, j];
