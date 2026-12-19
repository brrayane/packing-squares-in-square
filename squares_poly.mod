# Same model as squares.mod, but polynomial (no sin/cos) and fully bounded,
# for the global solver Couenne. An angle is replaced by a unit vector (c, s).
# The corners are written out in the constraints: with defined variables
# (var corner_x = ...), Couenne returned "optimal" solutions that violated the constraints.
#
# Corner (a, b) of square i:  ( x[i] + (a*c[i] - b*s[i]) / 2 ,  y[i] + (a*s[i] + b*c[i]) / 2 )

param n;
param side_max = ceil(sqrt(n));       # the grid always gives a solution with this side

set SQUARES = 1..n;
set PAIRS = {i in SQUARES, j in SQUARES: i < j};
set SIGNS = {-1, 1};

# --- Decision variables (all bounded: required by spatial branch-and-bound)
var side >= 1, <= side_max;
var x {SQUARES} >= 0.5, <= side_max - 0.5;
var y {SQUARES} >= 0.5, <= side_max - 0.5;
var c {SQUARES} >= 0, <= 1;           # (c, s) = (cos angle, sin angle) of square i
var s {SQUARES} >= 0, <= 1;
var nx {PAIRS} >= -1, <= 1;           # normal (nx, ny) of the line separating i and j
var ny {PAIRS} >= -1, <= 1;
var offset {PAIRS} >= -2 * side_max, <= 2 * side_max;

minimize Side: side;

subject to unit_angle {i in SQUARES}: c[i] ^ 2 + s[i] ^ 2 = 1;
subject to unit_normal {(i, j) in PAIRS}: nx[i, j] ^ 2 + ny[i, j] ^ 2 = 1;

# --- Each corner in the box [0, side]²
subject to inside_left   {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + (a * c[i] - b * s[i]) / 2 >= 0;
subject to inside_right  {i in SQUARES, a in SIGNS, b in SIGNS}: x[i] + (a * c[i] - b * s[i]) / 2 <= side;
subject to inside_bottom {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + (a * s[i] + b * c[i]) / 2 >= 0;
subject to inside_top    {i in SQUARES, a in SIGNS, b in SIGNS}: y[i] + (a * s[i] + b * c[i]) / 2 <= side;

# --- The line (nx, ny, offset) separates i and j
subject to i_below_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[i] + (a * c[i] - b * s[i]) / 2) * nx[i, j] + (y[i] + (a * s[i] + b * c[i]) / 2) * ny[i, j] <= offset[i, j];
subject to j_above_line {(i, j) in PAIRS, a in SIGNS, b in SIGNS}:
    (x[j] + (a * c[j] - b * s[j]) / 2) * nx[i, j] + (y[j] + (a * s[j] + b * c[j]) / 2) * ny[i, j] >= offset[i, j];
