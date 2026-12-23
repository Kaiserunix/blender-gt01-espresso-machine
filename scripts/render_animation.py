import argparse
import bpy
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from espresso.studio import gpu
from espresso.dimensions import REVISION
from media import ROOT,ff,probe,media_options

def resolution(value):
    w,sep,h=value.lower().partition('x')
    w=int(w)
    h=int(h) if sep else round(w*9/32)*2
    if w%2 or h%2 or min(w,h)<32:
        raise ValueError('Expected even dimensions, e.g. 1920x1080')
    return w,h

def options(args):
    parser=argparse.ArgumentParser()
    media_options(parser,'frames')
    parser.add_argument('--samples',type=int,default=64)
    parser.add_argument('--res',type=resolution,default=(1920,1080))
    parser.add_argument('--test-frame',type=int,nargs='+',action='extend',choices=range(1,121),
                        metavar='FRAME',help='Only render the listed PNGs, leave the movie untouched')
    a=parser.parse_args(args)
    if a.samples<1:
        raise ValueError('Positive samples required')
    if a.out_dir is None:
        a.out_dir=ROOT/'work/frames'/a.version
    return a

def encode(out,video,res,fps_mode):
    video.parent.mkdir(parents=True,exist_ok=True)
    tmp=video.with_suffix('.review.mp4')
    ff('-framerate','24','-start_number','1','-i',out/'%04d.png','-frames:v','120',
       '-fps_mode',fps_mode,'-an','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',
       '-movflags','+faststart',tmp)
    probe(tmp,res)
    tmp.replace(video)

def main(args):
    a=options(args)
    s=bpy.context.scene
    if not bpy.app.background or s.get('assembly_revision')!=REVISION:
        raise RuntimeError('Use the rebuilt V3 file in a background process')
    gpu(s)
    s.cycles.samples=a.samples
    s.render.resolution_x,s.render.resolution_y=a.res
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    out=a.out_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for f in a.test_frame or range(1,121):
        s.frame_set(f)
        if s.camera.name!=('Camera_B' if 44<=f<=82 else 'Camera_A'):
            raise RuntimeError(f'Camera cut at {f}')
        path=out/f'{f:04d}.png'
        s.render.filepath=str(path)
        start=time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not path.is_file():
            raise RuntimeError(f'Failed frame {f}')
        print('FRAME',f,s.camera.name,round(time.monotonic()-start,3),'s',flush=True)
    if a.test_frame:
        return
    encode(out,a.video,a.res,a.fps_mode)

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
