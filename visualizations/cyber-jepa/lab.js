const {ids,runs}=recorded;
let tick=5,mode=0,focusId=0,h=5,showTruth=false,speed=1,playing=false,timer=0;
const pct=x=>x===null?'—':(x*100).toFixed(x<.01?2:1)+'%';
const at=t=>runs[mode].frames[t-1], get=(t=tick,i=focusId)=>at(t).hosts[ids[i]];
const requested=(i)=>at(5).requests.includes(ids[i]), cleared=i=>at(9).clears.includes(ids[i]);
const events=[[1,'Start'],[5,'Request'],[9,'Execute'],[19,'Spread'],[29,'End']];
const title=(n,t)=>`<h3><b>${n}</b>${t}</h3>`;
const click=(id,fn)=>$(id).onclick=fn;
const sigmoid=x=>Math.tanh(x/1.9);
function matrix(v,label){
 return `<div class="mat" role="img" aria-label="${label}, 64 model values">${v.map((x,i)=>{
 const rgb=x<0?[36,93,232]:[131,51,212],alpha=Math.abs(sigmoid(x))*.96+.05;
 return `<i title="Coordinate ${i+1} · ${x.toFixed(3)}" style="background:rgb(${rgb.map((c,j)=>Math.round([228,236,251][j]*(1-alpha)+alpha*c)).join(',')})"></i>`
 }).join('')}</div>`
}
function pair(cur,pred,left,right){
 return `<div class="vectors"><div class="vec"><div class="vLabel">${left}</div>${matrix(cur,left)}</div><span class="arrow">${icon('arrow')}</span><div class="vec"><div class="vLabel">${right}</div>${matrix(pred,right)}</div></div>`
}
function signals(){
 return ['Process','Connection'].map((lab,j)=>`<span>${lab}</span>`+repeat(8,i=>{
 const t=tick-7+i,active=t>0&&get(t).channels[j];
 return `<i class="${t<=0?'pad':active?'on':''} ${i===7?'current':''}" title="${t<=0?'Padding':'Tick '+t+' · '+lab+' event '+(active?'present':'absent')}"></i>`
 })).join('')
}
function status(i){
 if(showTruth&&at(tick).after.includes(ids[i]))return 'red';
 if(tick>=5&&tick<=8&&requested(i))return 'amber';
 if(showTruth&&tick>=9&&cleared(i)&&!at(tick).after.includes(ids[i]))return 'green';
 return 'idle'
}
function decision(){
 let i=focusId,chosen=requested(i),cur=get(5),text,tag,style='cool',ic='clock';
 if(tick<5){tag='Warm-up';text='<p>The defenders collect four observations before they can issue a request.</p>'}
 else if(tick===5){
 tag=chosen?'Restore':'No request';ic=chosen?'restore':'clock';style=chosen?'':'cool';
 text=`<div class="statline"><div>Act in zone<strong>${pct(cur.g)}</strong><div class="meter"><i style="width:${cur.g*100}%"></i></div></div><div>Host if acting<strong>${pct(cur.q)}</strong><div class="meter purple"><i style="width:${cur.q*100}%"></i></div></div></div>
 <p>${mode?'The policy chose the highest-weight host.':'The policy sampled from its action probabilities.'} <button class="link" data-do="rule">Why?</button></p>`
 }else if(tick<9&&chosen){
 tag='Restoring';style='';text=`<div class="five">${repeat(5,k=>`<i class="${k<=tick-5?'filled':''}"></i>`)}</div><p>Tick ${tick-4} of 5. This defender is busy until the end of tick 9.</p>`
 }else{
 tag=chosen&&tick===9?'Executed':'Budget spent';ic=chosen&&tick===9?'restore':'clock';
 text=`<p>${chosen?'This host received a Restore at tick 9.':'This host was not selected.'} All three team requests were committed at tick 5.</p><button class="link" data-do="decision">Review the decision →</button>`;
 if(tick<9)text='<p>Other hosts received all three team requests. No further interventions are available.</p>'
 }
 return `<div class="split">${title(3,'Choose an action')}<span class="tag ${style}">${icon(ic)}${tag}</span></div>${text}`
}
function story(){
 const count=at(tick).after.length;
 if(tick<5)return ['pulse','Observe before acting',tick<3?'The defender receives a partial view of each computer. Watch for process and connection events.':'Two more hosts become compromised at tick 3. Reveal compromise to see what the defender cannot.','Jump to decision','decision'];
 if(tick===5)return ['restore','Three requests, five ticks to finish',mode?'The greedy policy picks the public server and both restricted servers. Play to see the outcome.':'The team picks Office PC 01 and two servers. Press play to follow the five-tick Restore.','See execution','execute'];
 if(tick<9)return ['clock','Restoration in progress · '+(tick-4)+' of 5','The selected defenders are occupied. Even a correct request takes time to clear a compromise.','See execution','execute'];
 if(tick===9)return ['restore',mode?'Three executions, no clearances':'One compromise cleared',mode?'All three servers were clean at execution. The compromised office workstation was missed.':'Office PC 01 is clean after Restore. Both servers were already clean, so two requests cleared nothing.','Compare runs','compare'];
 if(tick<29)return ['pulse','The team has spent its budget',`${count} hosts are compromised across the full network after tick ${tick}. The inspector can still calculate forecasts, but the policy cannot act again.`,'Skip to end','end'];
 return ['layers','Episode complete · '+runs[mode].summary.dwell+' compromised host-steps','One infected host for one tick counts as one host-step. Compare the two ways of using this same trained policy.','Compare runs','compare']
}
function render(){
 const i=focusId,f=get(),k=[0,4,5,10].indexOf(h),a=story(),t=tick;
 $('sampled').classList.toggle('active',!mode);$('greedy').classList.toggle('active',!!mode);
 $('truth').setAttribute('aria-pressed',showTruth);
 const states=names.map((_,i)=>status(i)),stamp=states.join()+i;
 if($('map').dataset.stamp!==stamp){
   $('map').innerHTML=mapArt(states,i);
   $('map').dataset.stamp=stamp;
 }
 $('hostIcon').innerHTML=icon(server(i)?'server':'pc');$('hostName').textContent=names[i];
 $('observe').innerHTML=`<div class="split">${title(1,'Read recent activity')}<span class="small">8 frames</span></div><div class="signal">${signals()}</div><p>${showTruth?(at(t).after.includes(ids[i])?'Simulator only · Compromised after this tick.':'Simulator only · Clean after this tick.'):t<8?'Stripes fill missing history. Blue marks an event.':'Two of 34 input signals. Blue marks an event.'}</p>`;
 document.querySelectorAll('[data-h]').forEach(b=>b.classList.toggle('active',+b.dataset.h===h));
 $('latent').innerHTML=pair(f.z[0],f.z[k],'Current state','+'+h+' ticks · Wait')+`<p>${t===5?'Each grid holds 64 numbers. The forecast assumes no new Restore.':'Offline view · The model predicts from this history under a Wait plan.'} <button class="link" data-do="detail">Inspect →</button></p>`;
 $('decide').innerHTML=decision();
 $('pos').textContent=String(t).padStart(2,'0');$('timeline').value=t;
 const pct=(t-1)/28*100;
 $('rail').style.background=`linear-gradient(to right,#2958ef ${pct}%,#dfe7f5 ${pct}%)`;
 $('milestones').innerHTML=events.map(([n,l])=>`<button data-t="${n}" style="left:${(n-1)/28*100}%" class="${t===n?'on':''}">${l}</button>`).join('');
 $('prev').disabled=t===1;$('next').disabled=t===29;
 $('narrate').innerHTML=`<span class="nrIcon">${icon(a[0])}</span><div><strong>${a[1]}</strong><p>${a[2]}</p></div><button class="link" data-do="${a[4]}">${a[3]} ${icon('arrow')}</button>`;
}
function transport(){
 $('play').innerHTML=icon(playing?'pause':'play');$('play').setAttribute('aria-label',playing?'Pause replay':'Play replay');$('play').title=playing?'Pause':'Play';
 $('speed').textContent=speed+'×';clearTimeout(timer);
 if(playing)timer=setTimeout(()=>{tick++;if(tick>=29)playing=false;render();transport()},(tick===5||tick===9?2850:tick>9?850:1500)/speed)
}
function stop(){playing=false;transport()}
function jump(t){stop();tick=Math.max(1,Math.min(t,29));render()}
function changeMode(m){mode=m;stop();render()}
function toggle(){if(tick===29)jump(1);playing=!playing;transport()}
function modal(text){stop();$('body').innerHTML=text;if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0}
function compare(){
 const line=(idx,col)=>`<polyline points="${runs[idx].frames.map((f,i)=>(30+i*17)+','+(165-f.after.length*14)).join(' ')}" stroke="${col}" fill="none" stroke-width="3" stroke-linejoin="round"/>`;
 modal(`<h2>Same network, different decisions</h2>
 <p>At tick 5, both runs chose servers A and B. Sampling also chose Office PC 01. Greedy selection used the last request on the public server.</p>
 <b>Compromised hosts across the entire network</b>
 <svg class="chart" viewBox="0 0 540 196" font-family="Segoe UI,Arial" font-size="12" fill="#577092">${[0,5,10].map(n=>`<path d="M30 ${165-n*14}H510" stroke="#d4deee"/><text x="5" y="${169-n*14}">${n}</text>`).join('')}<path d="M166 15V165" stroke="#8597b4" stroke-dasharray="4 4"/><text x="173" y="18">Restore executes</text>${line(1,'#8861d8')+line(0,'#2659ef')}${[1,5,9,15,22,29].map(n=>`<text x="${30+(n-1)*17}" y="186" text-anchor="middle">${n}</text>`).join('')}<text x="538" text-anchor="end" y="186">tick</text></svg>
 <table class="table"><tr><th>Rule</th><th>Requests</th><th>Cleared</th><th>Host-steps</th></tr><tr><th style="color:#2659ef">Sampled</th><td>3</td><td>1</td><td>123</td></tr><tr><th style="color:#8861d8">Greedy</th><td>3</td><td>0</td><td>167</td></tr></table>
 <div class="note">One compromised computer for five ticks adds five host-steps. Lower is better. This example was selected to show a clearance. One pair of runs cannot establish which rule performs better in general.</div>
 <h3>Try the other rule</h3><p>Watch which computer receives the third request and check the hidden state at execution.</p><button class="primary" data-do="swap">Replay ${mode?'sampled':'greedy'} decisions →</button>`)
}
function rules(){
 const f=get(5),g=f.g,q=f.q;
 modal(`<h2>How the policy makes a choice</h2><p>At tick 5, the defender uses a policy trained with proximal policy optimization (PPO). It learns from the number of compromised computers after each simulator tick. During the run, those hidden labels stay out of the model inputs.</p>
 <div class="note"><b>${names[focusId]} · Defender ${f.agent}</b><br>Probability of taking action in this defender’s area: <b>${pct(g)}</b><br>Chance of picking this host if acting: <b>${pct(q)}</b> among ${f.count} candidates.<br>Joint probability of restoring this host: <b>${pct(g*q)}</b>.</div>
 <h3>Sampled</h3><p>The model assigns a probability to Wait and to each eligible host. One action is drawn from that distribution. A lower-weight host can be selected.</p><h3>Greedy</h3><p>The defender first checks whether acting has more than a 50% chance. If it does, it selects the highest-weight eligible host. Ties follow the recorded candidate order.</p><p>Action probabilities describe the policy’s choices. They do not estimate the probability of compromise.</p><button data-do="compare" class="primary">Compare both outcomes →</button>`)
}
function detail(){
 const f=get(),p=f.z[[0,4,5,10].indexOf(h)],other=tick+h<=29?get(tick+h).target:null;
 let cosine=null;
 if(other)cosine=p.reduce((a,v,i)=>a+v*other[i],0)/Math.hypot(...p)/Math.hypot(...other);
 modal(`<h2>${names[focusId]} · Tick ${tick}</h2>
 <p>A latent is a compact list of numbers learned from the host’s activity. The encoder reads up to eight frames of 34 features and summarizes them in 64 coordinates.</p>
 <div class="bigmat">${pair(f.z[0],p,'Current latent','Wait forecast · +'+h)}</div>
 <p class="fine"><b style="color:#245de8">Blue = negative</b> · <b style="color:#813bd3">Violet = positive</b> · Pale = near zero. Each square is one coordinate. No square has a fixed meaning like “malware.” Hover to read the values.</p>
 <h3>How close was this forecast?</h3>
 ${other?`<div class="bigmat">${pair(p,other,'Prediction','Later target · tick '+(tick+h))}</div><div class="note"><b>Cosine similarity: ${cosine.toFixed(3)}</b> on a scale from −1 to 1. A value near 1 means the vectors point in similar directions. The target encoder reads the later recorded history. It was hidden at decision time.</div><p>The forecast assumes Wait. The recorded run may include interventions, so any gap can reflect both model error and different actions. A close match alone cannot tell us which host to restore.</p>`:'<p>The episode ends before this target is available. Move the timeline earlier to compare the prediction with a later observation.</p>'}
 <p class="fine">${tick===5?'All three forecasts were available to the policy. The horizon switch only selects which one you see.':'These embeddings were calculated offline for teaching. No new policy choice was made here. An all-Wait plan also leaves out any pending Restore.'}</p>`)
}
function notes(){
 modal(`<h2>What you’re looking at</h2><p>This is an offline replay of two CybORG CAGE 4 simulations. All actions, probabilities, observations and latent values come from the research code. The computer positions, wiring, central shield and moving pulses are schematic. They show the flow of information.</p>
 <h3>Where the data came from</h3><p>Development seed 81006 · finite-state scenario · 29 transitions · encoder fit 17 · factorized PPO fit 17 at update 250 · sampled action seed 67005. The two runs use the same weights. This example was chosen because it contains a rare successful clearance.</p>
 <h3>What the model sees</h3><p>Defenders observe activity and restoration history, with time and resource limits. The map shows seven selected machines under three of five defenders. “Reveal compromise” overlays the simulator’s state after a tick. The input grids use observations before that tick. The policy never receives the overlay.</p>
 <h3>Where the evidence stops</h3><p>At tick 5 the policy used the current state and all three forecasts. Other grids are offline calculations from the recorded history. Values are rounded to three decimals. Switching horizons changes the display only. The demo gives no evidence of real-world containment or a general benefit from forecasts.</p>
 <h3>Research sources</h3><p class="fine">Original manuscript: Cyber-JEPA: Latent Predictive Representations for Intervention-Aware Autonomous Cyber Defense, sections III–IV.<br>Follow-up: JNSM/main.tex · experiments/host_recovery/dec15/REPORT.md · r6_r8/r6_u250 · scripts/host_recovery/export_jepa_replay.py.</p><button class="primary" data-do="inside">Explore the architecture →</button>`)
}
