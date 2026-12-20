"""Independent finite tests for Three Letters I. Python 3.9+, standard library.
Run with python3 -I -B verify_additions.py. No source from the repository needed.
"""
from itertools import product, combinations, permutations
from math import factorial, prod
from collections import Counter

def require(ok, *details):
    if not ok:
        raise AssertionError(details)

def gaps(w):
    # The last terminator supplies the label of the head gap.
    return {(-w[i-1] if i else -w[-1]): i for i in range(len(w))
            if i == 0 or w[i-1] <= 0}

def insert(w,m,p,q):
    # Decode odd entries 2p+1 and 2q+1.
    at=gaps(w)
    require(set(at)==set(range(m)))
    i,j=at[p],len(w) if q==m else at[q]
    v=list(w)
    v.insert(i,m)
    v.insert(j+(j>i),-m)
    return tuple(v)

def encode(v,m):
    i,j=v.index(m),v.index(-m)
    w=tuple(x for x in v if abs(x)<m)
    labels={i:a for a,i in gaps(w).items()}
    labels[len(w)]=m
    return w,labels[i-(j<i)],labels[j-(i<j)]

def missing(w):
    return frozenset(-x for x,y in zip(w,w[1:]) if x<0 and abs(y)<=-x)

def runs(w):
    v=[]; count=0
    for x in w:
        if x>0: count+=1
        else: v.append(count); count=0
    return tuple(v)

def histories():
    a,b=(2,1,0,-1,3,-2,-3),(2,1,0,-2,3,-1,-3)
    for n in range(3,21):
        require(not missing(a) and not missing(b) and runs(a)==runs(b))
        for w,past in [(a,set()),(b,{2})]:
            require(missing(tuple(x for x in w if abs(x)<=2))==past)
        a,b=[(n+1,)+w+(-n-1,) for w in (a,b)]
    print("PASS §5.2 clean endpoints, identical ordered lengths, differing ancestry, n=3..20")

def iax_pair(w,m,p,q):
    # Direct IAX on the parity code, two consecutive single insertions.
    a=[1 if x==0 else 2*abs(x)+(x<0) for x in w]
    for i,g in [(2*m,2*p+1),(2*m+1,2*q+1)]:
        if i==g: a.append(i)
        else: a.insert((a.index(g)+1)%len(a),i)
    return tuple(0 if i==1 else -(i//2) if i%2 else i//2 for i in a)

def descent_top_coefficient(n):
    # Directly sum (4.4) with every even variable required, keeping odd labels.
    even = set(range(2, 2*n+1, 2))
    counts = Counter()
    for word in permutations(range(1, 2*n+2)):
        tops = {a for a, b in zip(word, word[1:]) if a > b}
        if even <= tops:
            counts[frozenset(j//2 for j in tops - even)] += 1
    return counts


def gap_check():
    layer={(0,):frozenset({0})}
    total=0
    for m in range(1,6):
        nxt={}; masks=Counter()
        for w,seen in layer.items():
            for p,q in product(range(m),range(m+1)):
                v=insert(w,m,p,q)
                require(v==iax_pair(w,m,p,q))
                require(v not in nxt and encode(v,m)==(w,p,q))
                require(all(x<=0 or (i+1<len(v) and abs(v[i+1])<x) for i,x in enumerate(v)))
                s=seen|{p,q};nxt[v]=s
                D=missing(v)
                require(D==set(range(1,m+1))-s)
                masks[D]+=1
        require(len(nxt)==factorial(m)*factorial(m+1))
        if m <= 4:
            require(descent_top_coefficient(m) == masks, m)
            print("PASS §9 descent-top coefficient for every defect set at depth", m)
        for r in range(m+1):
            for J in combinations(range(1,m+1),r):
                count=sum(c for D,c in masks.items() if D.issuperset(J))
                expect=factorial(m-r)*factorial(m+1-r)*prod((j-i)**2 for i,j in enumerate(J))
                require(count==expect,m,J,count,expect)
        print("PASS gap code, IAX, inverse, exact defect set and all subset counts",m,len(nxt))
        layer=nxt;total+=len(nxt)
    print("Parent-child transitions:",total)

def count_bits(x):
    # Brute force every odd-sized index set. Different indices count separately.
    digits=bin(x)[2:]; count=0
    for k in range(1,len(digits)+1,2):
        target=tuple('1'+'01'*(k//2))
        count+=sum(v==target for v in combinations(digits,k))
    return count

def paths():
    C=[count_bits(x) for x in range(2049)]
    total=0
    for g in range(11):
        for bits in product('01',repeat=g):
            a=b=1
            for bit in bits:
                if bit=='0': b+=a
                else: a+=b
            N=int('1'+''.join(bits),2)
            require((a,b)==(C[N],C[N+1]),bits,a,b)
            # Independently count every nonempty alternating occurrence in the path.
            counts=[1,1]
            for length in range(1,g+1):
                for u in combinations(bits,length):
                    if all(x!=y for x,y in zip(u,u[1:])):
                        counts[u[-1]=='0']+=1
            require(counts==[a,b],bits,counts)
            total+=1
    print("PASS §7 alternating counts and C(N),C(N+1) for",total,"paths of lengths 0..10")

def generating_function(N=40):
    # Compare coefficients of z^n y^j, where t=1+y.
    from math import comb
    expected={}
    row=[1]
    for n in range(N+1):
        if n == 6:
            require(row[0] == 38227 and row[0] - factorial(n) == 37507)
            print("PASS §5.2 depth six, 37507 of 38227 clean endpoints have repair histories")
        for j in range(n+1):
            expected[n,j]=sum(c*comb(d,j) for d,c in enumerate(row) if d>=j)
        m=n+1
        b=[0]*(m+1)
        for d,c in enumerate(row):
            if d: b[d-1]+=d*d*c
            b[d]+=(m+2*d*(m-d))*c
            b[d+1]+=(m-d)**2*c
        row=b
    product_series=[1]+[0]*N
    for r in range(N+1):
        # Multiply by the next geometric series in u=yz.
        for j in range(1,N+1):
            product_series[j]+=(r+1)**2*product_series[j-1]
        for j in range(N-r+1):
            require(factorial(r)*factorial(r+1)*product_series[j]==expected[r+j,j],r,j)
    print('PASS marked-defect series vs transition recurrence, all coefficients through depth',N)

if __name__=='__main__':
    histories();gap_check();paths();generating_function()
