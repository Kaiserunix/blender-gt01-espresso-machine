"""Decode the exported movie, never the source sequence, for review."""
import argparse
import subprocess
from pathlib import Path
from media import ROOT,PRE,FF,ff,probe,Sheet,media_options

def lite_review(out,folder):
    """Small contact sheets, critical crops and stills for remote review."""
    folder.mkdir(parents=True,exist_ok=True)
    files=[out/f'contact_{f:03d}_{f+19:03d}.png' for f in range(1,121,20)]
    files.extend(out/f'detail_{key}.png' for key in
                 ('bayonet_080','dial_059','expanded_085','fascia_068','hinge_040','rails_059'))
    files.extend(PRE/f'{key}.png' for key in
                 ('hero_front','rear_vents','open_interior_cutaway','exploded_assembly','six_view_audit'))
    for path in files:
        ff('-i',path,'-vf',"scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease:flags=lanczos",
           '-frames:v','1','-q:v','3',folder/(path.stem+'.jpg'))
    print(f'Created {len(files)} review JPEGs')

def build(args=None):
    parser=argparse.ArgumentParser(description=__doc__)
    media_options(parser,'qa')
    parser.add_argument('--lite-dir',type=Path,help='Also convert selected sheets and previews to small JPEGs')
    a=parser.parse_args(args)
    w,h=probe(a.video)
    out=a.out_dir or ROOT/'work/qa'/a.version
    out.mkdir(parents=True,exist_ok=True)
    source=[FF,'-loglevel','error','-i',str(a.video),'-vf','scale=384:216:flags=lanczos',
            '-fps_mode',a.fps_mode,'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    with subprocess.Popen(source,stdout=subprocess.PIPE) as p:
        for start in range(1,121,20):
            sheet=Sheet(5,4,384,216,2)
            for i in range(20):
                rgb=p.stdout.read(384*216*3)
                sheet.tile(i,f'F {i+start:03d}',rgb)
            sheet.save(out/f'contact_{start:03d}_{start+19:03d}.png')
        if p.stdout.read() or p.wait()!=0:
            raise RuntimeError('Decoder or frame count error')
    for frame in [1,40,80,120]:
        name=out/f'keyframe_{frame:03d}.png'
        ff('-i',a.video,'-vf',f'select=eq(n\\,{frame-1})','-frames:v','1',name)
    # The grate is best seen looking down at F59. F80 records the low
    # underside view and F85 checks the four mechanisms in the wide shot.
    details=[
        ('bayonet',80,.43,.30,.27,.42),('release',56,.39,.36,.28,.29),
        ('steam',40,.30,.32,.21,.56),('hinge',40,.305,0,.40,.45),
        ('instrument',1,.38,.27,.31,.24),('tray',80,.10,.64,.76,.29),
        ('rails',59,.26,.58,.48,.40),('expanded',85,.28,.025,.47,.96),
        ('dial',59,.40,.23,.20,.17),('fascia',68,.31,.045,.43,.36)]
    for label,frame,x,y,sx,sy in details:
        crop=f'crop={int(w*sx)}:{int(h*sy)}:{int(w*x)}:{int(h*y)}'
        ff('-i',a.video,'-vf',f'select=eq(n\\,{frame-1}),'+crop+',scale=iw*2:ih*2:flags=lanczos',
           '-frames:v','1',out/f'detail_{label}_{frame:03d}.png')
    print(f'Decoded 120 frames, 6 proof sheets, 4 keys and {len(details)} details')
    if a.lite_dir:
        lite_review(out,a.lite_dir)

if __name__=='__main__':
    build()
