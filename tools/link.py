import pcbnew, json, sys
f=sys.argv[1]; paths=json.load(open('sym_paths.json'))
b=pcbnew.LoadBoard(f)
for fp in b.GetFootprints():
    r=fp.GetReference()
    fp.SetPath(pcbnew.KIID_PATH(paths[r]))
    fp.SetSheetfile('halo_emg_final.kicad_sch'); fp.SetSheetname('/')
b.Save(f); print('linked')
# assign the schematic's "unconnected-(...)" nets to no-connect pads, exactly as KiCad's Update PCB does
sys.path.insert(0,'.')
from sexp import parse, find
net=parse(open(sys.argv[2]).read())
b=pcbnew.LoadBoard(f); n=0
for nn in find(find(net,'nets')[0],'net'):
    name=find(nn,'name')[0][1]
    if not name.startswith('unconnected-'): continue
    for nd in find(nn,'node'):
        r=find(nd,'ref')[0][1]; p=find(nd,'pin')[0][1]
        fp=b.FindFootprintByReference(r)
        for pad in fp.Pads():
            if pad.GetNumber()==p and pad.GetNetCode()==0:
                ni=b.FindNet(name)
                if ni is None: ni=pcbnew.NETINFO_ITEM(b,name); b.Add(ni)
                pad.SetNet(ni); n+=1
b.Save(f); print('nc nets set',n)
