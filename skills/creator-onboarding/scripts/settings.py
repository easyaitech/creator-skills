"""以当前绑定工作区为根。提案和历史不写入共享技能目录。"""
import argparse, fcntl, json, os, re, secrets, tempfile
from pathlib import Path

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def read(p, default=None):
    require(not p.is_symlink(), '不读取链接文件')
    return json.loads(p.read_text()) if p.exists() else default

def write(p, value):
    with tempfile.NamedTemporaryFile(mode='w',dir=p.parent,delete=False) as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(f.name,p)

from entry import BASIC, missing, stage

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--episode')
    ap.add_argument('action',choices=['show','propose','commit','discard','restore','review','finish'])
    ap.add_argument('id',nargs='?')
    a=ap.parse_args()
    root=Path.cwd()
    require(not (root/'profile.template.json').exists(), '请切换到创作者工作区')
    ep=a.episode
    if ep is not None:
        require(re.fullmatch(r'[\w-]{1,80}',ep),'期号仅允许文字、数字、下划线和短横线')
    scope=root if ep is None else root/'内容'/ep
    folder=scope/'.settings'
    require(folder.resolve()==folder,'工作路径含链接')
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    with (folder/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        p=scope/('profile.json' if ep is None else 'episode.json')
        template=read(Path(__file__).resolve().parents[1]/'references/profile.template.json')
        current=read(p,{} if ep else template)
        draft=folder/'pending.json'
        pending=read(draft)
        result={'范围':str(p.relative_to(root))}
        if a.action in ('review','finish'):
            require(not ep and not pending,'请先处理当前长期提案')
            require(all(current.get(k) for k in BASIC),'基础档案尚未确认')
            review=folder/'review.json'
            if a.action=='review':
                data={'编号':secrets.token_hex(6),'档案':current,'暂未设置':missing(current)}
                write(review,data)
                result.update(data)
            else:
                data=read(review)
                require(data and data['编号']==a.id and data['档案']==current,'请重新核对档案')
                write(folder/'completed.json',{'确认编号':a.id})
                review.unlink()
                result.update(初始化='已完成')
        elif a.action=='show':
            if not ep:result.update(初始化=stage(root),最终核对=read(folder/'review.json'))
            result.update(已保存=current,提案=pending,历史=[f.stem for f in sorted(folder.glob('v*.json'))])
        elif a.action in ('commit','discard'):
            require(pending and a.id==pending['编号'],'无匹配提案')
            if a.action=='commit':
                require(current==pending['原值'],'档案已变，请重新提案')
                version='v%06d'%(1+max([int(f.stem[1:]) for f in folder.glob('v*.json')]+[0]))
                write(folder/(version+'.json'),current)
                write(p,pending['拟写'])
                if not ep:
                    (folder/'review.json').unlink(missing_ok=True)
                    if not all(pending['拟写'].get(k) for k in BASIC):
                        (folder/'completed.json').unlink(missing_ok=True)
                result.update(可恢复版本=version)
            draft.unlink()
        else:
            if a.action=='restore':
                require(re.fullmatch('v[0-9]+',a.id or ''),'版本号无效')
                new=read(folder/(a.id+'.json'))
                require(isinstance(new,dict),'找不到版本')
            else:
                import sys
                patch=json.load(sys.stdin)
                require(isinstance(patch,dict) and patch and patch.keys()<=template.keys(),'字段无效')
                new={**current,**patch}
                if ep:
                    new={k:v for k,v in new.items() if v is not None}
            for k,v in new.items():
                if v is None: continue
                if k in ['插图','字幕','AI片头']: ok=type(v) is bool
                elif k=='平台': ok=isinstance(v,list) and v and all(isinstance(i,str) and i.strip() for i in v)
                elif k=='字幕样式' and isinstance(v,dict):ok=bool(v)
                else:ok=isinstance(v,str) and v.strip()
                require(ok,'请检查字段 '+k)
            require(new!=current,'无变化')
            proposal={'编号':secrets.token_hex(6),'原值':current,'拟写':new}
            write(draft,proposal)
            result.update(提案=proposal)
        print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':
    main()
