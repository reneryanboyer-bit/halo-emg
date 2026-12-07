import sys, json, uuid, copy
sys.path.insert(0,'.')
from sexp import *
from libs import flat, pins
G=2.54
PROJ='halo_emg_final'
D=json.load(open('pcb_net.json'))
ROOT=str(uuid.uuid5(uuid.NAMESPACE_URL,'halo-root'))
def U(*k): return str(uuid.uuid5(uuid.NAMESPACE_URL,'halo/'+'/'.join(map(str,k))))
S=Sym
def font(sz=1.27,bold=False):
    f=[S('font'),[S('size'),sz,sz]]
    if bold: f.append([S('bold'),S('yes')])
    return f
def eff(hide=False,justify=None,sz=1.27,bold=False):
    e=[S('effects'),font(sz,bold)]
    if justify: e.append([S('justify')]+[S(j) for j in justify.split()])
    if hide: e.append([S('hide'),S('yes')])
    return e
def prop(name,val,x,y,ang=0,hide=False,justify=None):
    return [S('property'),name,val,[S('at'),x,y,ang],eff(hide,justify)]

# ---------- custom symbols ----------
def box(lid, refp, value, left, right, w=15.24, desc=''):
    n=max(len(left),len(right)); h=(n+1)*G
    top=(n-1)*G/2
    sub=lid.split(':')[1]
    s=[S('symbol'),lid,[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],
       prop('Reference',refp,0,top+2*G),prop('Value',value,0,-top-2*G),prop('Footprint','',0,0,hide=True),
       prop('Datasheet','',0,0,hide=True),prop('Description',desc,0,0,hide=True),
       [S('symbol'),sub+'_0_1',[S('rectangle'),[S('start'),-w/2,top+G],[S('end'),w/2,-top-G],[S('stroke'),[S('width'),0.254],[S('type'),S('default')]],[S('fill'),[S('type'),S('background')]]]]]
    pl=[S('symbol'),sub+'_1_1']
    for side,lst in ((0,left),(180,right)):
        for i,p in enumerate(lst):
            if p is None: continue
            num,name,typ=p
            x=-w/2-G if side==0 else w/2+G
            pl.append([S('pin'),S(typ),S('line'),[S('at'),x,top-i*G,side],[S('length'),G],[S('name'),name,eff()],[S('number'),num,eff()]])
    s.append(pl); s.append([S('embedded_fonts'),S('no')])
    return s
xiao=box('Halo:XIAO_nRF52840_Sense','U','XIAO nRF52840 Sense',
  [('1','D0/A0','bidirectional'),('2','D1/A1','bidirectional'),('3','D2/A2','bidirectional'),('4','D3/A3','bidirectional'),('5','D4/SDA','bidirectional'),('6','D5/SCL','bidirectional'),('7','D6/TX','bidirectional'),('8','D7/RX','bidirectional'),('9','D8/SCK','bidirectional'),('10','D9/MISO','bidirectional'),('11','D10/MOSI','bidirectional')],
  [('12','3V3','power_out'),('13','GND','power_in'),('14','5V (VBUS)','passive'),None,('19','BAT+','passive'),('20','BAT-','passive'),None,('15','SWDIO','bidirectional'),('16','SWCLK','input'),('17','RST','input'),('18','GND','passive'),('21','NFC1','passive'),('22','NFC2','passive')],
  w=22.86, desc='Seeed Studio XIAO nRF52840 Sense, SMD castellated (soldered by hand)')
ldo=box('Halo:TPS7A2030PDBV','U','TPS7A2030PDBVR',[('1','IN','power_in'),('3','EN','input')],[('5','OUT','power_out'),('4','NC','no_connect'),('2','GND','power_in')],w=12.7,desc='TI TPS7A20 300 mA ultra-low-noise LDO, 3.0 V, SOT-23-5')
fpc=box('Halo:FPC_10P_0.5mm','J','FPC 10P 0.5mm H1.5',[],[(str(i),['GND','CH+','CH-','CH+','CH-','CH+','CH-','CH+','CH-','RLD'][i-1],'passive') for i in range(1,11)]+[('11','MP1','passive'),('12','MP2','passive')],w=10.16,desc='FPC 10-pin 0.5 mm, bottom contact, with 2 mounting pads')
LIBS={'Halo:XIAO_nRF52840_Sense':xiao,'Halo:TPS7A2030PDBV':ldo,'Halo:FPC_10P_0.5mm':fpc}
for lid in ['Analog_ADC:ADS1298xPAG','Device:R','Device:C','Device:D','Device:D_Schottky','Transistor_FET:AO3400A','Switch:SW_Push','Connector:TestPoint','power:GND','power:+3V3','power:VCC','power:VBUS','power:PWR_FLAG']:
    LIBS[lid]=flat(lid)
