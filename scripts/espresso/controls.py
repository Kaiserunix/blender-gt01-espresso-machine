from .geometry import *

SEGMENTS=('abcedf','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')

def number(part,value,x,y,z,h,ink):
    # True extruded seven-segment glyphs with independent decimal point.
    step=h*.7
    pos=x-(sum(.34 if k=='.' else 1 for k in value)-1)*step*.5
    for k in value:
        if k=='.':
            part.cyl((pos-.29*step,y,z-h*.44),h*.064,.22,F,ink,24)
            pos+=step*.34
            continue
        for label,dx,dz in zip('abcdefg',[0,1,1,0,-1,-1,0],[2,1,-1,-2,-1,1,0]):
            if label not in SEGMENTS[int(k)]:
                continue
            a,b=(.392,.114) if dx==0 else (.114,.392)
            if h<6:
                a,b=(.416,.158) if dx==0 else (.158,.416)
            part.plate((pos+dx*.228*h,y,z+dz*.228*h),a*h,b*h,.22,.04*h,F,ink)
        pos+=step

def build():
    cx=-54
    cz=317
    case=Part('Chrome').turn((cx,-80.8,cz),[(0,32),(1,34),(4,34),(5,33),
        (6,32.7),(9.5,32.7),(11.5,31),(11.5,29.2),(9.5,28.8),(1,28.8),
        (1,25),(0,25)],F,closed=True)
    case.make(3,'GaugeCase',.31)
    dial=Part('Enamel').cyl((cx,-83,cz),28.74,1.6,F,n=112)
    for sign,total,labels in [(1,32,('0','4','8','12','16')),(-1,24,('0','1','2','3'))]:
        zones=[(8,10,'Jade'),(12,16,'Red')] if sign==1 else [(1,1.5,'Jade')]
        for start,end,pigment in zones:
            rows=[]
            for i in range(33):
                a=rad(-70+140*(start+(end-start)*i/32)/int(labels[-1]))
                rows.append([Vector((cx+r*sin(a),y,cz+sign*(2+r*cos(a))))
                    for r,y in [(24.05,-83.81),(26.18,-83.81),(26.18,-84.05),(24.05,-84.05)]])
            dial.loft(rows,pigment)
        for i in range(total+1):
            a=rad(70-140*i/total)
            major=i%8==0
            R=22.25 if major else 22.88
            dial.plate((cx+R*sin(a),-83.93,cz+sign*(2+R*cos(a))),
                      .93 if major else .62,3.2 if major else 1.94,.21,.09,F,
                      'Silicone',-sign*70+sign*140*i/total)
        for i,label in enumerate(labels):
            a=rad(70-140*i/(len(labels)-1))
            number(dial,label,cx-17*sin(a),-83.93,cz+sign*(2+17*cos(a)),4.6,'Silicone')
    dial.plate((cx,-83.93,cz),48,.38,.2,.12,F,'Brass')
    # A pair of engraved unit marks, readable without font files.
    for xoff,zoff in ((-9,3),(9,-3)):
        for i,strokes in enumerate((
             ('110','101','110','101','110'),
             ('010','101','111','101','101'),
             ('110','101','110','101','101'))):
            for row,line in enumerate(strokes):
                for j,bit in enumerate(line):
                    if bit=='1':
                        dial.plate((cx+xoff+(i-1)*1.88+(j-1)*.44,-83.93,
                              cz+zoff+(2-row)*.45),.4,.42,.2,.052,F,'Graphite')
    dial.make(3,'GaugeDualDial')
    Part('Crystal').cyl((cx,-90,cz),28.72,1.24,F,n=112).make(3,'GaugeGlass',.32)
    for name,dz,ang,mat in [('Brew',3,14,'Silicone'),('Steam',-3,191,'Red')]:
        origin=(cx,-86,cz+dz)
        pointer=Part(mat)
        a=rad(ang)
        points=[(-1,-1.8),(1,-1.8),(.89,6),(.18,22),(-.18,22),(-.89,6)]
        if name=='Steam':
            points=[(-.71,-1.6),(.71,-1.6),(.76,13),(1.4,14.5),(.14,21),
                    (-.14,21),(-1.4,14.5),(-.76,13)]
        rot=Matrix.Rotation(a,3,'Y')
        pointer.loft([[Vector(origin)+rot@Vector((x,y,z)) for x,z in points] for y in (-.36,.36)])
        pointer.cyl((cx,-86.7,cz+dz),1.62,.66,F,'Brass')
        pointer.make(3,'Needle_'+name,.077,origin=origin)
    pid=Part('Graphite').plate((27,-82,321),66,33,2.4,6,F)
    pid.plate((27,-84,321),61,28,1.6,4,F,'Smoke')
    pid.make(3,'PID_Module',.53)
    digits=Part('Amber')
    number(digits,'93.0',27,-84.94,321,16,'Amber')
    digits.make(3,'PID_Digits',.061)
    for name,x in [('Plus',44),('Minus',22)]:
        button=Part('Chrome').cyl((x,-83.2,292),6.8,4.8,F)
        button.cyl((x,-85.84,292),5.95,.48,F,'Graphite')
        button.plate((x,-86.2,292),5.8,.94,.22,.3,F,'Enamel')
        if name=='Plus':
            button.plate((x,-86.2,292),.94,5.8,.22,.3,F,'Enamel')
        button.make(3,'PID_'+name,.22)
    power=Part('Graphite').cyl((-9,-81.65,292),8.4,1.7,F)
    power.cyl((-9,-84.4,292),7.5,3.8,F,'Chrome',6)
    power.cyl((-9,-86.9,292),4.85,1.2,F,'Graphite')
    power.tube([(-9,-87.2,292),(-9,-101,300)],2.6,'Chrome')
    power.cyl((6,-81.55,292),3.28,1.5,F,'Chrome')
    power.turn((6,-82.3,292),[(0,2.24),(.5,2.26),(1.28,1.68),(1.65,.9)],F,'Amber')
    power.make(3,'PowerToggle',.28)
    lever=Part('Chrome').cyl((79,-84,316),11,6.4,F)
    lever.cyl((79,-94,316),5.2,14,F)
    lever.plate((79,-106.5,326),15,44,11,7,F,'Walnut')
    lever.make(3,'BrewLever',.67)
    for key,x in [('Steam',-123),('HotWater',123)]:
        knob=Part('Chrome').turn((x,-80.8,316),[(0,19),(2,20),(5,20),(7,14),(11,14)],F)
        knob.turn((x,-91.8,316),[(0,17),(2,20),(5,21),(21,21),(23,20.6),
                 (26,18.7),(27,14)],F,'Walnut')
        knob.cyl((x,-119.2,316),10,.8,F)
        knob.plate((x,-118.9,328),1.25,4,.8,.5,F,'Brass')
        knob.make(3,key+'Knob',.33)
