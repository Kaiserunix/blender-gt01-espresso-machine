from .geometry import *

def union(p,base,axis,r):
    """Compression socket, hex gland, shoulder and exposed ferrule."""
    p.turn(base,[(0,r),(1,r+.55),(2,r+.55),(2.4,r-.5)],axis,'Brass')
    p.cyl(Vector(base)+Vector(axis)*4.5,r+1.05,4.2,axis,'Brass',6)
    p.turn(base,[(6.6,r-.7),(7.3,r-.7),(7.8,r-1.2),(8.8,r-1.2),
                 (9.45,r-1.85)],axis,'Brass')

def build():
    for key,x,base,r,h in [('Brew',65,131,43,158),('Steam',-65,102,49,206)]:
        p=Part('Copper')
        # Dished ends with rolled retaining bands.
        dish=[(19*(1-cos(i*pi/32)),r*sin(i*pi/32)) for i in range(1,17)]
        p.turn((x,91,base),dish+[(h-z,s) for z,s in dish[::-1]],n=96)
        for z in (base+23,base+h-23):
            p.turn((x,91,z),[(-4,r+.1),(-4,r+1.4),(-3,r+2.5),(3,r+2.5),
                              (4,r+1.4),(4,r+.1)],Z,'Brass',closed=True)
        top=base+h
        p.turn((x,91,top),[(-.55,9),(1,9.4),(1.8,8.2)],mat='Brass')
        union(p,(x,91,top+1.8),Z,7.9)
        p.cyl((x,91,base-2.7),8,6,mat='Brass',n=6)
        p.cyl((x,91,base-6.85),5.6,2.3,mat='Brass')
        side=1 if x>0 else -1
        for level in (181,244):
            p.plate((side*(116.5+65+r-1)/2,91,level),52.5-r,14,6,1.6,mat='Graphite')
            p.plate((side*(65+r-.85),91,level),2.4,16,20,1.1,mat='Brass')
        p.make(1,'Boiler_'+key,.46)
        probe=Part('Brass')
        union(probe,(x+18,91,top-2.8),Z,5.85)
        probe.cyl((x+18,91,top+10.825),3.9,8.35,mat='Enamel')
        probe.tube([(x+18,91,top+15),(x+18,91,343),(x+18,12,343),
            (30+x*.21,12,333),(30+x*.21,-77,320)],1.65,'Silicone')
        probe.make(1,'Probe_'+key,.23)
    pump=Part('Graphite').turn((62,78,72),[(-50,15),(-45,19),(-35,19),
        (-33,23),(26,23),(31,20),(34,20)],X)
    pump.cyl((102,78,72),17,12,X,'Brass')
    pump.plate((55,78,42),82,37,14,5)
    pump.make(1,'PumpAssembly',.6)
    feed=Part('Brass').plate((-8,78,72),29,28,23,4)
    feed.tube([(108,78,72),(124,78,72),(124,138,72),(78,138,72),
              (78,153.62,72)],3.6,'Copper')
    for x,z,u,height in ((65,123,-1,105),(-65,94,-15,88.75)):
        feed.tube([(u,78,83.5),(u,78,height),
                  (x,91,height),(x,91,z)],3.4,'Copper')
        feed.cyl((u,78,85.1),5.7,3.2,mat='Brass',n=6)
        feed.cyl((x,91,z-1.25),6.8,2.5,mat='Brass',n=6)
    feed.tube([(6.5,78,72),(12,78,72)],4)
    feed.make(1,'FeedManifold',.35)
    brew=Part('Copper')
    brew.tube([(65,91,300.25),(65,91,321),(0,91,321),(0,-30,321),(0,-30,266)],4.1,bend=16)
    brew.cyl((0,-30,273.4),9,13,mat='Brass',n=6)
    brew.make(1,'Pipe_Brew',.26)
    steam=Part('Copper')
    steam.tube([(-65,91,319.25),(-65,91,349),(-123,71,349),(-123,-65,349),
                (-123,-65,266)],4,bend=17)
    steam.cyl((-65,91,329),6,13,mat='Brass')
    union(steam,(-65,95.1,329),(0,1,0),6)
    steam.cyl((-123,-65,316),11,24,F,'Brass',6)
    steam.make(1,'Pipe_Steam',.24)
    hot=Part('Copper')
    hot.tube([(-65,104.55,329),(-65,125,329),(123,125,329),(123,-65,329),(123,-65,266)],3.8,bend=18)
    hot.cyl((123,-65,316),11,24,F,'Brass',6)
    hot.make(1,'Pipe_HotWater',.24)