PINS={k:pins(v) for k,v in LIBS.items()}
def libprop(lid,name):
    for e in find(LIBS[lid],'property'):
        if e[1]==name: return e
items=[]; nc=[]; wires=[]; labels=[]; texts=[]; pwr_n=[0]
RAILS={'GND':'power:GND','+3V3':'power:+3V3','VBUS':'power:VBUS','AVDD':'power:VCC','VBAT':'power:VCC'}
def place_sym(lid, ref, value, X, Y, fp='', extra=None, inbom=True, dnp=False, onboard=True, rot=0, refpos=None, valpos=None):
    u=U('sym',ref)
    s=[S('symbol'),[S('lib_id'),lid],[S('at'),X,Y,rot],[S('unit'),1],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes' if inbom else 'no')],[S('on_board'),S('yes' if onboard else 'no')],[S('dnp'),S('yes' if dnp else 'no')],[S('uuid'),u]]
    for name,val in (('Reference',ref),('Value',value),('Footprint',fp),('Datasheet',None),('Description',None)):
        lp=libprop(lid,name)
        if val is None: val=lp[2] if lp else ''
        if lp and name in('Reference','Value'):
            at=find(lp,'at')[0]; x,y=X+float(at[1]),Y-float(at[2]); hide=any(isinstance(e,list) and e[0]=='effects' and find(e,'hide') for e in lp)
            j=None
            for e in find(lp,'effects'):
                for jj in find(e,'justify'): j=' '.join(map(str,jj[1:]))
        else: x,y,hide,j=X,Y,True,None
        if name=='Reference' and refpos: x,y=X+refpos[0],Y+refpos[1]; j=refpos[2] if len(refpos)>2 else None
        if name=='Value' and valpos: x,y=X+valpos[0],Y+valpos[1]; j=valpos[2] if len(valpos)>2 else None
        s.append(prop(name,val,round(x,2),round(y,2),0,hide,j))
    for k,v in (extra or {}).items(): s.append(prop(k,v,X,Y,0,True))
    for p in PINS[lid]: s.append([S('pin'),p['num'],[S('uuid'),U('pin',ref,p['num'])]])
    s.append([S('instances'),[S('project'),PROJ,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]])
    items.append(s); return u
DIRS={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}
def power(net, x, y, d):
    pwr_n[0]+=1; ref='#PWR%03d'%pwr_n[0]; lid=RAILS[net]
    if net=='GND': rot={(0,1):0,(0,-1):180,(1,0):90,(-1,0):270}[d]
    else: rot={(0,-1):0,(0,1):180,(-1,0):90,(1,0):270}[d]
    u=U('pwr',ref)
    s=[S('symbol'),[S('lib_id'),lid],[S('at'),x,y,rot],[S('unit'),1],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],[S('uuid'),u],
       prop('Reference',ref,x,y,0,True)]
    # value text placed beyond the symbol
    off=3.81 if net=='GND' else 3.81
    vx,vy=x+d[0]*(off+ (2.0 if d[0] else 0)),y+d[1]*off
    s.append(prop('Value',net,round(vx,2),round(vy,2),0,d[0]!=0,None))
    s+= [prop('Footprint','',x,y,0,True),prop('Datasheet','',x,y,0,True),prop('Description','',x,y,0,True),[S('pin'),'1',[S('uuid'),U('pp',ref)]],
         [S('instances'),[S('project'),PROJ,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]]]
    items.append(s)
