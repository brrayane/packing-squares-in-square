# Linear polishing: the angles of the squares and the directions of the separating lines are FIXED.
# Only translations remain: all corners are linear in (x, y), so the problem is an LP (solver CBC).

param n;
set SQUARES = 1..n;
set PAIRS = {i in SQUARES, j in SQUARES: i < j};
set SIGNS = {-1, 1};

param angle {SQUARES};                # (fixed) rotation of square i
param phi {PAIRS};                    # (fixed) direction of the line separating i and j

# Offset of corner (a, b) from the center: constant since the angle is fixed
param shift_x {i in SQUARES, a in SIGNS, b in SIGNS} = (a * cos(angle[i]) - b * sin(angle[i])) / 2;
param shift_y {i in SQUARES, a in SIGNS, b in SIGNS} = (a * sin(angle[i]) + b * cos(angle[i])) / 2;

var side;
var x {SQUARES};
var y {SQUARES};
var offset {PAIRS};

minimize Side: side;

subject to inside_left   {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + shift_x[i, a, b] >= 0;
subject to inside_right  {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + shift_x[i, a, b] <= side;
subject to inside_bottom {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + shift_y[i, a, b] >= 0;
subject to inside_top    {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + shift_y[i, a, b] <= side;

subject to i_below_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[i] + shift_x[i, a, b]) * cos(phi[i, j]) + (y[i] + shift_y[i, a, b]) * sin(phi[i, j]) <= offset[i, j];
subject to j_above_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[j] + shift_x[j, a, b]) * cos(phi[i, j]) + (y[j] + shift_y[j, a, b]) * sin(phi[i, j]) >= offset[i, j];
