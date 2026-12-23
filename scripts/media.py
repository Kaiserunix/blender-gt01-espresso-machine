"""Portable preview assembly. FFmpeg paths come from the shell, never the scene."""
import os
import json
import re
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
PRE=ROOT/'previews'
VERSION='v03'
VIDEO=PRE/'espresso_kinematics_120f.mp4'
FF=os.environ.get('FFMPEG','ffmpeg')
FP=os.environ.get('FFPROBE','ffprobe')

def version(value):
    if not re.fullmatch(r'v[0-9]{2,}',value):
        raise ValueError('Expected a version like v03')
    return value

def media_options(parser,kind):
    parser.add_argument('--version',type=version,default=VERSION)
    parser.add_argument('--out-dir','--output-dir',type=Path,
                        help=f'Override work/{kind}/<version>')
    parser.add_argument('--video',type=Path,default=VIDEO,help='MP4 path')
    parser.add_argument('--fps-mode','-fps_mode',choices=['passthrough'],default='passthrough')

def ff(*args,data=None,capture=False):
    return subprocess.run([FF,'-loglevel','error','-y',*map(str,args)],input=data,
            stdout=subprocess.PIPE if capture else None,check=True).stdout

def probe(path,res=None):
    info=json.loads(subprocess.check_output([FP,'-v','error','-count_frames',
        '-show_entries','stream=codec_type,codec_name,width,height,pix_fmt,avg_frame_rate,r_frame_rate,nb_read_frames,duration',
        '-of','json',str(path)]))
    print(json.dumps(info,indent=2))
    v=[item for item in info['streams'] if item['codec_type']=='video']
    if len(v)!=1:
        raise ValueError('Expected one video stream')
    v=v[0]
    from fractions import Fraction
    if (v['codec_name']!='h264' or int(v['nb_read_frames'])!=120 or v['pix_fmt']!='yuv420p'
        or any(Fraction(v[k])!=24 for k in ('avg_frame_rate','r_frame_rate'))
        or abs(float(v['duration'])-5)>.01):
        raise ValueError('Invalid stream format or timing')
    size=(v['width'],v['height'])
    if res and res!=size:
        raise ValueError(('Unexpected resolution',size))
    return size

# Original 5 x 7 capital letters for deterministic labels on machines without fonts.
GLYPHS=dict(zip('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',[
'0e11131519110e','040c040404040e','0e11010204081f','1e01010e01011e','02060a121f0202',
'1f10101e01011e','0e10101e11110e','1f010204080808','0e11110e11110e','0e11110f01010e',
'0e11111f111111','1e11111e11111e','0f10101010100f','1e11111111111e','1f10101e10101f',
'1f10101e101010','0f10101711110f','1111111f111111','0e04040404040e','0702020212120c',
'11121418141211','1010101010101f','111b1515111111','11191513111111','0e11111111110e',
'1e11111e101010','0e11111115120d','1e11111e141211','0f10100e01011e','1f040404040404',
'1111111111110e','11111111110a04','1111111515150a','11110a040a1111','11110a04040404','1f01020408101f']))

class Sheet:
    def __init__(self,nx,ny,w,h,scale):
        self.w,self.h,self.n,self.k=w,h,nx,scale
        self.width=nx*w
        self.height=ny*(h+13*scale)
        self.pixels=bytearray(bytes((23,29,32))*self.width*self.height)

    def tile(self,i,label,rgb):
        w,h,k=self.w,self.h,self.k
        if len(rgb)!=3*w*h:
            raise ValueError('Incomplete RGB tile')
        x=(i%self.n)*w
        y=(i//self.n)*(h+13*k)
        for j in range(h):
            a=((y+j)*self.width+x)*3
            self.pixels[a:a+w*3]=rgb[j*w*3:(j+1)*w*3]
        for j,c in enumerate(label.upper()):
            if c not in GLYPHS:
                continue
            for row,mask in enumerate(bytes.fromhex(GLYPHS[c])):
                for col in range(5):
                    if not mask & (16>>col):
                        continue
                    for l in range(k):
                        a=((y+h+(3+row)*k+l)*self.width+x+(5+7*j+col)*k)*3
                        self.pixels[a:a+3*k]=bytes((243,197,126))*k
    def save(self,dest):
        ff('-f','rawvideo','-pix_fmt','rgb24','-s',f'{self.width}x{self.height}',
           '-i','pipe:0','-frames:v','1',dest,data=self.pixels)

def montage(files):
    sheet=Sheet(3,2,1280,1015,5)
    for i,(name,path) in enumerate(files):
        raw=ff('-i',path,'-vf','scale=1280:1015','-frames:v','1','-pix_fmt','rgb24',
               '-f','rawvideo','pipe:1',capture=True)
        sheet.tile(i,f'0{i+1}   '+name.replace('_',' '),raw)
    sheet.save(PRE/'six_view_audit.png')
