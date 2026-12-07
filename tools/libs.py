import sys; sys.path.insert(0,'.')
from sexp import *
import copy
LIBDIR='/usr/share/kicad/symbols/'
_cache={}
def libfile(l):
    if l not in _cache: _cache[l]=parse(open(LIBDIR+l+'.kicad_sym').read())
    return _cache[l]
def raw(l,n):
    for e in find(libfile(l),'symbol'):
        if e[1]==n: return e
    raise KeyError(l+':'+n)
def flat(lid):
    l,n=lid.split(':')
    s=copy.deepcopy(raw(l,n))
    ext=find(s,'extends')
    if ext:
        p=copy.deepcopy(raw(l,ext[0][1]))
        pn=p[1]
        props={e[1]:e for e in find(s,'property')}
        new=[Sym('symbol'),lid]
        for e in p[2:]:
            if isinstance(e,list) and e[0]=='property' and e[1] in props: new.append(props.pop(e[1]))
            elif isinstance(e,list) and e[0]=='symbol': e[1]=e[1].replace(pn,n,1); new.append(e)
            else: new.append(e)
        # insert remaining child props before first sub symbol
        idx=[i for i,e in enumerate(new) if isinstance(e,list) and e[0]=='symbol'][0]
        for v in props.values(): new.insert(idx,v)
        return new
    s[1]=lid
    return s
def pins(sym):
    out=[]
    def walk(x,unit):
        for e in x:
            if isinstance(e,list):
                if e[0]=='symbol' and isinstance(e[1],str):
                    u=int(e[1].split('_')[-2]); walk(e,u)
                elif e[0]=='pin':
                    at=find(e,'at')[0]; num=find(e,'number')[0][1]; nm=find(e,'name')[0][1]
                    out.append(dict(num=num,name=nm,x=float(at[1]),y=float(at[2]),rot=int(float(at[3])),unit=unit,type=str(e[1])))
    walk(sym,0); return out
