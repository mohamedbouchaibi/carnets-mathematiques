"""Nombres congruents : controle exact des 56 temoins du dernier chapitre.

Pour chaque ligne (n, r, s), on verifie que n est sans facteur carre,
n = 5 ou 7 mod 8, r > s > 0 et que r s (r^2 - s^2) / n est le carre d'un
entier k. Le triangle ((r^2-s^2)/k, 2rs/k, (r^2+s^2)/k) a alors l'aire n.
On recompte aussi les entiers sans facteur carre des deux classes dans
]10^6, 1 100 000] et on verifie l'identite quartique de n = 1 008 893.
Ce script ne refait pas le calcul des derivees L'(E_n, 1).
Python seul, sans dependance.
"""
from fractions import Fraction
from math import isqrt

TEMOINS = [
    (1000495, 1156805, 800396),
    (1043095, 238144, 193505),
    (1003749, 36100, 32379),
    (1051773, 5476, 3075),
    (1005279, 784, 41),
    (1054119, 1100401, 481024),
    (1005685, 123541, 107584),
    (1054685, 5701, 2704),
    (1006415, 729, 604),
    (1056261, 3725, 3364),
    (1007367, 126810121, 98520000),
    (1059253, 243997, 19172),
    (1008095, 3097601, 3520),
    (1059495, 3071, 196),
    (1008893, 106416241029425, 88928463607504),
    (1060031, 3268864, 516961),
    (1009079, 43873, 13248),
    (1060639, 32024513, 31959488),
    (1011237, 3025, 2512),
    (1063095, 192, 187),
    (1012181, 167693, 11236),
    (1067495, 19409, 14080),
    (1016335, 50215, 36864),
    (1067605, 6608, 47),
    (1017127, 2448, 1273),
    (1067845, 26045, 3844),
    (1017685, 5501, 740),
    (1074885, 348, 5),
    (1018181, 2209, 1616),
    (1076271, 11449, 3868),
    (1020773, 3029, 4),
    (1078861, 3426908, 6701),
    (1021197, 105412, 11163),
    (1079845, 6125, 1796),
    (1021447, 6990736, 1895625),
    (1082711, 78961, 75712),
    (1022431, 595984, 230297),
    (1084807, 660969, 470000),
    (1023287, 2350089, 2337136),
    (1084935, 604, 479),
    (1026069, 400, 59),
    (1085469, 148, 127),
    (1028783, 112148, 2773),
    (1087877, 10672, 2097),
    (1028805, 641, 320),
    (1093549, 13568, 7943),
    (1032413, 3017169, 27856),
    (1093735, 2916, 1985),
    (1033879, 319, 144),
    (1094205, 3072, 3065),
    (1036685, 389, 144),
    (1096095, 15184, 125),
    (1037645, 1369, 80),
    (1096439, 6822544, 6347097),
    (1040677, 80833250441, 80265429200),
    (1098021, 9717, 9604),]

BAS, HAUT = 10**6, 1_100_000
crible = [True] * (HAUT + 1)
for p in range(2, isqrt(HAUT) + 1):
    for k in range(p * p, HAUT + 1, p * p):
        crible[k] = False

assert len(TEMOINS) == 56 and len({n for n, _, _ in TEMOINS}) == 56
for n, r, s in TEMOINS:
    assert BAS < n <= HAUT and n % 8 in (5, 7) and crible[n] and r > s > 0
    N = r * s * (r * r - s * s)
    assert N % n == 0
    k = isqrt(N // n)
    assert k * k == N // n
    a, b, c = (Fraction(x, k) for x in (r * r - s * s, 2 * r * s, r * r + s * s))
    assert a * a + b * b == c * c and a * b / 2 == n

comptes = {5: 0, 7: 0}
for n in range(BAS + 1, HAUT + 1):
    if n % 8 in comptes and crible[n]:
        comptes[n % 8] += 1
assert comptes == {5: 10128, 7: 10134}

p, q, u, v, w = 829, 1217, 2213, 74, 295705
assert p * q == 1008893 and u**4 + 4 * p * p * v**4 == q * w * w
r, s = q * w * w, p * (2 * u * v) ** 2
assert (r + s, r - s) == ((u * u + 2 * p * v * v) ** 2, (u * u - 2 * p * v * v) ** 2)
assert (1008893, r, s) in TEMOINS

print("56 temoins exacts ; 10128 + 10134 entiers sans facteur carre dans ]10^6, 1100000]")
