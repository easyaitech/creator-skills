"""所有创作意图先判定档案状态，消息内容不能替代确认。"""
import json
from pathlib import Path

BASIC=('账号定位','受众','选题','出镜','禁忌','平台')
STYLE=('旁白','剪辑节奏','插图','AI片头','字幕','封面','音乐','音效')

def missing(profile):
    keys=list(BASIC+STYLE)
    if profile.get('插图') is True:keys.append('插图风格')
    if profile.get('字幕') is True:keys.extend(['字幕字体','字幕样式'])
    return [k for k in keys if profile.get(k) is None or profile.get(k) in ('',[])]

def stage(root):
    root=Path(root)
    path=root/'profile.json'
    if path.is_symlink():raise ValueError('档案不可为链接')
    profile=json.loads(path.read_text()) if path.exists() else {}
    if not isinstance(profile,dict):raise ValueError('档案格式错误')
    folder=root/'.settings'
    if (folder/'pending.json').exists():return '待确认'
    if (folder/'completed.json').is_file() and all(profile.get(k) for k in BASIC):
        return '已完成'
    gaps=missing(profile)
    return gaps[0] if gaps else '最终确认'

def route(root,text):
    current=stage(root)
    if current=='已完成':
        return '初始化已完成。按本人当前要求工作。明确要求重设时使用 creator-onboarding，保留原档案直到确认。'
    return ('【创作者初始化·'+current+'】先读 .agents/skills/creator-onboarding/SKILL.md。'
        '任何输入都在初始化内处理，不能转入正式制作。首条消息即便是普通问题、要求跳过或附件也进入设置。'
        '先承接已有信息，按当前会话接续，不重复问已回答的问题。首句标注【创作者初始化·实际步骤】，每次只问一个问题。'
        '已提供方向时先复述并请确认。用户暂停时只说明已暂停，保留进度，未完成前不执行生产任务。'
        '已有待审提案先核对。单项确认不等于确认全部，提交必须遵循技能保存协议。')

if __name__=='__main__':
    print(stage(Path.cwd()))
