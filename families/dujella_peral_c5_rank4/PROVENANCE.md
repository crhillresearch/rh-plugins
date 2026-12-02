# Provenance and claim boundary

Primary source: Andrej Dujella and Juan Carlos Peral, “Elliptic curves with torsion `Z/5Z`: exact rank four over `Q(k)` and rank at least five infinitely often,” arXiv:2611.28977v2, https://arxiv.org/abs/2611.28977.

## Implemented variants

- Theorem 1: first dihedral parameterization; four x-coordinates as printed in the paper.
- Theorem 2: second dihedral parameterization; four x-coordinates including the printed degree-nine polynomial `P(u)`.
- Both use the universal `X_1(5)` curve `y²+(1-t)xy-ty=x³-tx²` and its order-five point `(0,0)`.

The paper proves that each `Q(k)` curve has exact generic rank four. The lower-bound proof uses four character eigenspaces after a biquadratic construction. The upper bound uses reductions of the relevant elliptic surfaces. These are literature claims; this plugin does not manufacture a generic upper-bound certificate.

## Rank at least five result

Theorem 3 imposes the genus-one condition

```text
w² = -5(3k⁴ + 116k³ - 218k² - 116k + 3)
```

on the second parameterization and supplies a fifth independent section over `Q(k,w)`. The base curve has the rational point `(-23,1850)` and Jacobian of rank two. This gives infinitely many rational fibers with torsion `C5` and rank at least five. The present plugin does not expose this as a third `Q(k)` family: its base parameter is a genus-one curve, and a rational `k` alone does not encode the fifth section.

The paper's fifth section has

```text
s = 6(k²+k-1)/(k²-4k-1)
x5 = -(s²-3s-9) P7(s) /
      (3(s-6)²(s+3)²(s+6)(2s+3)²(s²+2s-39))
P7(s) = 2s⁷+21s⁶-54s⁵-1161s⁴-1701s³+15552s²+45198s+30618
```

Its y-coordinate is the root of the Tate-model quadratic whose sign is fixed by the chosen `w` on the genus-one base. A future genus-one-aware candidate adapter must carry `(k,w)` together and certify the added section over that base before claiming the rank-five construction.

## Local behavior and limits

The two implemented modules construct specializations, the order-five point, and the four exact points from the printed x-coordinates. Search adapters emit candidate points only; Rank Hunter core remains responsible for exact point validation, independence evidence, and all scientific state changes. Generic exact rank and the genus-one rank-five theorem remain source claims rather than plugin-generated certificates.
