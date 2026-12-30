#!/usr/bin/env python3
"""Project-local bounded state and evidence. Does not dispatch agents or publish."""
import argparse, contextlib, datetime, fcntl, hashlib, json, os, pathlib, re, subprocess, sys, tempfile, time, tomllib, uuid
ROOT=pathlib.Path(__file__).resolve().parents[2] if pathlib.Path(__file__).resolve().parent.name=="pstack" else pathlib.Path.cwd()
HOME=ROOT/".codex/pstack"
STATE=HOME/"state"
def config():
 d=tomllib.loads((HOME/"defaults.toml").read_text())
 p=HOME/"pstack.toml"
 if p.exists(): d.update(tomllib.loads(p.read_text()))
 return d
def git(*args):
 return subprocess.run(["git","-C",str(ROOT),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,"GIT_OPTIONAL_LOCKS":"0"})
def revision():
 return git("rev-parse","HEAD").stdout.decode().strip() or "unborn"
def fingerprint():
 # Include tracked diff, index and untracked content, excluding private state.
 h=hashlib.sha256(revision().encode())
 for args in [("diff","--binary","HEAD"),("diff","--cached","--binary")]:
  q=git(*args);h.update(q.stdout);h.update(str(q.returncode).encode())
 q=git("ls-files","--others","--exclude-standard","-z")
 for n in sorted(q.stdout.split(b"\0")):
  if not n:continue
  name=os.fsdecode(n)
  if name.startswith(".codex/pstack/state/"):continue
  p=ROOT/name;h.update(n)
  if p.is_symlink():h.update(os.readlink(p).encode())
  elif p.is_file():
   with p.open("rb") as f:
    for c in iter(lambda:f.read(65536),b""):h.update(c)
 return h.hexdigest()
