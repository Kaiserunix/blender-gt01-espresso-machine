from .geometry import *

def build():
    socket=Part('Chrome').turn(BALL,[(-6,10),(-6,14),(-4,15),(4,15),(7,13),
        (9,12),(10,16),(12,16),(12,10.5),(4,10.5),(0,11.2)],closed=True)
    socket.make(5,'SteamSocket',.28)
    Part('Chrome').turn(BALL,[(10.4*sin(a*.05),10.4*cos(a*.05))
        for a in range(-30,31)]).make(5,'SteamBall')
    Part('Chrome').tube([(-123,-65,244),(-123,-65,212),(-135,-107,176),
         (-135,-107,103)],5,wall=1.25,bend=16).make(5,'SteamTube',.16)
    sleeve=Part('Silicone')
    profile=[(115,5.06),(115,8),(116,9),(119,9)]
    for i in range(7):
        z=120+i*4
        profile.extend([(z,8.3),(z+1,8.3),(z+2,9),(z+3,9)])
    profile.extend([(151,9),(153,8),(153,5.06)])
    sleeve.turn((-135,-107,0),profile,closed=True).make(5,'SteamSleeve',.19)
    tip=Part('Chrome').turn((-135,-107,0),[(85,4),(86,6),(91,7),(94,7),
          (96,6),(101,6),(103,5),(103,3.7),(88,3.7),(88,.9),(85,.9)],closed=True)
    nozzle=tip.make(5,'SteamTip')
    jets=Part('Satin')
    for i in range(3):
        a=tau*i/3
        jets.cyl((-135+2.47*cos(a),-107+2.47*sin(a),86.4),.56,6,n=16)
    cut(nozzle,jets.make(5,'CUT_Jets',aux='Cutters'))
    edge(nozzle,.12)
    water=Part('Chrome')
    water.turn((123,-65,0),[(247,8),(249,11),(258,11),(261,14),(265.2,14)])
    water.tube([(123,-65,247),(123,-65,220),(113,-93,182),(113,-93,155)],6,wall=1.3)
    water.turn((113,-93,0),[(137,5),(137,9),(140,10),(153,10),(155,7),(155,5)],closed=True)
    water.make(5,'HotWaterSpout',.21)
