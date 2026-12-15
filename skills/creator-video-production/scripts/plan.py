"""只读取明确传入的配置，输出待确认项和候选步骤，不实际执行。"""
import json
import sys
from pathlib import Path

def resolve(profile, episode=None):
    opts = {**profile, **(episode or {})}
    steps, pending = [], []
    for key, step in [('插图','准备插图'), ('AI片头','准备生成式片头'), ('字幕','制作字幕')]:
        v = opts.get(key)
        if v is None:
            pending.append(key)
        elif type(v) is not bool:
            raise ValueError(key+' 必须为 true、false 或 null')
        elif v:
            steps.append(step)
        else:
            for sub in {'插图':['插图风格'], '字幕':['字幕字体','字幕样式']}.get(key, []):
                opts.pop(sub,None)
    for key in ['剪辑节奏','音乐','音效','封面']:
        if opts.get(key) is None:
            pending.append(key)
    for key, parent in [('插图风格','插图'),('字幕字体','字幕'),('字幕样式','字幕')]:
        if opts.get(parent) and not opts.get(key):
            pending.append(key)
    return {'本期设置':opts,'候选步骤':steps,'待确认':pending}

if __name__ == '__main__':
    if len(sys.argv) not in (2,3):
        sys.exit('plan.py profile.json [episode.json]')
    print(json.dumps(resolve(*(json.loads(Path(p).read_text(encoding='utf-8')) for p in sys.argv[1:])),ensure_ascii=False,indent=2))
