#!/usr/bin/env node
// Supplementary analysis of published model outputs. No source text or case-level output.
"use strict";
const fs=require("node:fs");
const path=require("node:path");
function valid(a) {
  return Array.isArray(a) && a.length===4 && a.every(Number.isSafeInteger) && a[0]>=0 && a[2]>=0 && a[1]>0 && a[3]>0 && a[0]<=a[1] && a[2]<=a[3];
}

function goldCounts(row) {
  const keys=["intervention_events","intervention_group_size","comparator_events","comparator_group_size"];
  const a=keys.map(k=>row[k]);
  return row.is_data_complete==="TRUE"&&valid(a)?a:null;
}

function parseOutput(value) {
  if(typeof value!=="string") return null;
  let text=value.trim();
  const fence=/^```(?:yaml|yml)?[ \t]*\r?\n([\s\S]*?)\r?\n```$/i.exec(text);
  if(fence) text=fence[1];
  const groups={}; let arm=null;
  for(const line of text.split(/\r?\n/)){
    if(!line.trim()) continue;
    const section=/^(intervention|comparator):\s*$/.exec(line);
    if(section){arm=section[1];if(groups[arm])return null;groups[arm]={};continue;}
    const field=/^[ \t]+(events|group_size):[ \t]*(0|[1-9]\d*)[ \t]*$/.exec(line);
    if(!field||!arm||Object.prototype.hasOwnProperty.call(groups[arm],field[1]))return null;
    groups[arm][field[1]]=Number(field[2]);
  }
  const a=[groups.intervention?.events,groups.intervention?.group_size,groups.comparator?.events,groups.comparator?.group_size];
  return valid(a)?a:null;
}

function equal(a,b){return a!==null&&b!==null&&a.every((x,i)=>x===b[i]);}

function evaluate(gold,outputs) {
  const rows=gold.filter(r=>r.split==="TEST"&&r.outcome_type==="binary");
  const ids=new Set(rows.map(r=>r.id));
  if(ids.size!==rows.length) throw Error("duplicate gold ID");
  const tables={};
  for(const [model,list] of Object.entries(outputs)){
    const byId=new Map();
    for(const r of list){
      if(!ids.has(r.id)||byId.has(r.id))throw Error("unknown/duplicate archived output ID");
      const source=rows.find(s=>s.id===r.id);
      for(const key of ["pmcid","outcome","intervention","comparator","split","outcome_type"]){
        if(r[key]!==source[key])throw Error("context mismatch "+key);
      }
      byId.set(r.id,parseOutput(r.output));
    }
    if(byId.size!==rows.length)throw Error("incomplete archived outputs");
    tables[model]=byId;
  }
  const complete=rows.filter(r=>goldCounts(r)!==null);
  const unknown=rows.filter(r=>goldCounts(r)===null);
  const stats=(get)=>{
    let accepted=0,correct=0,unknownAccepted=0;
    const wrongClusters=new Set(),acceptedClusters=new Set();
    for(const r of complete){
      const prediction=get(r.id);
      if(prediction===null)continue;
      accepted++;acceptedClusters.add(r.pmcid);
      if(equal(prediction,goldCounts(r)))correct++;
      else wrongClusters.add(r.pmcid);
    }
    for(const r of unknown)if(get(r.id)!==null)unknownAccepted++;
    return {accepted,correct,wrong:accepted-correct,abstained:complete.length-accepted,unknownAccepted,acceptedClusters:acceptedClusters.size,wrongClusters:wrongClusters.size};
  };
  const singles={};
  for(const model of Object.keys(tables))singles[model]=stats(id=>tables[model].get(id));
  const pairs={};
  for(const [a,b] of [["gpt4","mistral7B"],["gpt4","gpt35"]]){
    if(!tables[a]||!tables[b])continue;
    pairs[a+"+"+b]=stats(id=>{const x=tables[a].get(id),y=tables[b].get(id);return equal(x,y)?x:null;});
  }
  return {allBinaryTest:rows.length,completeGold:complete.length,incompleteGold:unknown.length,uniqueCompleteTrials:new Set(complete.map(r=>r.pmcid)).size,singles,pairs};
}

const assert=(ok,msg)=>{if(!ok)throw Error("self-test failed: "+msg)};

function selfTest(){
  const p="intervention:\n  events: 2\n  group_size: 10\ncomparator:\n  events: 0\n  group_size: 9";
  assert(equal(parseOutput(p),[2,10,0,9]),"plain");
  assert(equal(parseOutput("```yaml\n"+p+"\n```"),[2,10,0,9]),"fenced");
  assert(parseOutput(p+"\n  events: 0")===null,"duplicate");
  assert(parseOutput(p.replace("events: 2","events: x"))===null,"unknown");
  assert(parseOutput(p.replace("events: 2","events: 12"))===null,"invalid count");
  assert(parseOutput(p+"\nexplanation")===null,"extra text");
  const gold=[{id:1,pmcid:"synthetic",outcome:"synthetic",intervention:"A",comparator:"B",split:"TEST",outcome_type:"binary",intervention_events:3,intervention_group_size:10,comparator_events:0,comparator_group_size:9,is_data_complete:"TRUE"}];
  const archived=[{...gold[0],output:p}];
  const r=evaluate(gold,{gpt4:archived,mistral7B:archived});
  assert(r.pairs["gpt4+mistral7B"].wrong===1,"same wrong prediction");
  let failed=false;try{evaluate(gold,{gpt4:[{...archived[0],outcome:"changed"}]})}catch(e){failed=true}
  assert(failed,"context binding");
}

if(require.main===module){
  selfTest();
  if(process.argv[2]==="--self-test"){console.log("8 parser and scoring assertions passed");}
  else{
    if(process.argv.length!==3)throw Error("Usage: node scripts/evaluate_archived_binary.cjs /path/to/pinned/upstream-checkout");
    const root=process.argv[2];
    const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),"utf8"));
    const gold=read("evaluation/data/annotated_rct_dataset.json");
    const models=["gpt4","mistral7B","gpt35"];
    const outputs=Object.fromEntries(models.map(m=>[m,read("evaluation/outputs/binary_outcomes/"+m+"_binary_outcomes_test_output.json")]));
    console.log(JSON.stringify(evaluate(gold,outputs),null,2));
  }
}
module.exports={valid,goldCounts,parseOutput,equal,evaluate,selfTest};
