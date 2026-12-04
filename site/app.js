"use strict";
// Client-side synthetic simulator. No external API, persistence, authentication or MCP connection.
const $ = id => document.getElementById(id);
const state = {active:null, events:[], records:new Map(), prev:'GENESIS', pending:0};
const canonical = value => JSON.stringify(value);
const hash = async value => {
  const bytes=new TextEncoder().encode(value);
  const digest=await crypto.subtle.digest('SHA-256',bytes);
  return [...new Uint8Array(digest)].map(b=>b.toString(16).padStart(2,'0')).join('');
};
async function append(kind,id){
  const event={seq:state.events.length+1,kind,request_id:id,prev_hash:state.prev};
  event.hash=await hash(canonical(event));
  state.events.push(event);state.prev=event.hash;
}
async function verify(){let prev='GENESIS';for(const entry of state.events){
  const {hash:actual,...content}=entry;
  if(content.prev_hash!==prev || actual!==await hash(canonical(content)))return false;
  prev=actual;
}return true;}
function toast(msg){const el=$('toast');el.textContent=msg;el.hidden=false;}
function render(){const r=state.active;if(r){
  $('empty-request').hidden=true;$('request-detail').hidden=false;
  $('request-id').textContent='REQUEST ID: '+r.id;
  $('suggestion').textContent=r.suggestion;
  $('detail-pet').textContent=r.pet;$('detail-owner').textContent=r.owner;
  $('detail-state').textContent=r.state.replaceAll('_',' ');
  $('workflow-status').textContent=r.state.replaceAll('_',' ');
  $('action-buttons').hidden=r.state!=='pending_approval';
  $('pending-count').textContent=r.state==='pending_approval'?'1':'0';
  $('tool-result').hidden=!r.tool_result;
  if(r.tool_result)$('tool-result').textContent='BROWSER SIMULATION ONLY\n'+JSON.stringify(r.tool_result,null,2);
}
const list=$('audit-list');list.replaceChildren();
if(!state.events.length){let p=document.createElement('p');p.className='hint';p.textContent='No audit events yet.';list.append(p);}
for(const ev of [...state.events].reverse()){
 let row=document.createElement('div');row.className='audit-event';
 let a=document.createElement('span');a.className='seq';a.textContent='#'+ev.seq;
 let b=document.createElement('span');b.className='kind';b.textContent=ev.kind.replaceAll('_',' ');
 let c=document.createElement('code');c.textContent=ev.hash.slice(0,18)+'…';row.append(a,b,c);list.append(row);
}}
async function refresh(){render();const valid=await verify();$('integrity').textContent=valid?'Verified (in memory)':'Failed';$('integrity').style.color=valid?'#176a4d':'#b3403d';}
function clean(value,limit){const str=value.trim();if(!str || str.length>limit)throw new Error('Invalid input');return str;}
$('create-form').addEventListener('submit',async event=>{event.preventDefault();try{
 const owner=clean($('owner').value,80),pet=clean($('pet').value,80),observation=clean($('observation').value,500);
 const id=crypto.randomUUID();state.active={id,owner,pet,observation,state:'pending_approval',suggestion:`Review ${pet}'s observation. Consider monitoring appetite and arranging veterinary advice if signs persist or worsen. Proposed action: create a simulated observation reminder.`,tool_result:null};
 await append('request_created',id);await refresh();toast('Request created locally. Approval required before simulation.');
}catch(e){toast('Error: '+e.message)}});
$('approve').addEventListener('click',async()=>{let r=state.active;if(!r||r.state!=='pending_approval')return;
 r.state='completed';await append('approved',r.id);
 r.tool_result={tool:'mock_reminder',status:'simulated',external_effect:false,pet:r.pet};
 await append('mock_tool_executed',r.id);await refresh();toast('Simulation complete: no external action.');});
$('reject').addEventListener('click',async()=>{let r=state.active;if(!r||r.state!=='pending_approval')return;
 r.state='rejected';await append('rejected',r.id);await refresh();toast('Rejected: no tool execution.');});
$('verify').addEventListener('click',async()=>{await refresh();toast('In-memory audit verification finished.');});
$('health-status').textContent='Browser-only simulation · no external connections';
refresh();
