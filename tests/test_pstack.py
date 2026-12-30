import json, pathlib, subprocess, sys, tempfile, time, unittest, tomllib, shutil, shlex
REPO=pathlib.Path(__file__).resolve().parents[1]
def run(*a,**kw):return subprocess.run(a,text=True,capture_output=True,**kw)
class Pstack(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name)
  run("git","init","-q",str(self.root))
  run("git","-C",str(self.root),"-c","user.email=test@example.invalid","-c","user.name=Test","commit","--allow-empty","-qm","initial")
  self.home=self.root/".codex/pstack"
 def tearDown(self):self.tmp.cleanup()
 def install(self,*args):return run(sys.executable,str(REPO/"install.py"),"--project",str(self.root),*args)
 def setup_installed(self):
  q=self.install("--apply");self.assertEqual(q.returncode,0,q.stderr)
 def hook(self,event,**data):
  hooks=json.loads((self.root/".codex/hooks.json").read_text())["hooks"]
  command=hooks[event][0]["hooks"][0]["command"]
  args=shlex.split(command)
  self.assertEqual(args[0],sys.executable)
  q=run(*args,input=json.dumps(data),cwd=self.root)
  self.assertEqual(q.returncode,0,q.stderr)
  return json.loads(q.stdout)
 def cli(self,*args):return run(sys.executable,str(self.home/"pstack.py"),*args)
 def state(self,**extra):
  branch=run("git","-C",str(self.root),"branch","--show-current").stdout.strip()
  d=dict(id="test",goal="fixture",scope="fixture",branch=branch,status="running",expires=time.time()+120,allow=["local-write","background"],max_iterations=4,iterations=0,retries=0,jobs={},events={});d.update(extra)
  (self.home/"state/task.json").write_text(json.dumps(d))
 def test_preview_idempotence(self):
  self.assertEqual(self.install().returncode,0);self.assertFalse((self.root/".codex").exists())
  self.setup_installed();self.assertEqual(json.loads(self.install().stdout)["changes"],[])
  c=tomllib.loads((self.root/".codex/config.toml").read_text());self.assertEqual(c["agents"]["max_concurrent_threads_per_session"],4)
  self.assertEqual(len(list((self.root/".codex/agents").glob("*.toml"))),2)
 def test_unchanged_manifest_is_not_rewritten(self):
  self.setup_installed()
  manifest=self.home/"install-manifest.json"
  before_stat=manifest.stat()
  before_bytes=manifest.read_bytes()
  result=self.install("--apply")
  self.assertEqual(result.returncode,0,result.stderr)
  report,_=json.JSONDecoder().raw_decode(result.stdout)
  self.assertEqual(report["changes"],[])
  self.assertEqual(manifest.read_bytes(),before_bytes)
  after_stat=manifest.stat()
  self.assertEqual((after_stat.st_ino,after_stat.st_mtime_ns),(before_stat.st_ino,before_stat.st_mtime_ns))
 def test_existing_config_preserved(self):
  p=self.root/".codex/config.toml";p.parent.mkdir();p.write_text('approval_policy = "on-request"\n')
  self.setup_installed();self.assertEqual(tomllib.loads(p.read_text())["approval_policy"],"on-request")
 def test_conflict_no_write(self):
  p=self.root/".codex/config.toml";p.parent.mkdir();s="[agents]\nmax_concurrent_threads_per_session=8\n";p.write_text(s)
  self.assertNotEqual(self.install("--apply").returncode,0);self.assertEqual(p.read_text(),s);self.assertFalse((self.root/".agents").exists())
 def test_drift(self):
  self.setup_installed();(self.root/".agents/skills/bro/SKILL.md").write_text("user change")
  self.assertNotEqual(self.install("--apply").returncode,0)
 def test_invalid_override(self):
  o=self.root/"override.toml";o.write_text("max_agents=9\n");self.assertNotEqual(self.install("--overrides",str(o),"--apply").returncode,0);self.assertFalse(self.home.exists())
 def test_hook_denies_external(self):
  self.setup_installed()
  for cmd in ["git push origin main","git reset --hard","gh pr merge 2","npm install abc","gh pr create"]:
   self.assertEqual(self.hook("PreToolUse",tool_name="Bash",tool_input={"command":cmd})["hookSpecificOutput"]["permissionDecision"],"deny")
  self.assertEqual(self.hook("PreToolUse",tool_name="Bash",tool_input={"command":"git status"}),{})
 def test_no_contract_stop(self):
  self.setup_installed();self.assertEqual(self.hook("Stop"),{});self.assertIn("additionalContext",self.hook("SessionStart")["hookSpecificOutput"])
 def test_verify_fingerprint_and_retry(self):
  self.setup_installed();self.state()
  self.assertEqual(self.hook("Stop")["decision"],"block")
  self.assertNotIn("decision",self.hook("Stop",stop_hook_active=True))
  self.assertEqual(self.cli("verify","--",sys.executable,"-c","pass").returncode,0)
  self.assertTrue(json.loads(self.cli("status").stdout)["evidence_current"])
  (self.root/"new.txt").write_text("changed")
  self.assertFalse(json.loads(self.cli("status").stdout)["evidence_current"])
 def test_dag_and_leases(self):
  self.setup_installed();self.state()
  self.assertNotEqual(self.cli("job-add","b","--goal","b","--depends","a").returncode,0)
  self.assertEqual(self.cli("job-add","a","--goal","a").returncode,0)
  self.assertEqual(self.cli("job-add","b","--goal","b","--depends","a").returncode,0)
  self.assertNotEqual(self.cli("job-claim","b","--owner","leaf").returncode,0)
  q=self.cli("job-claim","a","--owner","leaf");self.assertEqual(q.returncode,0,q.stderr);lease=json.loads(q.stdout)["lease"]
  self.assertNotEqual(self.cli("job-finish","a","--lease","wrong","--evidence","test").returncode,0)
  self.assertEqual(self.cli("job-finish","a","--lease",lease,"--evidence","test").returncode,0)
  self.assertEqual(self.cli("job-claim","b","--owner","leaf").returncode,0)
 def test_event_dedup_and_lock(self):
  o=self.root/"override.toml";o.write_text("automation_enabled=true\n");self.assertEqual(self.install("--overrides",str(o),"--apply").returncode,0)
  self.state();q=self.cli("event-claim","event1","--key","repo/issue/1");self.assertEqual(q.returncode,0,q.stderr);lease=json.loads(q.stdout)["lease"]
  self.assertNotEqual(self.cli("event-claim","event1","--key","repo/issue/1").returncode,0)
  self.assertNotEqual(self.cli("event-claim","event2","--key","repo/issue/1").returncode,0)
  self.assertEqual(self.cli("event-finish","event1","--lease",lease,"--result","draft").returncode,0)
  self.assertNotEqual(self.cli("event-claim","event1","--key","repo/issue/1").returncode,0)
 def test_no_self_contract(self):
  self.setup_installed();self.assertNotEqual(self.cli("begin","--goal","x","--scope","x","--confirm-human").returncode,0)
 def test_read_only_worktree(self):
  self.setup_installed();q=run(sys.executable,str(self.root/".agents/skills/poteto-mode/scripts/worktree-audit.py"),str(self.root));self.assertEqual(q.returncode,0,q.stderr);self.assertEqual(len(json.loads(q.stdout)),1)
 def test_plan(self):
  if not shutil.which("node"):self.skipTest("Node absent")
  checker=REPO/"skills/poteto-mode/scripts/check-plan.mjs";p=self.root/"plan.json";d=json.loads((REPO/"config/plan.example.json").read_text());p.write_text(json.dumps(d))
  self.assertEqual(run("node",str(checker),str(p)).returncode,0)
  d["phases"][0]["depends"]=["build"];p.write_text(json.dumps(d));self.assertNotEqual(run("node",str(checker),str(p)).returncode,0)
 def test_benny_manual_intake(self):
  self.setup_installed();f=self.home/"benny.py";self.assertNotEqual(run(sys.executable,str(f),"--description","bug").returncode,0)
  o=self.root/"override.toml";o.write_text("automation_enabled=true\n");self.assertEqual(self.install("--overrides",str(o),"--apply").returncode,0)
  q=run(sys.executable,str(f),"--description","bug");self.assertEqual(q.returncode,0,q.stderr);self.assertEqual(json.loads(q.stdout)["source"],"manual")
 def test_index(self):
  index=(REPO/"skills/poteto-mode/INDEX.md").read_text()
  self.assertNotIn("make-bot-ui",index);self.assertNotIn("autopilot-full",index)
  self.assertEqual(len(list((REPO/"skills").glob("*/SKILL.md"))),57)
  self.assertEqual(len(list((REPO/"skills/poteto-mode/playbooks").glob("*.md"))),22)
if __name__=="__main__":unittest.main()
