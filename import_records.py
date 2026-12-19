"""Import the published records (external_records/square-N.txt), verify them and save them in results_external/N.json.

Source of the packings: E. Friedman's page "Squares in Squares", maintained by D. Ellsworth
(https://kingbird.myphotos.cc/packing/squares_in_squares.html). The square-N.svg files of the page were
converted to square-N.txt with D. Ellsworth's tool parse_svg_packing.py
(https://github.com/Davidebyzero/packing_squares_in_squares__tools).
Format: "Final s: ..." then "Square k: x=..., y=..., deg=...", with centers relative to the center of the box.
"""
import glob
import re

import numpy as np

from packing import Solution, save_solution, verify


def read_record(path):
    """Read a square-N.txt file and return the solution, with the origin moved to the corner of the box."""
    with open(path) as file:
        text = file.read()
    side = float(re.search(r"Final s: (\S+)", text).group(1))
    squares = re.findall(r"x=(\S+), y=(\S+), deg=(\S+)", text)
    x = [float(x_text) + side / 2 for x_text, _, _ in squares]
    y = [float(y_text) + side / 2 for _, y_text, _ in squares]
    angle = [np.radians(float(degrees_text)) for _, _, degrees_text in squares]
    return Solution(x, y, angle, side)


def main():
    """Import, verify and save each record."""
    for path in sorted(glob.glob("external_records/square-*.txt")):
        record = read_record(path)
        n = len(record.x)
        save_solution(f"results_external/{n}.json", record, "published record (Friedman / Ellsworth), imported", 0.0)
        check = verify(record)
        print(f"n={n:>3}  side {record.side:.8f}  valid {check['ok']}  "
              f"overflow {check['overflow']:.1e}  overlap {check['overlap']:.1e}")


if __name__ == "__main__":
    main()
