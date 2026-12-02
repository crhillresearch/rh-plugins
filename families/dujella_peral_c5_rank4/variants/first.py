"""First family in Dujella–Peral (arXiv:2611.28977v2), Theorem 1."""
from sage.all import EllipticCurve, GF, QQ

def name(): return "Dujella–Peral C5 first dihedral family"

def _data(k):
    u = -20*(k*k+1)**2 / ((2*k*k+5*k-2)*(5*k*k-8*k-5))
    t = (u*u-4)/(3*(u*u-1))
    xs = [-t/(3*t-1),
          -(5153632*t**3-3843928*t**2+1025729*t-1024)/(1025**2*(3*t-1)),
          (u*u-4)/(9*(u-1)**2), (u*u-4)/(9*(u+1)**2)]
    return t, xs

def _curve(t):
    if t == 0 or t*t-11*t-1 == 0: return None
    E = EllipticCurve(t.parent(), [1-t, -t, -t, 0, 0])
    return None if E.discriminant() == 0 else E

def curve(k):
    try:
        t, _ = _data(QQ(k)); return _curve(t)
    except (ArithmeticError, TypeError, ValueError, ZeroDivisionError): return None

def curve_mod_p(k, p):
    try:
        K=GF(p); t,_=_data(K(int(k))); return _curve(t)
    except (ArithmeticError, TypeError, ValueError, ZeroDivisionError): return None

def generic_section_points(k):
    k=QQ(k); t,xs=_data(k); E=_curve(t)
    if E is None: raise ArithmeticError("singular or undefined specialization")
    pts=[]
    for x in xs:
        d=((1-t)*x-t)**2+4*(x**3-t*x**2)
        y=(-(1-t)*x+t+d.sqrt())/2
        pts.append(E(x,y))
    return pts

def torsion_point(k):
    E=curve(k)
    return None if E is None else E(0,0)
