function challenge(){
 const pc=get(5,0);
 modal(`<h2>Can you pick the right computer?</h2>
 <p>It’s tick 5. Your team can restore three computers. Two defenders have chosen servers A and B. You have one request left. A Restore takes five ticks, and a clean computer can be taken offline needlessly.</p>
 <div class="note"><b>First, read the model.</b> One tick is one step in the simulation. The encoder turns Office PC 01’s recent history into 64 numbers. The predictor estimates how those numbers will look five ticks later if the defender waits.</div>
 <div class="bigmat">${pair(pc.z[0],pc.z[2],'Office PC 01 · now','If we wait · +5 ticks')}</div>
 <p>Each square is a learned number. The policy reads the whole pattern. You cannot identify an infection just by looking for a dark square.</p>
 <button class="primary" data-do="pick">Choose a host →</button>`)
}
function pick(){
 modal(`<h2>Where would you use the last Restore?</h2><p>These are two of the 35 computers available to this defender. The bars show how often the policy would choose each one if it decides to act. A higher bar does not mean the machine is more likely to be infected.</p>
 <div class="choices">${[0,2].map(i=>`<div class="choice"><svg viewBox="-80 -83 160 115"><use href="#${server(i)?'rack':'desk'}"/></svg><b>${names[i]}</b><div class="small">Host choice weight</div><strong>${pct(get(5,i).q)}</strong><div class="meter"><i style="width:${get(5,i).q*100}%"></i></div><button class="primary" data-do="${i?'chooseServer':'choosePC'}">Restore here</button></div>`).join('')}</div>
 <p class="fine">Choose one to reveal the matching recorded run. The simulator’s hidden state was unavailable to the policy.</p>`)
}
function verdict(m){
 mode=m;focusId=m?2:0;tick=9;h=5;showTruth=true;render();
 modal(`<h2>${m?'The public server was clean.':'Office PC 01 was compromised.'}</h2>
 <p>${m?'You picked the same host as the greedy policy. The public server had the highest choice weight, but the workstation stayed infected.':'Your choice matched the sampled run. The workstation had a lower choice weight, but its compromise cleared when Restore executed.'}</p>
 <div class="steps">${repeat(5,i=>`<div><span>Tick ${i+5}</span><b>${i===0?'Request':i===4?'Execute':'Busy'}</b></div>`)}</div>
 <p>Each rule spent the same three requests. By the end of this episode, the sampled run accumulated 123 compromised host-steps and the greedy run accumulated 167.</p>
 <div class="note">We picked this case to show a rare clearance. Across the 150 sampled development runs for this checkpoint, the simulator recorded just three clearances. The research question is whether a forecast helps a policy make this decision consistently.</div>
 <div class="endButtons"><button class="primary" data-do="watch">Watch the matching run →</button><button class="link" data-do="compare">Compare outcomes</button></div>`)
}
Object.assign(actions,{pick,chooseServer:()=>verdict(1),choosePC:()=>verdict(0),watch:()=>{page('sim');jump(5);toggle()}});
click('tour',challenge)
