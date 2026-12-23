from .geometry import *

def build():
    Part('Graphite').pan((0,30,15),306,332,15,17,5).make(1,'BasePan',.48,2)
    foot=Part('Silicone').turn((130,-104,0),[(0,12),(1,14),(10,14),(11,12),(14,12)])
    mirror(foot.make(1,'RubberFeet',.32,origin=(0,30,0)),True)
    # Rolled C profile around the brew recess.
    for side,key in ((-1,'L'),(1,'R')):
        path=[]
        for cy,cz,r,start,end in [(47,46,14,180,270),(181,46,14,270,360),
              (181,354,14,0,90),(-65,354,14,90,180),(-65,281,14,180,270),
              (17,252,15,90,0)]:
            for i in range(11):
                a=rad(start+(end-start)*i/10)
                path.append(Vector((159.25*side,cy+r*cos(a),cz+r*sin(a))))
        skin=Part('Satin')
        skin.face(skin.ring(path),None)
        skin.make(1,'SideSkin_'+key,.44,SHELL)
    frame=Part('Graphite')
    frame.plate((152.95,114,199),160,336,11,11,X)
    frame.plate((152.95,-22.5,318),113,99,11,11,X)
    # Inside cheeks return behind the fascia. Back the reveals with dark metal.
    frame.plate((145.5,-22,317),112,100,3.86,10,X)
    frame.plate((73.45,35,265),146.9,19,4,1.6,F)
    frame.plate((73.45,79,365.6),146.9,12,2.9,2)
    frame.plate((73.45,190,362),146.9,12,2,2)
    frame.plate((148.8,131,368.8),2.7,106,4.8,1)
    frame.plate((143.5,42,151),7,14,238,3)
    frame.plate((129,115,33.1),37,150,6,6)
    # Rear cradle, dry compartment ledges and pump rest.
    frame.plate((47,174,47.7),93.6,39,6,2)
    frame.plate((120,122,312),53,49,5,2)
    frame.plate((44,78,31),87.6,38,8,3)
    frame.plate((95,173,38),12,35,23,3)
    # Base runners carry the motor bed, reservoir cradle and side uprights.
    frame.plate((128,112,23.05),30,148,14.1,5)
    frame.plate((44,78,21.5),72,32,11,4)
    frame.plate((70,174,30.35),34,31,28.7,4)
    frame.plate((122,174,39),55,22,5,2)
    for y in (61,125):
        frame.cyl((137,y,37),4.8,2,mat='Chrome')
    for z in (181,244):
        frame.plate((132,94,z),31,18,7,3)
    for y,z in [(47,48),(178,48),(178,351),(-61,350),(-61,284)]:
        frame.cyl((160.38,y,z),3.35,.7,X,'Chrome')
        frame.cyl((160.77,y,z),1.26,.1,X,'Graphite',6)
    mirror(frame.make(1,'InnerFrame',.25,origin=(0,0,0)))
    rear=Part('Graphite').plate((0,198,200),312,338,0,13,F).make(1,'RearVentPanel',thick=1.2)
    vents=Part('Satin')
    for x in (-121,121):
        vents.plate((x,198,79),39,4.8,8,2.38,F)
    cutter=vents.make(1,'CUT_Louvres',aux='Cutters')
    cut(rear,array(cutter,RIBS,(0,0,16)))
    cut(rear,Part('Satin').plate((0,198,199),144,242,12,15,F).make(1,'CUT_Sight',aux='Cutters'))
    edge(rear,.21)
    fascia=Part('Satin')
    profile=[(31,266),(-70,266)]
    for cy,cz,start in [(-70,276,-90),(-70,358,-180)]:
        for i in range(1 if start==-90 else 0,13):
            a=rad(start-i*7.5)
            profile.append((cy+10*cos(a),cz+10*sin(a)))
    profile.append((78,368))
    rows=[fascia.ring([Vector((-147,y,z)),Vector((147,y,z))]) for y,z in profile]
    for a,b in zip(rows,rows[1:]):
        fascia.face([a[0],a[1],b[1],b[0]],None)
    front=fascia.make(1,'FrontFascia',thick=1.6)
    ports=Part('Satin')
    for x,y in [(0,-30),(-123,-65),(123,-65)]:
        ports.cyl((x,y,266),5.8,9)
    cut(front,ports.make(1,'CUT_Feedthroughs',aux='Cutters'))
    edge(front,.34)
    Part('Graphite').plate((0,32,148),288,234,0,5,F).make(1,'Splashback',.35,1.5)
    deck=Part('Satin').pan((0,0,370),299,152,8,10,gauge=1.4)
    # Open-front bent wire fence and four welded shoes. Hollow stainless tube.
    deck.tube([(-139,-60,371),(-139,-60,382),(-139,65,382),
               (139,65,382),(139,-60,382),(139,-60,371)],2.35,
               'Chrome',bend=12,wall=.72)
    for x in (-139,139):
        for y in (-60,51):
            deck.cyl((x,y,371.6),4.5,1.8,mat='Chrome')
        deck.cyl((x,51,376.1),2.6,7.2,mat='Chrome')
    # Shallow embossed runners keep porcelain clear of condensate.
    for j in range(-4,5):
        deck.plate((0,13*j,371.1),245-abs(j)**2,2.25,.8,1.1,mat='Chrome')
    deck.make(1,'CupWarmerDeck',.26)
    Part('Graphite').plate((0,148,198),292,320,0,9,F).make(1,'HeatShield',thick=1.3)
    shield=bpy.data.objects['HeatShield']
    cut(shield,Part('Graphite').cyl((78,148,72),6.5,16,F).make(1,'CUT_Inlet',aux='Cutters'))
    edge(shield,.31)
