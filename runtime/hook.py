#!/usr/bin/env python3
"""Local command hook. Defense-in-depth, not a security sandbox."""
import json,re,sys,time,shlex
from pstack import locked,config,live,authorized,valid_proof,git,revision
def context(e,s):return {"hookSpecificOutput":{"hookEventName":e,"additionalContext":s}}
def deny(s):return {"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":s}}
def action(command):
 # Recognizes direct shell tool invocations only; native permission system remains authoritative.
 if re.search(r'\bgit\s+(?:push\b|reset\s+--hard\b|clean\s+-\w*f|branch\s+-[dD]\b)|\brm\s+-\w*r\w*f|\b(?:DROP|TRUNCATE)\s+TABLE\b',command,re.I):
  if re.search(r'\bgit\s+push\b',command) and not re.search(r'--force|\s-f(?:\s|$)|--delete',command):return "draft-pr"
  return "forbidden"
 if re.search(r'\bgh\s+pr\s+merge\b',command):return "merge"
 if re.search(r'\bgh\s+pr\s+create\b',command):return "draft-pr" if re.search(r'--draft\b|(?:^|\s)-d(?:\s|$)',command) else "forbidden"
 if re.search(r'\b(?:bun|npm|pnpm|yarn|pip|pip3|uv)\s+(?:install|add)\b',command):return "install"
 return None
def handle(event,p):
 if event=="SessionStart":return context(event,"pstack enabled. Read $poteto-mode and INDEX.md when engineering work starts. Native permissions take precedence; only human issues publication/background contracts.")
 if event=="SubagentStart":return context(event,"Leaf role: read poteto-mode and INDEX in full, no child spawn; respect scoped permissions and return evidence.")
 if event=="PreToolUse":
  name=p.get("tool_name","");inp=p.get("tool_input",{});cmd=inp.get("command","") if isinstance(inp,dict) else ""
  if not isinstance(cmd,str):cmd=""
  if re.search(r'spawn_agent|create_subagent',name,re.I) and p.get("agent_id"):return deny("Nested delegation prohibited by pstack.")
  act=action(cmd)
  if re.search(r'(?:merge_pull_request|create_pull_request|push_files|delete_branch)',name,re.I):return deny("External repository writes require explicit scoped authorization through the approved delivery path.")
  if act=="forbidden":return deny("Destructive or non-draft action prohibited by pstack. Native permissions also apply.")
  if act:
   with locked() as d:
    if not authorized(d,act):return deny("No active human contract for "+act)
    if act=="merge":
     if any(c in cmd for c in (";","|","&","$","`","\n")):return deny("Compound merge command refused")
     m=re.search(r'\bgh\s+pr\s+merge\s+(\d+)\b',cmd)
     if not m or int(m.group(1))!=d.get("pr") or re.search(r"--admin|--repo|(?:^|\s)-R(?:\s|$)|--auto|--delete-branch",cmd) or not valid_proof(d):return deny("Merge requires authorized explicit PR and current proof")
    if act=="draft-pr":
     if re.search(r'\bgit\s+push\b',cmd):
      branch=d.get("branch","")
      if not branch or branch in ("main","master","develop") or not re.fullmatch(r"git push origin "+re.escape(branch),cmd.strip()):return deny("Only exact push of authorized non-protected branch to origin is supported")
     if re.search(r'\bgh\s+pr\s+create\b',cmd) and re.search(r'--repo\b|-R\b|--head\b',cmd):return deny("PR repo/head override not supported by scoped contract")
     c=config();base=next((b for b in ("origin/main","origin/master","main","master") if git("rev-parse","--verify",b).returncode==0),None)
     if not base:return deny("PR size cannot be verified without a local base") if c["pr_size_strict"] else context(event,"PR size unknown: no local base ref; verify before publish.")
     q=git("diff","--numstat",base);size=sum(int(i) for row in q.stdout.decode(errors="replace").splitlines() for i in row.split("\t")[:2] if i.isdigit())
     if size>c["pr_size_limit"]:
      msg=f"Changed lines {size} exceed advisory PR limit {c['pr_size_limit']}"
      return deny(msg) if c["pr_size_strict"] else context(event,msg)
  return {}
 if event in ("PostToolUse","PreCompact","PostCompact","SessionEnd","Interrupt","UserPromptSubmit","Stop","SubagentStop"):
  with locked() as d:
   if not d:return {}
   if event=="UserPromptSubmit":
    if d.get("restore_pending"):d["restore_pending"]=False;return context(event,"Resume checkpoint: recheck revision, authorization and evidence before proceeding.")
   elif event in ("PreCompact","SessionEnd","Interrupt"):
    d["checkpoint"]={"head":revision(),"event":event,"time":time.time()};d["restore_pending"]=True
   elif event=="PostCompact":d["restore_pending"]=True
   elif event=="PostToolUse":d["last_tool_time"]=time.time()
   elif event=="Stop" and live(d) and "local-write" in d.get("allow",[]) and not valid_proof(d):
    if d.get("retries",0)<config()["retry_limit"] and not p.get("stop_hook_active") and d.get("iterations",0)<d.get("max_iterations",0):
     d["retries"]=d.get("retries",0)+1;return {"decision":"block","reason":"Current contract lacks passing evidence. Run applicable verification within budget, or pause and report blocker."}
    return {"systemMessage":"No current verification evidence. Report not verified; retry budget exhausted or already continued."}
   elif event=="SubagentStop":return {"systemMessage":"Parent must inspect child evidence and scope before accepting result."}
 return {}
if __name__=="__main__":
 try: print(json.dumps(handle(sys.argv[1],json.load(sys.stdin))))
 except Exception as e: print(json.dumps({"systemMessage":"pstack hook could not verify state; rely on native permissions and report uncertainty."}));sys.exit(1)
