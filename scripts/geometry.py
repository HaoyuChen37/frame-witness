"""Exact rational checks for the public fixture. No solver or third-party libraries."""
from fractions import Fraction as Q
from pathlib import Path
import json
import math

HERE = Path(__file__).resolve().parent.parent
I = tuple(tuple(Q(i == j) for j in range(4)) for i in range(4))

def require(test, label):
    if not test:
        raise ValueError(label)

def matrix(a):
    require(len(a) == 4 and all(len(row) == 4 for row in a), "Expected 4 by 4")
    return tuple(tuple(Q(x) for x in row) for row in a)

def product(*items):
    a = I
    for b in items:
        a = tuple(tuple(sum(x*y for x,y in zip(r,c)) for c in zip(*b)) for r in a)
    return a

def inverse(a):
    r = [tuple(a[k][i] for k in range(3)) for i in range(3)]
    return tuple(row + (-sum(row[i]*a[i][3] for i in range(3)),) for row in r) + (I[3],)

def validate(a):
    require(a[3] == I[3] and product(a, inverse(a)) == I, "Non-rigid matrix")
    x,y,z = (r[:3] for r in a[:3])
    require(cross(x,y)==z, "Improper rotation")

def cross(a,b):
    return tuple(a[(k+1)%3]*b[(k+2)%3] - a[(k+2)%3]*b[(k+1)%3] for k in range(3))

def axis(a):
    return a[2][1]-a[1][2],a[0][2]-a[2][0],a[1][0]-a[0][1]

def apply(a,p):
    require(len(p)==3, "Expected a 3D point")
    return tuple(sum(row[k]*Q(p[k]) for k in range(3))+row[3] for row in a[:3])

def scale(a,factor):
    return tuple(row[:3]+(row[3]*factor,) for row in a[:3])+(I[3],)

def residual2(a,p,q):
    require(len(q)==3, "Expected a second 3D point")
    return sum((u-Q(v))**2 for u,v in zip(apply(a,p),q))

def choose(a,b,observation):
    if observation is None:
        return dict(outcome="UNRESOLVED",reason="missing")
    t=Q(observation['tolerance_mm'])
    require(t >= 0, "Negative tolerance")
    errors=[residual2(x,observation['camera_mm'],observation['measured_mm']) for x in (a,b)]
    allowed=[z <= t*t for z in errors]
    results={(True,False):"A_ONLY", (False,True):"B_ONLY",
             (False,False):"CONFLICT", (True,True):"UNRESOLVED"}
    return dict(outcome=results[tuple(allowed)],squared_mm=[str(z) for z in errors],
                distance_mm=[round(math.sqrt(z),6) for z in errors])

def run(filename=HERE/'examples'/'poses.json'):
    config=json.loads(filename.read_text(encoding="utf-8"))
    a,b=matrix(config["X"]),matrix(config["Y"])
    hc=[(matrix(r['H']),matrix(r['C'])) for r in config['pairs']]
    require(len(hc)>=3,"Provide a rotation check")
    for m in (a,b,*[x for row in hc for x in row]):
        validate(m)
    require(a!=b,"Counterexample needs two distinct transforms")
    for h,c in hc:
        require(product(h,a,c)==b,"Branch A does not close")
        require(product(inverse(h),b,inverse(c))==a,"Branch B does not close")
        require(c[2][3]>0 and inverse(c)[2][3]>0,"Behind camera")
        for k in (Q(1000),Q(1,1000)):
            require(product(scale(h,k),scale(a,k),scale(c,k))==scale(b,k),"Metric scaling")
    for transforms in (hc,[(inverse(h),inverse(c)) for h,c in hc]):
        u,v,w=[h for h,c in transforms[:3]]
        axes=[axis(product(inverse(u),m)) for m in (v,w)]
        require(any(cross(*axes)),"Motion lacks independent axes")
    decisions={}
    for item in config['cases']:
        result=choose(a,b,item['measurement'])
        require(result['outcome']==item['expected'],item['case'])
        decisions[item['case']]=result
    return dict(exact_closures_each=len(hc),positive_depth_both=True,
                nonparallel_axes_both=True,scale_factors=["1/1000","1000"],cases=decisions)

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
