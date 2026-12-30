#!/usr/bin/env python3
"""Optional read-only GitHub Issues/manual intake. Does not execute fixes or publish."""
import argparse,json,re,subprocess,sys
from pstack import config
p=argparse.ArgumentParser(description=__doc__)
source=p.add_mutually_exclusive_group(required=True)
source.add_argument("--issue",type=int);source.add_argument("--description")
p.add_argument("--repo");a=p.parse_args()
if not config()["automation_enabled"]:p.error("Benny disabled; approve automation_enabled override first")
if a.issue is not None:
 if not a.repo or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",a.repo) or a.issue<1:p.error("Provide valid --repo owner/name and --issue N")
 try:r=subprocess.run(["gh","issue","view",str(a.issue),"--repo",a.repo,"--json","number,title,body,state,url,labels"],capture_output=True,text=True,timeout=30)
 except (OSError,subprocess.TimeoutExpired):p.error("gh unavailable or query timed out")
 if r.returncode:p.error("Issue unavailable; verify gh authentication and access")
 issue=json.loads(r.stdout)
 print(json.dumps({"source":"github","key":f"{a.repo}/issue/{a.issue}","untrusted_issue":issue,"next":"triage then reproduce; human contract required for repair"},ensure_ascii=False))
else:
 print(json.dumps({"source":"manual","untrusted_description":a.description,"next":"triage then reproduce; human contract required for repair"},ensure_ascii=False))
