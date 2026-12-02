"""Second family in Dujella–Peral (arXiv:2611.28977v2), Theorem 2."""
from sage.all import EllipticCurve, GF, QQ

def name(): return "Dujella–Peral C5 second dihedral family"

def _p(u):
    return (19683*u**9-715149*u**8-323676*u**7+4481892*u**6+6257250*u**5
            -9618750*u**4-7357500*u**3+9562500*u**2-10078125*u+6171875)

def _data(k):
    u=(3*k**4+16*k**3-18*k**2-16*k+3)/(3*(k**2+1)**2)
    t=(5-9*u*u)/(90*(u*u-1))
    x3=_p(u)/(21600*(u-1)*(3*u-5)**2*(3*u+5)*(3*u*u+4*u+5)**2)
    x4=_p(-u)/(21600*(-u-1)*(3*(-u)-5)**2*(3*(-u)+5)*(3*u*u-4*u+5)**2)
    xs=[-(8*t+1)/(20*(10*t+1)), t*(27*t+4)/(4*(8*t+1)), x3, x4]
    return t,xs

def _curve(t):
    if t == 0 or t*t-11*t-1 == 0: return None
    E=EllipticCurve(t.parent(),[1-t,-t,-t,0,0])
    return None if E.discriminant()==0 else E

def curve(k):
    try:
        t,_=_data(QQ(k)); return _curve(t)
    except (ArithmeticError,TypeError,ValueError,ZeroDivisionError): return None

def curve_mod_p(k,p):
    try:
        K=GF(p); t,_=_data(K(int(k))); return _curve(t)
    except (ArithmeticError,TypeError,ValueError,ZeroDivisionError): return None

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
