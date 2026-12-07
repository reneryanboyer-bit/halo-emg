import pcbnew, json
b=pcbnew.LoadBoard(__import__('sys').argv[1])
out={}
for fp in b.GetFootprints():
    pads={}
    for p in fp.Pads():
        n=p.GetNetname(); num=p.GetNumber()
        pads.setdefault(num,set()).add(n)
    out[fp.GetReference()]=dict(value=fp.GetValue(), fpid=fp.GetFPIDAsString(), pads={k:sorted(v) for k,v in pads.items()}, attrs=fp.GetAttributes(), dnp=fp.IsDNP(), side='B' if fp.IsFlipped() else 'F', uuid=str(fp.m_Uuid.AsString()), path=str(fp.GetPath().AsString()))
json.dump(out,open('pcb_net.json','w'),indent=1)
print(len(out))
for r,d in sorted(out.items()):
    print(r,d['value'],d['fpid'],d['dnp'],d['path'], {k:v for k,v in d['pads'].items() if v!=['']} if r in('U3','U2','Q1','D1','D2','J1','SW1','R20','R21','R22','R23','R24','C22') else '')
