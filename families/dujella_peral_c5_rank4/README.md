# Dujella–Peral · C5 Rank 4

This plugin implements the two rational `Q(k)` families from Dujella and Peral, *Elliptic curves with torsion Z/5Z: exact rank four over Q(k) and rank at least five infinitely often* (arXiv:2611.28977v2).

Both use the Tate normal form

```text
y² + (1-t)xy - ty = x³ - tx²
```

with `P=(0,0)` of order 5. Variants `first` and `second` implement Theorems 1 and 2, respectively, including all four published x-coordinates. Their y-coordinates are recovered exactly from the quadratic discriminant. The literature proves exact generic rank four for both families; plugin metadata records that as historical provenance, not as locally certified rank evidence.

## Search

Candidate generation uses rational `k=a/b` and the core family scoring pipeline. Family Search and Target Search return the four exact published sections and bounded completed-square `ratpoints` discoveries through Rank Hunter's typed artifact boundary. Core rechecks point membership and owns independence certification and rank promotion.

The third result in the paper is a rank-at-least-five construction over a genus-one base, not over `Q(k)`. It is therefore documented separately and not presented as a third rational-parameter variant. See [PROVENANCE.md](PROVENANCE.md).
