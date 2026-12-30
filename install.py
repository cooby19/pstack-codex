#!/usr/bin/env python3
"""Project-scoped, preview-first pstack installer. Python >=3.11, macOS/Linux."""
import argparse, hashlib, json, os, pathlib, shutil, sys, tempfile, time, tomllib, shlex
SRC=pathlib.Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def atomic(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 fd,t=tempfile.mkstemp(prefix=".pstack-",dir=p.parent)
 try:
  with os.fdopen(fd,"wb") as f:f.write(b);f.flush();os.fsync(f.fileno())
  os.chmod(t,mode);os.replace(t,p)
 finally:
  if os.path.exists(t):os.unlink(t)
def js(s):return json.dumps(s,ensure_ascii=False)
def toml_text(d):
 return "\n".join(f"{k} = "+(js(v) if isinstance(v,str) else str(v).lower() if isinstance(v,bool) else str(v)) for k,v in d.items())+"\n"
def validate(d):
 defaults=tomllib.loads((SRC/"config/defaults.toml").read_text())
 extra={"model","worker_model","review_model","worker_effort","review_effort"}
 for k,v in d.items():
  if k not in defaults and k not in extra:raise ValueError("Unknown override: "+k)
  if k in defaults and type(v)!=type(defaults[k]):raise ValueError("Invalid type: "+k)
  if k in extra and (not isinstance(v,str) or not v.strip() or "\n" in v):raise ValueError("Invalid model/effort: "+k)
 effective=defaults|d
 if effective["schema_version"]!=1:raise ValueError("Unsupported schema version")
 if not 1<=effective["max_agents"]<=4 or not 0<=effective["retry_limit"]<=3 or effective["pr_size_limit"]<1:raise ValueError("Invalid safety/budget bounds")
 if effective["pr_policy"] not in ("manual","auto-draft"):raise ValueError("Unknown PR policy")
 for k in ("reasoning_effort","worker_effort","review_effort"):
  if k in effective and effective[k] not in ("low","medium","high","xhigh","max"):raise ValueError("Unknown reasoning effort")
 return effective
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--project",type=pathlib.Path,required=True);p.add_argument("--overrides",type=pathlib.Path);p.add_argument("--apply",action="store_true");a=p.parse_args()
 project=a.project.resolve()
 if not project.is_dir():raise ValueError("Project must exist")
 managed=project/".codex/pstack";manifest=managed/"install-manifest.json"
 # Reject symlinks and externally modified managed files.
 def target(rel):
  p=project/rel
  for v in [p,*p.parents]:
   if v==project:break
   if v.is_symlink():raise ValueError("Symlink target refused: "+str(v))
  return p
 target(".codex/pstack/install-manifest.json")
 manifest_before=manifest.read_bytes() if manifest.exists() else None
 old=json.loads(manifest_before) if manifest_before is not None else {}
 if old.get("schema_version",1)!=1:raise ValueError("Unknown install manifest version")
 for rel,h in old.get("files",{}).items():
  f=target(rel)
  if not f.is_file() or digest(f.read_bytes())!=h:raise ValueError("Managed file drift: "+rel+"; reconcile manually before updating")
 current=managed/"pstack.toml"
 overrides=tomllib.loads((a.overrides or current).read_text()) if (a.overrides or current).exists() else {}
 if a.overrides and not a.overrides.is_file():raise ValueError("Override file not found")
 e=validate(overrides)
 # Config/hook base: retain original bytes captured at first install. If the installed file has drifted refuse.
 config_path=".codex/config.toml";hooks_path=".codex/hooks.json"
 def base(rel):
  if old:return old["base"].get(rel,"")
  f=target(rel);return f.read_text() if f.exists() else ""
 cfg=base(config_path);hbase=base(hooks_path)
 parsed=tomllib.loads(cfg)
 # Avoid duplicate declarations, never override existing safety policy.
 if "agents" in parsed or "model_reasoning_effort" in parsed or ("model" in e and "model" in parsed):raise ValueError("Existing agents/model config conflicts; reconcile manually (no writes)")
 native='model_reasoning_effort = '+js(e["reasoning_effort"])+"\n"
 if "model" in e:native+='model = '+js(e["model"])+"\n"
 native+=cfg+"\n[agents]\nmax_concurrent_threads_per_session = "+str(e["max_agents"])+"\ndefault_subagent_reasoning_effort = "+js(e.get("worker_effort",e["reasoning_effort"]))+"\n"
 if "worker_model" in e:native+='default_subagent_model = '+js(e["worker_model"])+"\n"
 tomllib.loads(native)
 hooks=json.loads(hbase) if hbase else {"hooks":{}}
 if not isinstance(hooks.get("hooks"),dict):raise ValueError("Invalid hooks.json")
 if parsed.get("hooks"):raise ValueError("Inline hooks conflict: use hooks.json")
 python=shlex.quote(sys.executable)
 handler=shlex.quote(str(managed/"hook.py"))
 events=["SessionStart","UserPromptSubmit","PreToolUse","PostToolUse","Stop","SubagentStart","SubagentStop","PreCompact","PostCompact","SessionEnd","Interrupt"]
 for ev in events:
  group={"hooks":[{"type":"command","command":f"{python} {handler} {ev}","timeout":3 if ev in ("SessionEnd","Interrupt") else 15}]}
  hooks["hooks"].setdefault(ev,[]).append(group)
 files={config_path:native.encode(),hooks_path:(json.dumps(hooks,indent=2)+"\n").encode(),".codex/pstack/pstack.toml":toml_text(overrides or {"schema_version":1}).encode(),".codex/pstack/state/.gitignore":b"*\n!.gitignore\n"}
 for name in ("pstack.py","hook.py","benny.py"):files[".codex/pstack/"+name]=(SRC/"runtime"/name).read_bytes()
 files[".codex/pstack/defaults.toml"]=(SRC/"config/defaults.toml").read_bytes()
 for role in ("poteto-agent","comment-sicko"):
  contents=(SRC/"agents"/(role+".md")).read_text()
  contents+="\nFull entry: "+str(project/".agents/skills/poteto-mode/SKILL.md")
  t={"name":role,"description":"Pstack general leaf worker" if role=="poteto-agent" else "Read-only comment reviewer","developer_instructions":contents,"model_reasoning_effort":e.get("review_effort" if role=="comment-sicko" else "worker_effort",e["reasoning_effort"])}
  model=e.get("review_model" if role=="comment-sicko" else "worker_model")
  if model:t["model"]=model
  data=toml_text(t)
  if role=="comment-sicko":data+="\n[features]\nrequest_permissions_tool = false\napps = false\nplugins = false\n"
  tomllib.loads(data);files[".codex/agents/"+role+".toml"]=data.encode()
 for f in sorted((SRC/"skills").rglob("*")):
  if f.is_file() and not any(x in f.parts for x in ("node_modules","__pycache__")):files[".agents/skills/"+f.relative_to(SRC/"skills").as_posix()]=f.read_bytes()
 for f in sorted((SRC/"automations").rglob("*")):
  if f.is_file():files[".codex/pstack/"+f.relative_to(SRC).as_posix()]=f.read_bytes()
 # Minimal automatically loaded route only via SessionStart; static route fallback if hooks not trusted.
 for rel,b in files.items():
  f=target(rel)
  if f.exists() and rel not in old.get("files",{}) and rel not in (config_path,hooks_path) and f.read_bytes()!=b:raise ValueError("Existing file conflicts: "+rel)
 stale=set(old.get("files",{}))-set(files)
 if stale:raise ValueError("Removal requires manual reconciliation: "+str(sorted(stale)))
 diff=[rel for rel,b in files.items() if not target(rel).exists() or target(rel).read_bytes()!=b]
 print(json.dumps({"project":str(project),"mode":"apply" if a.apply else "preview","changes":diff,"effective_policy":e,"native_config":native,"hook_events":events},indent=2))
 if not a.apply:return
 # backup all changed existing files, rollback this invocation on errors
 backup=managed/"backups"/str(time.time_ns());done=[]
 try:
  for rel in diff:
   f=target(rel);before=f.read_bytes() if f.exists() else None
   if before is not None:atomic(backup/rel,before)
   done.append((f,before));mode=0o755 if f.name in ("watch-pr","statechart") or f.suffix==".sh" else 0o644
   atomic(f,files[rel],mode)
  manifest_after=json.dumps({"schema_version":1,"upstream":"4dd1d05818d19792e7cd6e818f1667f95f7e1dbe","base":{config_path:cfg,hooks_path:hbase},"files":{k:digest(v) for k,v in files.items()}},indent=2).encode()
  if diff or manifest_before!=manifest_after:
   atomic(manifest,manifest_after)
 except BaseException:
  for f,b in reversed(done):
   if b is None:f.unlink(missing_ok=True)
   else:atomic(f,b)
  raise
 print("Installed. Trust project and review /hooks manually. No dependencies installed.")
if __name__=="__main__":
 try:main()
 except (ValueError,OSError,KeyError) as e: print("ERROR:",e,file=sys.stderr);sys.exit(2)