def atomic(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd,t=tempfile.mkstemp(dir=p.parent,prefix=".pending-")
 try:
  with os.fdopen(fd,"w") as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
  os.replace(t,p)
 finally:
  if os.path.exists(t):os.unlink(t)
@contextlib.contextmanager
def locked():
 STATE.mkdir(parents=True,exist_ok=True,mode=0o700)
 with (STATE/"lock").open("a") as f:
  fcntl.flock(f,fcntl.LOCK_EX)
  p=STATE/"task.json"
  d=json.loads(p.read_text()) if p.exists() else {}
  yield d
  atomic(p,d)
def live(d):return bool(d and d.get("status")=="running" and time.time()<d.get("expires",0))
def authorized(d,act):return live(d) and act in d.get("allow",[]) and d.get("branch")==git("branch","--show-current").stdout.decode().strip()
def valid_proof(d):
 return bool(d.get("evidence") and d["evidence"].get("exit")==0 and d["evidence"].get("fingerprint")==fingerprint())
def out(d):print(json.dumps(d,indent=2))
def check_id(s):
 if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",s):raise ValueError("Invalid id")
 return s
def command():
 p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
 a=sub.add_parser("begin",help="HUMAN only: issue scoped contract");a.add_argument("--goal",required=True);a.add_argument("--scope",required=True);a.add_argument("--minutes",type=int,default=60);a.add_argument("--iterations",type=int,default=10);a.add_argument("--allow",action="append",choices=["local-write","draft-pr","merge","background","install","schedule"],default=[]);a.add_argument("--pr",type=int);a.add_argument("--confirm-human",action="store_true")
 sub.add_parser("status");sub.add_parser("pause");sub.add_parser("finish");sub.add_parser("resume")
 a=sub.add_parser("verify");a.add_argument("command",nargs=argparse.REMAINDER)
 a=sub.add_parser("log");a.add_argument("phase");a.add_argument("decision");a.add_argument("why");a.add_argument("evidence");a.add_argument("result")
 a=sub.add_parser("job-add");a.add_argument("id",type=check_id);a.add_argument("--depends",action="append",default=[]);a.add_argument("--goal",required=True)
 a=sub.add_parser("job-claim");a.add_argument("id",type=check_id);a.add_argument("--owner",required=True);a.add_argument("--minutes",type=int,default=10)
 a=sub.add_parser("job-finish");a.add_argument("id",type=check_id);a.add_argument("--lease",required=True);a.add_argument("--evidence",required=True);a.add_argument("--failed",action="store_true")
 a=sub.add_parser("event-claim");a.add_argument("id",type=check_id);a.add_argument("--key",required=True);a.add_argument("--minutes",type=int,default=10)
 a=sub.add_parser("event-finish");a.add_argument("id",type=check_id);a.add_argument("--lease",required=True);a.add_argument("--result",required=True)
 x=p.parse_args()
 try:
  if x.cmd=="verify":
   cmd=x.command[1:] if x.command[:1]==["--"] else x.command
   if not cmd:raise ValueError("Provide command after --")
   with locked() as d:
    if not live(d):raise ValueError("Active contract required")
    if d.get("iterations",0)>=d.get("max_iterations",0):raise ValueError("Iteration budget exhausted")
    if "install" not in d["allow"] and any(v in ("install","add","update") for v in cmd) and cmd[0] in ("bun","npm","pip","pip3","uv"):raise ValueError("Dependency install requires human authorization")
    d["iterations"]+=1;tid=d["id"];remaining=max(1,int(d["expires"]-time.time()));before=fingerprint()
   try:r=subprocess.run(cmd,cwd=ROOT,timeout=remaining);code=r.returncode
   except subprocess.TimeoutExpired:code=124
   after=fingerprint()
   with locked() as d:
    if d.get("id")!=tid:raise ValueError("Contract changed during verification")
    d["evidence"]={"command":cmd[0],"exit":code if before==after else 125,"head":revision(),"fingerprint":after,"time":time.time()}
    out(d["evidence"])
   return 0 if code==0 and before==after else 1
  with locked() as d:
   if x.cmd=="begin":
    if not x.confirm_human or not sys.stdin.isatty():raise ValueError("Human must run from a terminal and confirm interactively")
    if not 1<=x.minutes<=1440 or not 1<=x.iterations<=1000:raise ValueError("Invalid budget")
    if "merge" in x.allow and (not x.pr or x.pr<1):raise ValueError("Merge requires a specific PR number")
    if live(d):raise ValueError("An active contract already exists; pause or finish first")
    if input(f"Authorize {x.allow} in {ROOT} for {x.minutes} min? Type YES: ")!="YES":raise ValueError("Not authorized")
    old_events=d.get("events",{});d.clear();d.update(id=uuid.uuid4().hex,goal=x.goal,scope=x.scope,branch=git("branch","--show-current").stdout.decode().strip(),head=revision(),status="running",allow=x.allow,pr=x.pr,expires=time.time()+60*x.minutes,max_iterations=x.iterations,iterations=0,retries=0,jobs={},events=old_events);out(d)
   elif x.cmd=="status":out({**d,"active":live(d),"evidence_current":valid_proof(d)})
   elif x.cmd=="pause":d["status"]="paused";out(d)
   elif x.cmd=="resume":
    if d.get("status")!="paused" or time.time()>=d.get("expires",0) or d.get("branch")!=git("branch","--show-current").stdout.decode().strip():raise ValueError("Cannot resume: expired, changed branch or not paused")
    d["status"]="running";d["restore_pending"]=True;out(d)
   elif x.cmd=="finish":
    if not live(d) or not valid_proof(d):raise ValueError("Cannot finish: no current passing proof or expired")
    d["status"]="verified";out(d)
   elif x.cmd=="log":
    entry={"time":time.time(),"phase":x.phase,"decision":x.decision,"why":x.why,"evidence":x.evidence,"result":x.result,"head":revision()}
    with (STATE/"decisions.jsonl").open("a") as f:f.write(json.dumps(entry)+"\n")
   elif x.cmd.startswith(("job-","event-")):
    if not live(d):raise ValueError("Active contract required")
    jobs=d.setdefault("jobs",{});events=d.setdefault("events",{})
    if x.cmd=="job-add":
     if x.id in jobs or any(k not in jobs for k in x.depends):raise ValueError("Duplicate or missing dependency; add in topological order")
     jobs[x.id]={"goal":x.goal,"depends":x.depends,"state":"pending"}
    elif x.cmd=="job-claim":
     j=jobs[x.id]
     if not 1<=x.minutes<=1440:raise ValueError("Invalid lease")
     running=sum(v["state"]=="running" and v.get("expires",0)>time.time() for v in jobs.values())
     if running>=min(4,config()["max_agents"]) or j["state"]=="done" or j["state"]=="running" and j["expires"]>time.time() or any(jobs[k]["state"]!="done" for k in j["depends"]):raise ValueError("Unavailable job")
     j.update(state="running",owner=x.owner,lease=uuid.uuid4().hex,expires=min(time.time()+x.minutes*60,d["expires"]));out(j)
    elif x.cmd=="job-finish":
     j=jobs[x.id]
     if j["state"]!="running" or j["lease"]!=x.lease or j["expires"]<=time.time():raise ValueError("Invalid lease")
     j.update(state="failed" if x.failed else "done",evidence=x.evidence,head=revision())
    elif x.cmd=="event-claim":
     if not config()["automation_enabled"] or not authorized(d,"background"):raise ValueError("Automation disabled or not authorized")
     if not 1<=x.minutes<=1440:raise ValueError("Invalid lease")
     old=events.get(x.id)
     if old and (old["state"]=="done" or old["expires"]>time.time()):raise ValueError("Duplicate event")
     if any(v["key"]==x.key and v["state"]=="running" and v["expires"]>time.time() for v in events.values()):raise ValueError("Task key locked")
     events[x.id]={"key":x.key,"state":"running","lease":uuid.uuid4().hex,"expires":min(time.time()+60*x.minutes,d["expires"])};out(events[x.id])
    else:
     e=events[x.id]
     if e["state"]!="running" or e["lease"]!=x.lease or e["expires"]<=time.time():raise ValueError("Invalid lease")
     e.update(state="done",result=x.result)
  return 0
 except (ValueError,KeyError,OSError) as e:print(str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(command())
