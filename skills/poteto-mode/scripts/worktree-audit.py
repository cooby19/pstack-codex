#!/usr/bin/env python3
import argparse,json,subprocess,os
def git(path,*args):
 return subprocess.run(["git","-C",path,*args],capture_output=True,text=True,env={**os.environ,"GIT_OPTIONAL_LOCKS":"0"})
p=argparse.ArgumentParser(description="Read-only local Git audit. Never fetch/delete.");p.add_argument("repo",nargs="?",default=".");p.add_argument("-b","--base",default="HEAD");a=p.parse_args()
x=git(a.repo,"worktree","list","--porcelain","-z")
if x.returncode:p.error(x.stderr.strip())
items=[]
for rec in x.stdout.split("\0\0"):
 f=dict(s.split(" ",1) if " " in s else (s,True) for s in rec.split("\0") if s)
 if "worktree" not in f:continue
 path=f["worktree"];st=git(path,"status","--porcelain","--untracked-files=all");m=git(a.repo,"merge-base","--is-ancestor",f.get("HEAD",""),a.base);u=git(path,"rev-list","--count","@{upstream}..HEAD")
 items.append(dict(path=path,head=f.get("HEAD"),branch=f.get("branch"),dirty=bool(st.stdout) if not st.returncode else None,merged=m.returncode==0 if m.returncode in (0,1) else None,unpushed=int(u.stdout) if not u.returncode else None,locked=bool(f.get("locked")),pr_state="unknown (offline)",cleanup="human review required"))
print(json.dumps(items,indent=2))
