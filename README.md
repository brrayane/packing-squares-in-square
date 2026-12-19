# Packing de carrés unitaires dans un carré

Projet du cours LINMA2471 (Optimization methods, UCLouvain, automne 2026).

**Le problème.** Ranger $N$ carrés de côté 1, sans chevauchement et avec rotations permises, dans la plus petite boîte carrée possible, pour chaque $N$ de 1 à 100.

**L'approche.** Un modèle lisse et exact écrit en AMPL, un solveur local (IPOPT) relancé par de l'exploration aléatoire, et un vérificateur indépendant qui décide si une solution est valide.

## Résultats

Mes méthodes battent la grille $\lceil\sqrt N\rceil \times \lceil\sqrt N\rceil$ pour 9 valeurs de $N$ et retrouvent l'optimum connu pour $N = 5$ et $N = 10$ :

| N | grille | mes méthodes | meilleur côté connu |
|---|---|---|---|
| 5 | 3 | **2.70711** | 2.70711 |
| 10 | 4 | **3.70711** | 3.70711 |
| 11 | 4 | 3.88675 | 3.87708 |
| 17 | 5 | 4.70711 | 4.67553 |
| 18 | 5 | 4.82776 | 4.82288 |
| 19 | 5 | 4.97657 | 4.88562 |
| 26 | 6 | 5.68383 | 5.62132 |
| 27 | 6 | 5.87694 | 5.70711 |
| 28 | 6 | 5.94281 | 5.82444 |

Au-delà de $N = 28$, elles ne font pas mieux que la grille.

`final_sides.csv` donne le meilleur côté valide pour chaque $N$, avec sa provenance : 66 valeurs viennent de mes méthodes et **34 sont des records publiés, importés et vérifiés, qui ne sont pas de moi** (voir [Sources](#sources)).

## Le modèle

Deux carrés sont disjoints si et seulement si une droite les sépare. Pour chaque paire $i < j$, le solveur choisit donc lui-même une droite de direction $\varphi_{ij}$ et de position $c_{ij}$ :

$$
\begin{aligned}
\min \quad & s \\
\text{s.c.} \quad & 0 \le \text{coins de } i \le s \\
& \langle \text{coins de } i,\, n_{ij} \rangle \le c_{ij} \le \langle \text{coins de } j,\, n_{ij} \rangle, \quad n_{ij} = (\cos\varphi_{ij}, \sin\varphi_{ij})
\end{aligned}
$$

La formulation est exacte, lisse et sans variable binaire, avec $O(N^2)$ contraintes. Elle reste non convexe : IPOPT ne donne que des minima locaux.

## Les méthodes

1. **Secousses (basin hopping)** : partir d'un placement aléatoire, optimiser avec IPOPT, perturber, recommencer, et ne garder que les améliorations vérifiées.
2. **Squeeze** : rétrécir la boîte, accepter les chevauchements, les réparer en minimisant $\sum o_{ij}^2$ à côté fixé, puis finir avec le modèle strict.
3. **Pénalité L1** : autoriser les chevauchements en les faisant payer de plus en plus cher. Cette variante explore moins bien que les secousses.
4. **Polissage linéaire** : à angles et directions de séparation fixés, le problème devient un LP, résolu par CBC. Le gain est d'environ $10^{-8}$.
5. **Comparaison avec un solveur global** : en 60 s par $N$, Couenne ne prouve l'optimalité que pour $N = 1$.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `Barakate-Rayane.ipynb` | rapport : idées, code, résultats et commentaires |
| `packing.py` | géométrie, vérificateur, sauvegarde et dessin d'une solution |
| `solve.py` | toutes les méthodes de résolution |
| `squares.mod` | modèle principal (IPOPT), strict ou avec chevauchements |
| `squares_lp.mod` | modèle linéaire à angles fixés (CBC) |
| `squares_poly.mod` | modèle polynomial et borné (Couenne) |
| `run_all.py` | lance la méthode 1 |
| `run_parallel.py` | lance squeeze et des graines supplémentaires en parallèle |
| `run_couenne.py` | lance la comparaison avec Couenne |
| `records.py` | meilleurs côtés connus |
| `import_records.py` | importe et vérifie les records publiés |
| `results_external/` | records importés, un fichier JSON par $N$ |
| `results_couenne.json` | résultats de Couenne |
| `final_sides.csv` | réponse finale pour $N = 1, \dots, 100$ |

Les dossiers `results/`, `results_squeeze/`, `results_extra/` et `external_records/` ne sont pas versionnés. Les trois premiers sont recréés par les scripts. `external_records/` contient les records convertis en texte ; il n'est nécessaire que pour relancer `import_records.py`, dont l'en-tête explique comment l'obtenir. Le notebook lit ces dossiers : sans eux, il se consulte avec ses résultats enregistrés, mais ne se réexécute pas en entier.

## Utilisation

Installation (Python 3) :

```bash
pip install numpy matplotlib amplpy
python -m amplpy.modules install coin   # IPOPT, CBC et Couenne
```

Une licence AMPL peut être nécessaire pour les grands $N$, car la version de démonstration limite la taille des modèles.

Exemple :

```python
from packing import draw, verify
from solve import solve_n

solution = solve_n(10, starts=2, shakes=15)
print(verify(solution))     # côté, dépassement, chevauchement
draw(solution)
```

Relancer les expériences :

```bash
python run_all.py 1 30          # méthode 1 pour N = 1..30
python run_parallel.py 8        # squeeze et graines, sur 8 processus (long)
python run_couenne.py 5 60      # Couenne pour N = 1..5, 60 s chacun
```

## Sources

- E. Friedman, [*Packing Unit Squares in Squares*](https://erich-friedman.github.io/papers/squares/squares.html), Electronic Journal of Combinatorics, DS7.
- [*Squares in Squares*](https://kingbird.myphotos.cc/packing/squares_in_squares.html), page d'E. Friedman maintenue par D. Ellsworth : côtés de `records.py` et packings de `results_external/`.
- D. Ellsworth, [`parse_svg_packing.py`](https://github.com/Davidebyzero/packing_squares_in_squares__tools) : conversion des packings publiés en coordonnées.
- [`jcottaar/packing`](https://github.com/jcottaar/packing) et le concours Kaggle [*Santa 2025*](https://www.kaggle.com/competitions/santa-2025/discussion).
- A. Wächter et L. T. Biegler, Mathematical Programming 106 (2006) : IPOPT.
- D. J. Wales et J. P. K. Doye, J. Phys. Chem. A 101 (1997) : basin hopping.
