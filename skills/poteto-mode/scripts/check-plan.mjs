#!/usr/bin/env node
// Codex adaptation: deterministic bounded plan DAG checks. Legacy upstream checker kept separately.
import fs from "node:fs";
function validate(p) {
 const errors=[];
 if(typeof p?.goal!=="string"||!p.goal.trim()) errors.push("goal required");
 if(!Number.isInteger(p?.max_agents)||p.max_agents<1||p.max_agents>4) errors.push("max_agents must be 1..4");
 if(!Number.isInteger(p?.minutes)||p.minutes<1||p.minutes>1440) errors.push("minutes must be 1..1440");
 if(!Array.isArray(p?.phases)||!p.phases.length) return [...errors,"phases required"];
 const map=new Map();
 for(const x of p.phases){
  if(typeof x?.id!=="string"||!x.id.trim()||map.has(x.id)){errors.push("duplicate or missing id");continue;}
  map.set(x.id,x);
  for(const k of ["goal","owner","evidence"]) if(typeof x[k]!=="string"||!x[k].trim())errors.push(x.id+": "+k+" required");
  if(!Array.isArray(x.depends)||x.depends.some(v=>typeof v!=="string")||new Set(x.depends).size!==x.depends.length)errors.push(x.id+": invalid dependencies");
 }
 const stack=new Set(),done=new Set();
 function visit(id){
  if(stack.has(id)){errors.push("dependency cycle at "+id);return;}
  if(done.has(id))return;
  if(!map.has(id)){errors.push("missing dependency "+id);return;}
  stack.add(id);const d=map.get(id).depends;
  if(Array.isArray(d))for(const k of d)if(typeof k==="string")visit(k);
  stack.delete(id);done.add(id);
 }
 for(const k of map.keys())visit(k);
 return errors;
}
if(process.argv.length!==3||process.argv[2]==="--help"){console.log("Usage: node check-plan.mjs plan.json (goal, max_agents, minutes, phases[{id,goal,owner,evidence,depends}])");process.exit(process.argv[2]==="--help"?0:2);}
try {const errors=validate(JSON.parse(fs.readFileSync(process.argv[2],"utf8")));console.log(JSON.stringify({valid:errors.length===0,errors}));process.exitCode=errors.length?1:0;}catch(e){console.error(e.message);process.exitCode=2;}
