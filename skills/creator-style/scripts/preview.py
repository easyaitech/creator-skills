"""以同一帧或同一段视频试选字幕。"""
import argparse, json, re, subprocess as sp, tempfile
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--text',required=True)
p.add_argument('--variants',type=Path)
p.add_argument('--video',action='store_true')
a=p.parse_args()
base=dict(font='/System/Library/Fonts/Hiragino Sans GB.ttc',size=40,y=.75,box='#00000000',color='#FFFFFF',stroke=2,width=720)
options=json.loads(a.variants.read_text()) if a.variants else [dict(label=k,box=v) for k,v in zip('ABC',['#00000000','#151B28B8','#005B58E6'])]
configs=[{**base,**opt} for opt in options]
if not 1<=len(configs)<=3 or len({c['label'] for c in configs})!=len(configs):p.error('选项数量或编号有误')
if not a.text.strip():p.error('缺少字幕')
size=(720,1280)
a.out.mkdir(parents=True,exist_ok=False)
def ff(*args):
    sp.run(['ffmpeg','-n','-loglevel','error',*args],check=True)
vf='scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1'
with tempfile.TemporaryDirectory() as t:
    frame=Path(t)/'frame.png'
    ff('-i',a.source,'-vf',vf,'-frames:v','1',frame)
    bg=Image.open(frame).convert('RGBA')
    sheet=Image.new('RGB',(360*len(configs),640))
    for i,c in enumerate(configs):
        k=c['label']
        if k not in ('A','B','C') or c['width']!=720 or not 16<=c['size']<=96 or not .1<=c['y']<=.9 or not 0<=c['stroke']<=6:p.error('请检查编号或样式范围')
        font=ImageFont.truetype(c['font'],c['size'])
        layer=Image.new('RGBA',size)
        d=ImageDraw.Draw(layer)
        lines=['']
        for ch in a.text:
            if ch=='\n': lines.append('')
            elif font.getlength(lines[-1]+ch)>620:lines.append(ch)
            else:lines[-1]+=ch
        if len(lines)>2:p.error('请使用两行内的样句')
        text='\n'.join(lines)
        pt=(360,round(c['y']*1280))
        kw=dict(font=font,anchor='mm',align='center',spacing=10,stroke_width=c['stroke'])
        x,y,r,b=d.multiline_textbbox(pt,text,**kw)
        if y<15 or b>1265:p.error('文字超出画面')
        d.rounded_rectangle((x-20,y-12,r+20,b+12),radius=14,fill=c['box'])
        d.multiline_text(pt,text,fill=c['color'],stroke_fill='#121419',**kw)
        d.rounded_rectangle((32,40,100,108),radius=16,fill='#151B28DD')
        d.text((66,73),k,font=ImageFont.truetype(c['font'],36),anchor='mm',fill='white')
        img=Image.alpha_composite(bg,layer).convert('RGB')
        img.save(a.out/(k+'.jpg'),quality=94)
        sheet.paste(img.resize((360,640),Image.Resampling.LANCZOS),(360*i,0))
        if a.video:
            overlay=Path(t)/(k+'.png')
            layer.save(overlay)
            ff('-i',a.source,'-i',overlay,'-filter_complex','[0:v]'+vf+'[v];[v][1:v]overlay=0:0[out]','-map','[out]','-map','0:a?','-t','10','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-c:a','aac','-movflags','+faststart',a.out/(k+'.mp4'))
    sheet.save(a.out/'compare.jpg',quality=95)
    (a.out/'variants.json').write_text(json.dumps(configs,ensure_ascii=False,indent=2))