def flag(net,x,y):
    pwr_n[0]+=1; ref='#FLG%02d'%pwr_n[0]
    s=[S('symbol'),[S('lib_id'),'power:PWR_FLAG'],[S('at'),x,y,0],[S('unit'),1],[S('exclude_from_sim'),S('no')],[S('in_bom'),S('yes')],[S('on_board'),S('yes')],[S('dnp'),S('no')],[S('uuid'),U('flg',ref)],
       prop('Reference',ref,x,y,0,True),prop('Value','PWR_FLAG',x,y-3.81,0,False),prop('Footprint','',x,y,0,True),prop('Datasheet','',x,y,0,True),prop('Description','',x,y,0,True),[S('pin'),'1',[S('uuid'),U('fp',ref)]],
       [S('instances'),[S('project'),PROJ,[S('path'),'/'+ROOT,[S('reference'),ref],[S('unit'),1]]]]]
    items.append(s)
    # rail symbol + wire
    if net=='GND': power('GND',x,y+2*G,(0,1)); wire(x,y,x,y+2*G)
    else: wire(x,y,x,y+2*G); glabel(net,x,y+2*G,(0,1))
def wire(x1,y1,x2,y2):
    wires.append([S('wire'),[S('pts'),[S('xy'),round(x1,2),round(y1,2)],[S('xy'),round(x2,2),round(y2,2)]],[S('stroke'),[S('width'),0],[S('type'),S('default')]],[S('uuid'),U('w',x1,y1,x2,y2)]])
def glabel(net,x,y,d):
    ang={(1,0):0,(-1,0):180,(0,-1):0,(0,1):0}[d]
    just='left' if ang==0 else 'right'
    labels.append([S('global_label'),net,[S('shape'),S('passive')],[S('at'),round(x,2),round(y,2),ang],[S('fields_autoplaced'),S('yes')],eff(justify=just),[S('uuid'),U('gl',net,x,y)],
        [S('property'),'Intersheetrefs','${INTERSHEET_REFS}',[S('at'),round(x,2),round(y,2),0],eff(hide=True,justify=just)]])
def text(t,x,y,sz=2.0,bold=True):
    texts.append([S('text'),t,[S('exclude_from_sim'),S('no')],[S('at'),x,y,0],eff(justify='left',sz=sz,bold=bold),[S('uuid'),U('t',t,x,y)]])
def part(ref, lid, X, Y, stub=G, **kw):
    d=D[ref]
    if lid in ('Device:R','Device:C') and 'refpos' not in kw: kw['refpos']=(3.81,-1.27,'left'); kw['valpos']=(3.81,1.27,'left')
    extra={}
    lc=LCSC.get(ref)
    if lc: extra['LCSC']=lc
    place_sym(lid, ref, d['value'], X, Y, fp=d['fpid'], extra=extra, dnp=d['dnp'], inbom=not (d['attrs'] & 8), **kw)
    for p in PINS[lid]:
        nets=d['pads'].get(p['num'],[''])
        net=nets[0]
        px,py=X+p['x'],Y-p['y']
        if net=='':
            nc.append([S('no_connect'),[S('at'),round(px,2),round(py,2)],[S('uuid'),U('nc',ref,p['num'])]]); continue
        dx,dy=DIRS[p['rot']]
        ex,ey=px+dx*stub,py+dy*stub
        wire(px,py,ex,ey)
        if net=='GND' or (net in RAILS and dx==0): power(net,ex,ey,(dx,dy))
        else: glabel(net,ex,ey,(dx,dy))
LCSC={p['ref']:p['lcsc'] for p in json.load(open('/workspace/work/devis/pcb/l5/halo_emg_parts.json')) if p['lcsc']}
def g(v): return round(round(v/G)*G,2)

# ---------------- layout (A3, mm) ----------------
text('Halo EMG — 8-channel EMG wristband board (René, Hack Club Half Life)',20.32,21.59,2.5)
text('Netlist identical to pcb/halo_emg_final.kicad_pcb (checked by script). Global labels = same net.',20.32,26.67,1.5,False)
# A. ADC
text('ADS1298 — 24-bit 8-ch biopotential AFE',20.32,35.56)
part('U1','Analog_ADC:ADS1298xPAG',g(76.2),g(119.38),stub=2*G,refpos=(-17.78,-46.99,'left'),valpos=(-12.7,-46.99,'left'))
# B. Input filters
text('Input RC filters (5.1k + 47pF C0G to GND + 4.7nF X7R differential), x8',137.16,30.48)
for i in range(8):
    ch=i+1; y=g(43.18+i*20.32); x0=142.24
    part(f'R{ch}P','Device:R',x0,y); part(f'R{ch}N','Device:R',x0+22.86,y)
    part(f'C{ch}P','Device:C',x0+45.72,y); part(f'C{ch}N','Device:C',x0+68.58,y); part(f'C{ch}D','Device:C',x0+91.44,y)
