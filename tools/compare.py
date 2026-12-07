import sys, json
sys.path.insert(0,'/workspace/work/halo_sch')
from sexp import parse, find
net=parse(open(sys.argv[1]).read()); pcb=json.load(open(sys.argv[2]))
comps={}
for c in find(find(net,'components')[0],'comp'):
    ref=find(c,'ref')[0][1]; val=find(c,'value')[0][1]; fp=(find(c,'footprint') or [[0,'']])[0][1]
    comps[ref]=(val,fp)
sn={}
for n in find(find(net,'nets')[0],'net'):
    name=find(n,'name')[0][1]
    for nd in find(n,'node'):
        r=find(nd,'ref')[0][1]; p=find(nd,'pin')[0][1]
        sn[(r,p)]=name
err=0
pr=set(pcb); sr=set(comps)
if pr!=sr: print('REF MISMATCH pcb-only',pr-sr,'sch-only',sr-pr); err+=1
for r in sorted(pr&sr):
    d=pcb[r]
    if comps[r]!=(d['value'],d['fpid']): print('VAL/FP',r,comps[r],(d['value'],d['fpid'])); err+=1
    for p,ns in d['pads'].items():
        pn=ns[0]
        if pn.startswith('unconnected-'): pn=''
        s=sn.get((r,p),'')
        if s.startswith('unconnected-'): s=''
        if s!=pn: print('NET',r,p,'sch=',s,'pcb=',pn); err+=1
# extra sch nodes not in pcb pads
for (r,p),s in sn.items():
    if r in pcb and p not in pcb[r]['pads']: print('EXTRA PIN',r,p,s); err+=1
pn=sorted({n for d in pcb.values() for v in d['pads'].values() for n in v if n and not n.startswith('unconnected-')})
snn=sorted({s for s in sn.values() if not s.startswith('unconnected-')})
print('components sch/pcb',len(comps),len(pcb),'| nets sch/pcb',len(snn),len(pn),'| pads compared',sum(len(d['pads']) for d in pcb.values()))
print('RESULT', 'MATCH' if err==0 and snn==pn else 'MISMATCH (%d)'%err)
