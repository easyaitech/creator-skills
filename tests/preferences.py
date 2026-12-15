import json,sys,subprocess,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cli=root/'skills/creator-onboarding/scripts/settings.py'
assert json.loads((cli.parents[1]/'references/profile.template.json').read_text())==json.loads((root/'profile.template.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
 def call(*args,data=None,fail=False):
  r=subprocess.run([sys.executable,cli,*args],input=json.dumps(data),text=True,capture_output=True,cwd=tmp)
  assert bool(r.returncode)==fail,(args,r.stderr)
  if not fail:return json.loads(r.stdout)
 def propose(data,*scope):
  return call(*scope,'propose',data=data)['提案']['编号']
 ep=['--episode','01']
 old=propose({'插图':False})
 assert not (Path(tmp)/'profile.json').exists()
 rev=propose({'插图':True,'旁白':'纪实'})
 call('commit',old,fail=True)
 call('commit',rev)
 call('commit',rev,fail=True)
 call(*ep,'commit',propose({'插图':False},*ep))
 assert not call(*ep,'show')['已保存']['插图'] and call('show')['已保存']['插图']
 call(*ep,'commit',propose({'插图':None},*ep))
 assert '插图' not in call(*ep,'show')['已保存']
 call('commit',propose({'旁白':'温柔'}))
 back=call('restore','v000002')['提案']['编号']
 assert call('show')['已保存']['旁白']=='温柔'
 call('commit',back)
 assert call('show')['已保存']['旁白']=='纪实'
 call('propose',data={'插图':'否'},fail=True)
 call('--episode','../other','show',fail=True)
 call('discard',propose({'选题':'日常'}))
 assert not call('show')['提案']
print('preferences PASS')
