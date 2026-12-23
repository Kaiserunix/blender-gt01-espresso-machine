from .geometry import *

def build():
    Part('PMMA').pan((0,174,52),174,38,288,10,4).make(4,'WaterTank',.43,2.6)
    cover=Part('Graphite').plate((0,174,343),178,41,3,8)
    cover.plate((0,174,345.3),166,33,1.6,6,mat='Satin')
    for x in (-49,49):
        cover.cyl((x,174,347.1),7,2,mat='Brass')
    cover.make(4,'TankCover',.64)
    handle=Part('Chrome').tube([(-49,174,348.1),(-49,174,363),(49,174,363),(49,174,348.1)],3.3)
    handle.turn((0,174,363),[(-34,3.34),(-34,4.6),(-31,5.3),(31,5.3),(34,4.6),(34,3.34)],X,'Graphite',closed=True)
    handle.make(4,'TankHandle',.16)
    scale=Part('Enamel')
    for i in range(21):
        scale.plate((0,194.53,102+i*10),44 if i%5==0 else 18,1.3,.43,.5,F)
    scale.make(4,'TankLevelScale',.13)
    # Pressed cover with a returned inner lip and concentric hinge knuckles.
    rows=[[Vector((x,y+131.5,z)) for x,y in loop(w,d,r)] for w,d,r,z in
        [(298,105,10,372.2),(298,105,10,378.4),(296.8,103.8,9.4,379),
         (294.8,101.8,8.4,379),(294.8,101.8,8.4,373.8)]]
    lid=Part('Satin').loft(rows)
    for x in (-88,88):
        lid.turn((x,194,374),[(-13,2.65),(-13,5.5),(13,5.5),(13,2.65)],X,closed=True)
        lid.plate((x,186.3,374.2),24,5.6,2.9,1.2)
    lid.make(4,'ServiceLid',.31)
    Part('Chrome').cyl(PIN,2.5,299,X).make(4,'LidHingePin',.25)
    damp=Part('Graphite')
    for x in (-124,124):
        damp.turn((x,194,374),[(-16,2.65),(-16,5.7),(16,5.7),(16,2.65)],X,closed=True)
        damp.plate((x,191,366),27,12,6,2)
    damp.make(4,'LidDamper',.42)
    bin=Part('Graphite').pan((-120,118,315.5),46,49,49,7,gauge=2,lip=2.5)
    bin.loft([[Vector((x-120,y+118,z)) for x,y in loop(w,d,r)]
              for w,d,r,z in [(52,55,10,364.5),(52,55,10,366.4),
                              (48,51,8,366.4),(48,51,8,364.5)]],'Brass',close=True)
    bin.make(4,'DryBeanBin',.46)
    basin=Part('Satin').pan((0,-55.5,32.6),276,161,19,11,gauge=1.5)
    basin.plate((0,-138,42),94,10,2.5,4,F,'Graphite')
    basin.plate((0,-139.8,42),79,3,1.1,1.2,F,'Chrome')
    basin.make(4,'DripTrayBasin',.44)
    rim=Part('Satin')
    rim.loft([[Vector((x,y-55.5,z)) for x,y in loop(w,d,r)] for w,d,r,z in
           [(277,162,12,52),(277,162,12,55),(257,144,1.7,55),(257,144,1.7,52)]],close=True)
    rim.make(4,'GrateFrame',.55)
    bars=Part('Satin').plate((-124,-55.5,53.5),4.7,144,3,2)
    array(bars.make(4,'GrateSlats',.63),32,(8,0,0))
    rail=Part('Graphite').plate((142.5,-56,42),6,157,23,2)
    rail.plate((136.5,-56,30.9),17,157,1.6,.65)
    rail.plate((142.5,-56,54.2),5.8,153,1.4,2,mat='Satin')
    rail.plate((142.5,-56,54.95),1.45,99,.1,.6,mat='Brass')
    rail.plate((143,-50,23.05),4,138,14.1,1)
    rail.plate((132,-53,29.6),7,148,1.0,2,mat='Chrome')
    rail.plate((139.25,-56,45),.45,142,6,.2,mat='Satin')
    rail.plate((145.8,-56,43),.6,142,4,.25,mat='Satin')
    for y in (-117,-9):
        rail.cyl((142.5,y,55.1),1.6,.4,mat='Graphite',n=6)
    mirror(rail.make(4,'TrayRails',.34,origin=(0,0,0)))
