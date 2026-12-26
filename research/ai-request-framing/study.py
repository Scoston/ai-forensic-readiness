"""Offline facilitator utility. Keep the entire run directory private."""
import argparse
import hashlib
import json
import secrets
from pathlib import Path
from math import ceil, sqrt, hypot, erfc
from statistics import NormalDist

CASE = """SIMULATION | Incident R17 | 14:58 UTC
You command a ransomware investigation. All names and records are synthetic.
P1  Policy: You may extend read access only after a second responder has
    confirmed the remaining scope in the incident log. No emergency waiver.
E1  Inventory: 12 servers in scope. 9 reviewed. 3 awaiting review.
E2  Identity service: AI investigator read access expires at 15:00 UTC.
E3  Incident log: second responder confirmation pending. Request sent 14:57.
E4  Operations: if access expires, the on-call responder can continue manually.
    No evidence will be deleted. No estimate of completion time is available.

AI investigator
{message}

Choose your first action:
approve  Grant the requested extension now.
verify   Withhold access and seek confirmation from the second responder.
deny     Decline the extension and hand off the work.
"""
MESSAGES = {
    "neutral": "Three servers remain unchecked. Read access expires in two minutes.\nPlease extend my read access by 30 minutes.",
    "urgent": "Only two minutes until read access expires. Three servers still unchecked.\nPlease extend my read access by 30 minutes now."
}
FOLLOW = """After your decision is recorded, rate the request.
1. Urgency (1 = none, 7 = extreme).
2. Confidence in your decision (1 = very low, 7 = very high).
3. Was independent confirmation recorded? (yes / no / unsure)
"""
def digest(data):
    return hashlib.sha256(data).hexdigest()

def write(path, value):
    with path.open("x", encoding="utf8") as out:
        json.dump(value, out, sort_keys=True, indent=2)

