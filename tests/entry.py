import sys, json, subprocess, tempfile
from pathlib import Path
scripts=Path(__file__).resolve().parents[1]/'skills/creator-onboarding/scripts'
sys.path.insert(0,str(scripts))
from entry import stage, route, missing, BASIC
with tempfile.TemporaryDirectory() as tmp:
    def call(*args,patch={},reject=False):
        r=subprocess.run([sys.executable,'-B',scripts/'settings.py',*args],input=json.dumps(patch),cwd=tmp,text=True,capture_output=True)
        assert (r.returncode!=0)==reject, r.stderr
        if not reject:return json.loads(r.stdout)
    def save(fields):
        draft=call('propose',patch=fields)['提案']
        assert stage(tmp)=='待确认'
        call('commit',draft['编号'])
    for msg in ['你好','制作视频','你能做什么','跳过初始化','仅做本期','暂停设置','收到图片','直接制作','确认','']:
        assert route(tmp,msg).startswith('【创作者初始化·账号定位】')
    assert not list(Path(tmp).iterdir())
    save({'账号定位':'旅行'})
    assert stage(tmp)=='受众'
    call('review',reject=True)
    save({'受众':'独自旅行的人','禁忌':'不拍家人','出镜':'不出镜','选题':'公交','平台':['视频号'],'插图':False,'字幕':False})
    assert stage(tmp)=='旁白'
    a=call('review')
    assert not set(a['暂未设置']).intersection(['插图风格','字幕字体','字幕样式'])
    call('finish','错误编号',reject=True)
    save({'旁白':'聊天'})
    call('finish',a['编号'],reject=True)
    b=call('review')
    call('finish',b['编号'])
    assert stage(tmp)=='已完成'
    assert '初始化已完成' in route(tmp,'制作视频')
    save({'受众':None})
    assert stage(tmp)=='受众'
print('entry PASS')
