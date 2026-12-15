function heading(over,head){return `<div class="heading"><div><div class="eyebrow"><i></i>${over}</div><h1>${head}</h1></div><button class="link" data-do="sim">Return to simulation →</button></div>`}
function applications(){
 const list=[
 ['Endpoint recovery','desk','An analyst must decide which workstation to take offline first when several machines show unusual activity.','A host history can help rank candidates while accounting for the time a rebuild takes.','Rebuilding a clean device interrupts its owner. Require approval and a verified backup before disruptive action.','Inspect the workstation','office'],
 ['Authentication triage','rack','A security team has far more login events than analysts can review.','Predict how normal activity evolves, then prioritize unusual accounts or machines for review. Track repeated alerts per analyst hour.','The separate LANL study tested offline alert ranking. It did not execute remediation. In the extended test, JEPA retrieved 0 of 20 labeled host-hours at one alert per hour.','See the evidence','lanl'],
 ['Service continuity','core','An operations team can recover only a few services at once during a disruption.','A policy could use forecasts to plan which service to recover first while the others keep running.','A policy can spend its entire budget early. Real deployment would need dependency checks, rollback plans and operator oversight.','Compare the recovery trade-off','compare']];
 $('appsPage').innerHTML=heading('APPLICATIONS &nbsp; / &nbsp; FROM SIMULATION TO PRACTICE','Where could this help?')+`<div class="note">These are potential uses. The replay uses a simulated enterprise network. The real authentication logs support a separate offline evaluation.</div><div class="cases">${list.map(([l,kind,p,op,risk,cta,act],i)=>`<article class="case panel"><div class="art"><svg viewBox="0 0 340 155"><rect width="340" height="155" fill="url(#grid)"/><path d="M15 121l63-31 92 19 95-38 65 30" fill="none" stroke="#9cbbef" stroke-width="2"/><ellipse cx="170" cy="111" rx="66" ry="29" filter="url(#blur)" opacity=".25" fill="#3174f9"/><g transform="translate(170 96) scale(${i===2?1:1.2})"><use href="#${kind}"/></g></svg></div><div class="over">0${i+1} &nbsp; / &nbsp; ${i===1?'OFFLINE TELEMETRY':'POTENTIAL USE'}</div><h2>${l}</h2><p>${p}</p><h3>How it could help</h3><p>${op}</p><h3>What to watch</h3><p>${risk}</p><button class="link" data-do="${act}">${cta} →</button></article>`).join('')}</div><div class="panel lesson"><h2>How would we know it worked?</h2><p>Compare the time computers spend compromised, time to clearance, unnecessary recoveries and disruption to services. A model can predict telemetry well and still make poor operational decisions. Test against simpler policies with the same budget.</p><button class="primary" data-do="compare">Explore the measured trade-off →</button></div>`
}
function lanl(){
 modal(`<h2>Real logs, a separate question</h2><p>The Los Alamos National Laboratory authentication data let us ask whether a ranking system surfaces labeled events within an analyst’s alert budget.</p><h3>Extended evaluation · days 2–5</h3><p>Across 789,102 candidate host-hours, 20 were labeled Red Team destinations. At one alert per hour, JEPA surfaced 0 of 20, as did raw features and frequency rarity. The autoencoder surfaced 1 of 20.</p><div class="note">This small number of labeled examples limits what we can infer. These logs do not tell us what would happen after a Restore. The two simulated runs address a different question.</div>`)
}
function page(id){
 if(id!=='inside')haltTrace();
 stop();$('modal').close();
 ['sim','inside','apps'].forEach(key=>{$(key+'Page').hidden=key!==id;$(key).classList.toggle('active',key===id);$(key).setAttribute('aria-current',key===id?'page':'false')});
 if(id==='inside')learn();if(id==='apps')applications();
 window.scrollTo(0,0);
}
const actions={compare,detail,rule:rules,lanl,sim:()=>page('sim'),inside:()=>page('inside'),execute:()=>{showTruth=true;jump(9)},decision:()=>{if($('simPage').hidden)page('sim');jump(5)},end:()=>jump(29),swap:()=>{$('modal').close();page('sim');mode=1-mode;focusId=mode?2:0;showTruth=true;jump(5);toggle()},office:()=>{page('sim');mode=0;focusId=0;jump(5)}};
document.addEventListener('click',e=>{
 const b=e.target.closest('button,[data-host]');if(!b)return;
 if(b.dataset.page)page(b.dataset.page);
 if(b.dataset.do)actions[b.dataset.do]();
 if(b.hasAttribute('data-host')){focusId=+b.dataset.host;stop();render();if(innerWidth<=700)$('hostName').scrollIntoView({block:'center',behavior:'smooth'})}
 if(b.dataset.h){h=+b.dataset.h;render()}
 if(b.dataset.t)jump(+b.dataset.t)
});
click('rule',rules);click('notes',notes);click('compare',compare);click('close',()=>$('modal').close());click('detail',detail);
click('sampled',()=>changeMode(0));click('greedy',()=>changeMode(1));click('truth',()=>{showTruth=!showTruth;render()});
click('play',toggle);click('reset',()=>jump(1));click('prev',()=>jump(tick-1));click('next',()=>jump(tick+1));
click('speed',()=>{speed=({1:2,2:4,4:.5,.5:1})[speed];transport()});
$('timeline').oninput=e=>jump(+e.target.value);
$('modal').onclick=e=>{if(e.target===$('modal')&&e.target.closest('dialog')){let r=$('modal').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('modal').close()}};
document.addEventListener('keydown',e=>{
 if($('modal').open||$('simPage').hidden||e.target.tagName==='INPUT')return;
 const n=e.target.closest('[data-host]');
 if(n&&(e.code==='Enter'||e.code==='Space')){e.preventDefault();focusId=+n.dataset.host;stop();render();document.querySelector('[data-host="'+focusId+'"]').focus();return}
 if(e.code==='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();toggle()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();jump(tick+(e.key==='ArrowLeft'?-1:1))}
});
render();transport()