# C. connectors
text('Electrode FPC connectors',279.4,30.48)
part('J1','Halo:FPC_10P_0.5mm',g(287.02),g(58.42),stub=2*G)
part('J2','Halo:FPC_10P_0.5mm',g(287.02),g(106.68),stub=2*G)
# D. MCU
text('MCU + BLE + IMU (hand-soldered, top side)',279.4,137.16)
part('U3','Halo:XIAO_nRF52840_Sense',g(304.8),g(167.64),stub=2*G)
# E. button + SWD
text('Button / SWD',355.6,30.48)
part('SW1','Switch:SW_Push',g(370.84),g(45.72),refpos=(0,-5.08),valpos=(0,3.81))
part('TP7','Connector:TestPoint',g(365.76),g(66.04)); part('TP8','Connector:TestPoint',g(381.0),g(66.04))
# F. RLD
text('Right-leg drive (RLD)',355.6,83.82)
part('R20','Device:R',g(363.22),g(99.06)); part('C22','Device:C',g(381.0),g(99.06)); part('R21','Device:R',g(398.78),g(99.06))
# G. ERM
text('Vibration motor (ERM) driver',355.6,121.92)
part('Q1','Transistor_FET:AO3400A',g(370.84),g(144.78))
part('R23','Device:R',g(358.14),g(160.02)); part('R24','Device:R',g(391.16),g(160.02))
part('D1','Device:D',g(370.84),g(175.26)); part('TP6','Connector:TestPoint',g(398.78),g(137.16))
# H. power
text('Power: 3.0 V low-noise analog LDO, decoupling, test pads',20.32,210.82)
part('U2','Halo:TPS7A2030PDBV',g(40.64),g(231.14),stub=2*G)
part('R22','Device:R',g(76.2),g(231.14))
part('D2','Device:D_Schottky',g(111.76),g(220.98))
for i,r in enumerate(['TP1','TP2','TP3','TP4','TP5']): part(r,'Connector:TestPoint',g(66.04+i*12.7),g(254.0))
caps=['C10','C11','C12','C13','C24','C14','C15','C16','C17','C18','C19','C20','C21','C23']
for i,r in enumerate(caps): part(r,'Device:C',g(139.7+i*15.24),g(231.14))
text('Decoupling: AVDD (C10-C13, C24) | VREFP (C14, C15) | VCAP1-4 (C16-C19) | DVDD +3V3 (C20, C21) | VBAT (C23)',139.7,215.9,1.27,False)
# power flags
text('Power flags (ERC)',20.32,257.81,1.27,False)
for i,n in enumerate(['GND','VBAT','VBUS']): flag(n,g(25.4+i*15.24),g(269.24))
text('Notes: U3 XIAO and SW1 are on the top side (hand-soldered / not assembled); everything else is on the bottom side (JLCPCB assembly).',139.7,256.54,1.27,False)
text('Board: 4 layers, 32 x 28 x 1.0 mm, KiCad 9.0.2. TP1-TP8 are bare test/solder pads (battery, charger 5 V, motor, SWD).',139.7,261.62,1.27,False)

sch=[S('kicad_sch'),[S('version'),20250114],[S('generator'),'eeschema'],[S('generator_version'),'9.0'],[S('uuid'),ROOT],[S('paper'),'A3'],
     [S('title_block'),[S('title'),'Halo EMG — wristband EMG board'],[S('date'),'2026-12-07'],[S('rev'),'1'],[S('company'),'René Boyer — Hack Club Half Life'],[S('comment'),1,'Schematic regenerated from the routed PCB netlist (exact match)']],
     [S('lib_symbols')]+list(LIBS.values())]
sch+=wires+nc+labels+texts+items
sch+=[[S('sheet_instances'),[S('path'),'/',[S('page'),'1']]],[S('embedded_fonts'),S('no')]]
open(sys.argv[1] if len(sys.argv)>1 else 'halo_emg_final.kicad_sch','w').write(dump(sch)+'\n')
json.dump({r:'/'+U('sym',r) for r in D},open('sym_paths.json','w'))
print('ok',len(items))
