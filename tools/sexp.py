import re
class Sym(str):
    pass
def tokenize(s):
    i=0;n=len(s)
    while i<n:
        c=s[i]
        if c in ' \t\r\n': i+=1; continue
        if c in '()': yield c; i+=1; continue
        if c=='"':
            j=i+1; buf=[]
            while s[j]!='"':
                if s[j]=='\\': buf.append(s[j+1] if s[j+1] not in 'n' else '\n'); j+=2
                else: buf.append(s[j]); j+=1
            yield ('S',''.join(buf)); i=j+1; continue
        j=i
        while j<n and s[j] not in ' \t\r\n()': j+=1
        yield Sym(s[i:j]); i=j
def parse(s):
    stack=[[]]
    for t in tokenize(s):
        if t=='(': stack.append([])
        elif t==')': x=stack.pop(); stack[-1].append(x)
        elif isinstance(t,tuple): stack[-1].append(t[1])
        else: stack[-1].append(t)
    return stack[0][0]
def q(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def dump(x, ind=0):
    if isinstance(x, list):
        simple = all(not isinstance(e,list) for e in x)
        if simple or len(x)<=2 and all(not isinstance(e,list) or all(not isinstance(f,list) for f in e) for e in x):
            return '('+' '.join(dump(e) for e in x)+')'
        out='('+dump(x[0])
        for e in x[1:]:
            out+='\n'+'\t'*(ind+1)+dump(e,ind+1)
        return out+'\n'+'\t'*ind+')'
    if isinstance(x, Sym): return str(x)
    if isinstance(x, str): return q(x)
    if isinstance(x, bool): return 'yes' if x else 'no'
    if isinstance(x, float):
        s=('%.4f'%x).rstrip('0').rstrip('.'); return '0' if s=='-0' else s
    return str(x)
def find(x, key):
    return [e for e in x if isinstance(e,list) and e and e[0]==key]