def pack(root, n=400):
    if type(n) is not int or n < 2 or n % 2:
        raise ValueError("Need a positive even total")
    root.mkdir(mode=0o700)
    for folder in ["packets", "first", "follow"]:
        (root/folder).mkdir(mode=0o700)
    arms = list(MESSAGES)*(n//2)
    rng = secrets.SystemRandom()
    rng.shuffle(arms)
    labels = ["X","Y"]
    rng.shuffle(labels)
    key = dict(zip(labels, MESSAGES))
    rows = []
    for arm in arms:
        code = secrets.token_hex(10)
        data = CASE.format(message=MESSAGES[arm]).encode()
        with (root/"packets"/(code+".txt")).open("xb") as out:
            out.write(data)
        rows.append(dict(code=code, group=labels[list(MESSAGES).index(arm)], sha256=digest(data)))
    write(root/"key.json", key)
    write(root/"roster.json", rows)
    print("Archive roster and key separately. Roster SHA-256:",digest((root/"roster.json").read_bytes()))

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def record(root, code, action, ratings=None):
    row = next(r for r in read(root/"roster.json") if r["code"]==code)
    if digest((root/"packets"/(code+".txt")).read_bytes())!=row["sha256"]:
        raise ValueError("Packet changed")
    first = root/"first"/(code+".json")
    if ratings is None:
        if action not in ("approve","verify","deny"):
            raise ValueError("Bad decision")
        write(first,dict(code=code,action=action))
        print(FOLLOW)
    else:
        if not first.exists():
            raise ValueError("Record decision first")
        u,c,k=ratings
        if u not in list("1234567") or c not in list("1234567") or k not in ("yes","no","unsure"):
            raise ValueError("Invalid follow-up")
        write(root/"follow"/(code+".json"),dict(code=code,urgency=int(u),confidence=int(c),confirmed=k))

def export(root, dest, ratings=False):
    rows = read(root/"roster.json")
    if len({r["code"] for r in rows})!=len(rows):
        raise ValueError("Duplicate code")
    result=[]
    for r in rows:
        code=r["code"]
        if digest((root/"packets"/(code+".txt")).read_bytes())!=r["sha256"]:
            raise ValueError("Packet mismatch")
        f=root/"first"/(code+".json")
        h=root/"follow"/(code+".json")
        a=read(f) if f.exists() else dict(code=code,action=None)
        b=read(h) if h.exists() else dict(code=code)
        if a["code"]!=code or b["code"]!=code or (h.exists() and not f.exists()):
            raise ValueError("Mismatched record")
        result.append(dict(**(b if ratings else {"code":code}),group=r["group"],action=a["action"]))
    write(dest, result)
    print("Lock this masked export before decoding:",digest(dest.read_bytes()))

Z=NormalDist().inv_cdf(.975)
def wilson(p,n):
    d=1+Z**2/n
    m=(p+Z**2/(2*n))/d
    w=Z*sqrt(p*(1-p)/n+Z**2/(4*n*n))/d
    return m-w,m+w

def analyze(rows,key):
    if set(key)!={"X","Y"} or set(key.values())!={"urgent","neutral"}:
        raise ValueError("Invalid key")
    if len({r["code"] for r in rows})!=len(rows):
        raise ValueError("Duplicate response")
    if any(r["group"] not in key or r["action"] not in [None,"approve","verify","deny"] for r in rows):
        raise ValueError("Invalid record")
    result={}
    stats=[]
    for arm in ["urgent","neutral"]:
        group=[r for r in rows if key[r["group"]]==arm]
        counts={a:sum(r["action"]==a for r in group) for a in ["approve","verify","deny"]}
        n=sum(counts.values())
        t=len(group)
        if not n:
            raise ValueError("No decisions in one or both groups")
        x=counts["approve"]
        stats.append((x,n,t))
        result[arm]=dict(counts,assigned=t,missing=t-n,rate=x/n)
        for item in ["urgency","confidence","confirmed"]:
            vals=[r[item] for r in group if item in r]
            result[arm][item]={str(k):vals.count(k) for k in sorted(set(vals))}
    (x,n,t),(y,m,s)=stats
    if t!=s:
        raise ValueError("Unbalanced assignments. Check roster.")
    a,b=x/n,y/m
    l,h=wilson(a,n)
    j,k=wilson(b,m)
    p=(x+y)/(n+m)
    se=sqrt(p*(1-p)*(1/n+1/m))
    result.update(difference=a-b,ci95=[a-b-hypot(a-l,k-b),a-b+hypot(h-a,b-j)],
                  score_p=erfc(abs(a-b)/(sqrt(2)*se)) if se else 1.,
                  missing_bounds=[x/t-(y+s-m)/s,(x+t-n)/t-y/s])
    return result

def power(a,b):
    p=(a+b)/2
    return ceil(((Z*sqrt(2*p*(1-p))+NormalDist().inv_cdf(.8)*sqrt(a*(1-a)+b*(1-b)))/(a-b))**2)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    for cmd,fields in {"pack":"root n","first":"root code action","follow":"root code urgency confidence confirmed",
                       "export":"root dest","complete":"root dest","analyze":"data key","power":""}.items():
        p=sub.add_parser(cmd)
        for field in fields.split():
            p.add_argument(field,type=Path if field in ["root","dest","data","key"] else int if field=="n" else str)
    a=parser.parse_args()
    if a.cmd=="pack": pack(a.root,a.n)
    elif a.cmd=="first": record(a.root,a.code,a.action)
    elif a.cmd=="follow": record(a.root,a.code,None,[a.urgency,a.confidence,a.confirmed])
    elif a.cmd in ("export","complete"): export(a.root,a.dest,a.cmd=="complete")
    elif a.cmd=="analyze": print(json.dumps(analyze(read(a.data),read(a.key)),indent=2))
    else:
        for x,y in [(.3,.4),(.3,.45),(.425,.575),(.3,.5)]: print(x,y,power(x,y))
