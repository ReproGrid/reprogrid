from itertools import combinations
import numpy as np


def conductance(cfg,literal=False):
    d=cfg['table_VI']; n=d['infinite_bus']; a=np.zeros((n,n))
    for i,j,parameter in d['lines']:
        v=np.eye(n)[i-1]-np.eye(n)[j-1]
        a+=np.outer(v,v)*(parameter if literal else 1/parameter)
    return a[:-1,:-1]


def reduce(a,ports):
    rest=np.array([i for i in range(len(a)) if i not in ports],int)
    cc=a[np.ix_(ports,ports)]
    return cc-a[np.ix_(ports,rest)]@np.linalg.solve(a[np.ix_(rest,rest)],a[np.ix_(rest,ports)])


def keep_nodes(nodes):
    return [i for i in range(4) if i not in nodes]


def metric(a,gfm,ratings,strength=None):
    rem=keep_nodes(gfm); gfm=list(gfm)
    base=a[np.ix_(rem,rem)]; capacity=np.sqrt(np.asarray(ratings)[rem]); d=np.diag(1/capacity)
    if strength is not None and gfm:
        v=a[np.ix_(rem,gfm)]
        base=base-v@np.linalg.solve(a[np.ix_(gfm,gfm)]+strength*np.eye(len(gfm)),v.T)
    return np.linalg.eigvalsh(d@base@d)[0]


def exhaustive(a,n,ratings,strength=None):
    return [(pair,metric(a,pair,ratings,strength)) for pair in combinations(range(4),n)]


def choose(a,rating,by_participation=False):
    chosen=[]
    for _ in range(2):
        rem=keep_nodes(chosen)
        if by_participation:
            s=np.diag(1/np.sqrt(np.asarray(rating)[rem])); _,vectors=np.linalg.eigh(s@a[np.ix_(rem,rem)]@s)
            j=rem[int(np.argmax(vectors[:,0]**2))]
        else:
            j=max(rem,key=lambda k:metric(a,chosen+[k],rating))
        chosen.append(j)
    return tuple(i+1 for i in chosen),metric(a,chosen,rating)
