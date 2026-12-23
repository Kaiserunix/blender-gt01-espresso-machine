from math import radians as rad
from mathutils import Vector

REVISION = 'GT-01 / 03'

GROUPS = (
    '00_Studio_Camera_Lights', '01_Chassis_InnerOuter', '02_BrewGroup_Portafilter',
    '03_Controls_Gauge', '04_WaterTank_DripTray', '05_Steam_HotWater')
HUB = (0, -30, 226)
PIN = (0, 194, 374)
BALL = (-123, -65, 253)
RIBS = 13
PORT = 32
SHELL = 1.5

def mm(xyz):
    return Vector(xyz) * 0.001
