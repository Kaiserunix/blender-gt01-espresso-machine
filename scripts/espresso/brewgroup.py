from .geometry import *

def build():
    head=Part('Chrome')
    head.turn(HUB,[(6,38),(8,41),(12,41),(13,38),(16,38),(17,39),(23,39),
                   (25,41),(29,45),(32,46),(34,45),(35,43),(37,46),(39.2,46)])
    head.turn(HUB,[(13,38.1),(13.4,38.8),(15.7,38.8),(16,38.1)],Z,'Graphite')
    head.make(2,'GroupHead',.24)
    lock=Part('Chrome').turn(HUB,[(-10,34),(-10,42),(-9,44),(3,44),(4,42),(6,42),
                              (6,33),(4,33),(4,40),(-3,40),(-3,34)],closed=True)
    collar=lock.make(2,'BayonetCollar')
    slot=Part('Chrome')
    body=Part('Chrome').turn(HUB,[(-38,10.2),(-35,10),(-33,15),(-30,24),(-27,29),
                    (-23,33),(-19,35),(-12,35),(-11,33),(2.7,33),(2.7,30.6),
                    (-22,30.6),(-25,28),(-30,14),(-31,5),(-38,5)],closed=True)
    for angle in (0,180):
        a=rad(angle+PORT)
        slot.plate((36*cos(a),-30+36*sin(a),219.5),12,14,11,1.4,angle=angle+PORT)
        body.plate((36*cos(rad(angle)),-30,226),6.6,10,4,1.0)
    cut(collar,slot.make(2,'CUT_Bayonet',aux='Cutters'))
    edge(collar,.29)
    body.make(2,'PF_Body',.25,origin=HUB)
    gasket=Part('Silicone').turn(HUB,[(3.2,27.2),(3.2,32.7),(6,32.7),(6,27.2)],closed=True)
    gasket.make(2,'GroupGasket',.23)
    screen=Part('Satin').cyl((0,-30,230.8),27,1.6,n=96).make(2,'ShowerScreen')
    drill=Part('Satin')
    for ring in range(1,7):
        for i in range(6*ring):
            a=tau*(i+.5*(ring%2))/(ring*6)
            drill.cyl((ring*4*cos(a),-30+ring*4*sin(a),230.8),.72,5,n=10)
    cut(screen,drill.make(2,'CUT_Distribution',aux='Cutters'))
    edge(screen,.085)
    basket=Part('Satin').turn(HUB,[(-25,23),(-23,26),(-9,30),(2.9,30),(3,29),
          (-9,29),(-22,25),(-24,23)],closed=False)
    basket.make(2,'PF_Basket58',.13)
    # A single turned inlet and chamber terminate in two bored sockets.
    # The mirrored tubes start on the lower shoulder, clear of the centreline.
    seat=Part('Chrome').turn((0,-30,180),[
        (0,10.15),(.65,10.95),(1.35,11.2),(4.5,11.2),(5,10.7),
        (5.35,10.3),(5.8,10.3),(6.15,10.7),(7,10.7),(8,10.1),
        (8,5),(7.4,5),(5,9.1),(3,9.1)]).make(2,'PF_SpoutUnion')
    bores=Part('Chrome')
    for x in (-5.05,5.05):
        bores.cyl((x,-30,181.5),3.6,5)
    cut(seat,bores.make(2,'CUT_SpoutPorts',aux='Cutters'))
    edge(seat,.14)
    spout=Part('Chrome')
    # Tangent arcs give both ends horizontal mating planes and keep the
    # inner bend radius positive, even on the 9.4 mm outside diameter.
    arc=[(6.5*(1-cos(a)),6.5*sin(a),a) for a in (i*pi/48 for i in range(25))]
    path=[(5.05+x,180-z,a) for x,z,a in arc]+[(19-x,167+z,a) for x,z,a in reversed(arc)]
    def elbow(r):
        return [[Vector((x+r*cos(t)*cos(a),-30+r*sin(t),z+r*cos(t)*sin(a)))
                 for t in (tau*i/48 for i in range(48))] for x,z,a in path]
    lip=[[Vector((19+r*cos(t),-30+r*sin(t),z))
          for t in (tau*i/48 for i in range(48))]
         for z,r in [(165.8,5.7),(164.45,5.7),(164,5.4),(164,3.6)]]
    spout.loft(elbow(4.7)+lip+elbow(3.6)[::-1],close=True)
    mirror(spout.make(2,'PF_DualSpout',.12,origin=(0,-30,180)))
    axis=(0,-cos(rad(7)),-sin(rad(7)))
    end=(0,-61.8,201.9)
    Part('Chrome').turn(end,[(0,7.2),(4,9.8),(10,9.8),(12,8),(17,8),(20,12),
        (23,13.5),(24,12.8),(26,12.8),(27,13.3),(28,13.3)],axis).make(2,'PF_Ferrule',.3)
    grip=Part('Walnut')
    grip.turn(end,[(28,13),(30,13.8),(33,14.1),(38,13.9),(46,13.2),(59,12.9),
        (73,13.5),(85,14.9),(100,16.8),(112,17.6),(119,17.6),(124,17.1),
        (127,16.4),(129,15.5),(130,14.4)],axis,n=104)
    grip.make(2,'PF_WalnutGrip',.42)
    Part('Chrome').turn(end,[(130,14.2),(131,14.8),(134,14.1),(135,12),
        (136,7),(136.2,2)],axis).make(2,'PF_EndCap',.2)
