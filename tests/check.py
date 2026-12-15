import runpy, tempfile, subprocess as sp,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
vid=root/'skills/creator-video-production/scripts'
multi=root/'skills/creator-multi-platform/scripts'
plan=runpy.run_path(str(vid/'plan.py'))['resolve']
base=json.loads((root/'profile.template.json').read_text())
assert not plan(base)['候选步骤'] and '插图' in plan(base)['待确认']
a=dict(base,插图=True,插图风格='水彩',字幕=True,字幕字体='测试字体',字幕样式='白字',AI片头=False)
b=dict(base,插图=False,字幕=False,AI片头=False)
assert len(plan(a)['候选步骤'])==2 and not plan(b)['候选步骤']
one=plan(a,{'插图':False})
assert '插图风格' not in one['本期设置'] and '插图风格' not in one['待确认']
assert a['插图'] and plan(a)['本期设置']['插图风格']=='水彩'
try: plan({'插图':'false'})
except ValueError: pass
else: raise AssertionError()
with tempfile.TemporaryDirectory() as tmp:
 def call(*args):
  return sp.check_output(args,cwd=tmp,text=True)
 call('ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=180x320:d=2','-f','lavfi','-i','sine=frequency=440:duration=2','-c:a','aac','in.mp4')
 assert '2.00s' in call('python3',vid/'probe_audio.py','in.mp4')
 for i,c in enumerate(['white','black'],1):
  call('ffmpeg','-v','error','-f','lavfi','-i',f'color={c}:s=1920x1080','-frames:v','1',f'bili_ch_{i}.png')
 call('python3',multi/'build_bili_horizontal.py','--vertical-video','in.mp4','--panels-dir','.','--switches','1','--output','out.mp4','--qc-grid','check.jpg')
 info=json.loads(call('ffprobe','-v','error','-show_streams','-of','json','out.mp4'))['streams']
 assert info[0]['width']==1920 and info[0]['height']==1080 and info[1]['codec_type']=='audio'
 assert (Path(tmp)/'check.jpg').stat().st_size>0
 for t,white in [('0.5',True),('1.5',False)]:
  y=sp.check_output(['ffmpeg','-v','error','-ss',t,'-i','out.mp4','-vf','crop=8:8:1200:500,format=gray','-frames:v','1','-f','rawvideo','-'],cwd=tmp)
  assert (y[0]>128)==white
print('PASS')
