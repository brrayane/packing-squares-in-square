"""Importe les records publiés (external_records/square-N.txt), les vérifie et les sauve dans results_external/N.json.

Source des packings : page « Squares in Squares » d'E. Friedman, maintenue par D. Ellsworth
(https://kingbird.myphotos.cc/packing/squares_in_squares.html). Les fichiers square-N.svg de la page ont été
convertis en square-N.txt avec l'outil parse_svg_packing.py de D. Ellsworth
(https://github.com/Davidebyzero/packing_squares_in_squares__tools).
Format : « Final s: ... » puis « Square k: x=..., y=..., deg=... », centres repérés depuis le centre de la boîte.
"""
import glob
import re

import numpy as np

from packing import Solution, save_solution, verify


def read_record(path):
    """Lit un fichier square-N.txt et renvoie la solution, avec l'origine ramenée dans le coin de la boîte."""
    with open(path) as file:
        text = file.read()
    side = float(re.search(r"Final s: (\S+)", text).group(1))
    squares = re.findall(r"x=(\S+), y=(\S+), deg=(\S+)", text)
    x = [float(x_text) + side / 2 for x_text, _, _ in squares]
    y = [float(y_text) + side / 2 for _, y_text, _ in squares]
    angle = [np.radians(float(degrees_text)) for _, _, degrees_text in squares]
    return Solution(x, y, angle, side)


def main():
    """Importe, vérifie et sauve chaque record."""
    for path in sorted(glob.glob("external_records/square-*.txt")):
        record = read_record(path)
        n = len(record.x)
        save_solution(f"results_external/{n}.json", record, "record publié (Friedman / Ellsworth), importé", 0.0)
        check = verify(record)
        print(f"n={n:>3}  côté {record.side:.8f}  valide {check['ok']}  "
              f"dépassement {check['overflow']:.1e}  chevauchement {check['overlap']:.1e}")


if __name__ == "__main__":
    main()
