// Cyber-JEPA • Interactive signal paths. Only the host-level view reads recorded activations.
const circuit={rl:false,train:false,index:0,host:0,k:5,d:.55,m:.56,timer:0,full:false};
const ink={sense:'#2357df',model:'#7142cd',act:'#007f81',loss:'#b25a15'};
const escNum=n=>String(n).padStart(2,'0');
const pen=(d,more='')=>`<path d="${d}" stroke="currentColor" stroke-width="1.65" fill="none" stroke-linecap="round" stroke-linejoin="round" ${more}/>`;
const block=(x,y,w,height,fill='white',rad=5)=>`<rect x="${x}" y="${y}" width="${w}" height="${height}" rx="${rad}" stroke="currentColor" stroke-width="1.45" fill="${fill}"/>`;
const tx=(x,y,value,cls='pinLabel')=>`<text x="${x}" y="${y}" class="${cls}" text-anchor="middle">${value}</text>`;
const atXY=(x,y,s)=>`<g transform="translate(${x},${y})">${s}</g>`;
const point=(x,y,r=3,fill='currentColor')=>`<circle cx="${x}" cy="${y}" r="${r}" stroke="currentColor" stroke-width="1.35" fill="${fill}"/>`;
const tagPin=(x,y,w,str)=>block(x-w/2,y-11,w,22)+tx(x,y+4,str);
const plus=(x,y)=>point(x,y,8,'white')+pen(`M${x-4} ${y}h8m-4 -4v8`);
const shade='#eef3ff',lilac='#f3efff',mint='#e6f8f6';
function miniGrid(x,y,v,scale=6){
 return atXY(x,y,repeat(64,i=>`<rect x="${(i%8)*scale}" y="${Math.floor(i/8)*scale}" width="${scale-1}" height="${scale-1}" rx=".9" fill="${v?(v[i]<0?'#205ae7':'#803bd6'):'currentColor'}" opacity="${v ? .16+.84*Math.abs(sigmoid(v[i])):.11}" stroke="${v?'none':'currentColor'}">${v?`<title>Coordinate ${i+1} · ${v[i].toFixed(3)}</title>`:''}</rect>`))
}
function frameStack(n){
 return repeat(n,i=>atXY(-42+i*28/(n-1),-35+i*20/(n-1),block(0,0,57,49,i===n-1?'white':shade)+pen('M5 26H14L19 14 25 34 31 23H39L43 17 48 26H52')+pen('M6 40H46M6 7H20','opacity=".4"')))
}
function transformer(){
 return block(-69,-44,138,88,shade,9)+pen('M-69 0H-58M-58 -26V26M-58 -26H-51M-58 0H-51M-58 26H-51')+
 ['Q','K','V'].map((s,i)=>tagPin(-41,-26+26*i,20,s)+repeat(4,j=>pen(`M-31 ${-26+26*i}L-11 ${-30+20*j}`,'opacity=".57"'))).join('')+
 repeat(4,j=>block(-11,-38+j*20,21,16,'white',3)+repeat(3,i=>pen(`M${-6+i*5} ${-33+20*j}v7`,'opacity=".6"'))+pen(`M10 ${-30+20*j}L28 0`))+
 pen('M28 0h5M49 0H69M-58 0V-50H41V-8')+plus(41,0)+tx(40,25,'FFN')+point(-58,0,2)
}
function recurrent(){
 return block(-53,-43,106,86,shade,9)+pen('M-53 0h12V-20H-31M-41 0V20H-31M-41 0H-31M-8 -20H4V0H17M-8 0H17M-8 20H4V0M33 0H53M41 0V-51H-41V-20')+
 ['r','u','h̃'].map((s,i)=>block(-31,-28+i*20,23,16,'white',4)+tx(-19,-16+i*20,s)).join('')+
 point(25,0,8,'white')+tx(25,4,'×')+point(41,0,2)+point(-41,0,2)+pen('M-45 -31l4 5 4-5')
}
function codeTile(v){
 return block(-35,-35,70,70,'white',7)+miniGrid(-27.5,-27.5,v,7)+(!v?tx(0,4,'z [64]'):'')
}
function chipArt(kind,f){
 const s=circuit;
 switch(kind){
 case 'history':return frameStack(s.rl?8:4);
 case 'encoder':return s.rl?recurrent():transformer();
 case 'state':return codeTile(s.rl?f.z[0]:null);
 case 'distance':return block(-57,-37,114,74,lilac,8)+repeat(3,i=>point([-30,19,32][i],[-15,14,-18][i],10,'white')+point([-30,19,32][i],[-15,14,-18][i],2))+pen('M-22 16L19 14','stroke-dasharray="4 3"')+point(-22,16,4)+tx(-2,7,'d');
 case 'movement':return block(-57,-35,114,70,lilac,8)+pen('M-47 16L-23 11 -4 14 15 -18 40 -13')+point(-4,14,4,'white')+point(15,-18,4)+tx(-24,-13,'zₜ₋₁')+tx(34,11,'zₜ');
 case 'sum':return point(0,0,29,lilac)+`<text x="0" y="9" font-size="28" font-weight="600" fill="currentColor" text-anchor="middle">Σ</text>`;
 case 'threshold':return pen('M-39 0H-28M29 0H39')+`<path d="M-28 -36L31 0 -28 36Z" stroke="currentColor" fill="${mint}" stroke-width="2"/>`+tx(-7,4,'≥ η')+point(31,0,3,'white');
 case 'response':return block(-54,-40,108,80,mint,8)+pen('M0-30L20-22V-8Q20 6 0 15Q-20 6-20-8V-22ZM-9-9L-2-2 10-16')+repeat(5,i=>block(-39+i*16,23,12,8,i===4?'currentColor':'white',1.5));
 case 'rollout':return block(-47,-36,94,72,lilac,9)+pen('M-47 0H-27M27 0H47M36 0V-46H-36V0M-40 -8l4 6 4-6')+point(36,0,2)+tagPin(0,0,54,'GRU')+tx(0,27,'× 10');
 case 'horizons':return [4,5,10].map((k,i)=>atXY(0,(i-1)*57,block(-28,-24,56,48,k===s.k?'#ede5ff':'white')+miniGrid(-19.5,-19.5,f.z[i+1],5)+tx(44,-6,'+'+k))).join('');
 case 'join':return block(-28,-43,56,86,lilac,8)+repeat(4,j=>block(-18,-34+j*18,36,13,j?'#e5d9fc':'#d4e2ff',3)+tx(0,-24+j*18,j?'+'+[4,5,10][j-1]:'now'));
 case 'act':return block(-56,-34,112,68,mint,8)+pen('M-44 20H-27C7 20-7 -20 26-20H44')+pen('M0 -26V26M-44 0H44','opacity=".4" stroke-dasharray="3 3"')+point(17,-19,3.7)+tx(26,20,'σ');
 case 'host':return block(-56,-34,112,68,mint,8)+repeat(4,i=>block(-39,-23+i*13,[65,39,76,27][i],7,i===2?'currentColor':'#b9eae3',2));
 case 'plan':return repeat(4,i=>block(-58+30*i,-15,26,30,lilac,4)+tx(-45+30*i,4,s.rl?['R','…','E','W'][i]:'a'+['₁','₂','₃','₄'][i]));
 case 'predictor':return s.rl?chipArt('rollout',f):block(-61,-36,122,72,lilac,8)+repeat(4,j=>repeat(j+1,i=>block(-46+i*13,-24+j*13,10,10,i===j?'currentColor':'#dfd0fe',2)))+tx(27,-6,'mask')+tx(27,13,'× 3');
 case 'prediction':return block(-40,-34,80,68,lilac,8)+tx(0,4,s.rl?'3 × 64':'1 × 64')+tx(0,-13,'ẑ');
 case 'future':return frameStack(s.rl?8:2);
 case 'teacher':return block(-59,-32,118,64,shade,8)+tagPin(0,-9,80,'EMA')+tx(0,19,s.rl?'GRU':'Transformer');
 case 'target':return block(-40,-34,80,68,shade,8)+tx(0,4,s.rl?'3 × 64':'1 × 64')+tx(0,-13,'y');
 case 'loss':return point(0,0,31,'#fff5e8')+tx(0,5,'L(ẑ, y)');
 case 'update':return block(-48,-36,96,72,'#fff5e8',8)+pen('M-31 -20Q-10 49 30 -21M-23 -2l15 13m-10 0h10v-9')+point(-23,-2,3);
 }
}

function buildCircuit(){
 const {rl,train,d,m,host}=circuit,f=get(5,host),s=.75*d+.25*m;
 const nodes=[],lines=[],extras=[],bands=[];
 function chip(key,x,y,type,title,sub,w,caption,description,math,foot,offset=54){
   nodes.push({key,x,y,type,title,sub,w,caption,description,math,foot,offset})
 }
 function link(key,path,training=false){lines.push({key,path,training})}
 function pin(x,y,text,w=86,c='model'){extras.push(atXY(x,y,`<g color="${ink[c]}">${tagPin(0,0,w,text)}</g>`))}
 function split(x,y){extras.push(atXY(x,y,'<circle r="3.6" fill="#5e7cae"/>'))}
 function bus(x,text){bands.push([x,text])}
 bus(0,'01   OBSERVE');
 const input=['history',rl?'Host history':'Zone history',rl?'8 × 34 per host':'4 observation frames',
 rl?'Give each computer its own history':'Start with a defender’s partial view',
 rl?'Each computer gets eight frames of process and connection signals, past interventions, host role and area context. This lets two machines in the same zone have different representations.':'A defender sees a local slice of the enterprise. Cyber-JEPA groups four consecutive observations to capture changes in activity. The original controller makes one representation for this whole view.',
 rl?'8 frames × 34 features':'4 frames → 1 zone',
 rl?'Earlier missing frames are padded. Host compromise labels stay outside the model.':'Four field defenders observe 92 coordinates each. Headquarters sees 210.'];
 const enc=['encoder',rl?'Shared GRU':'Transformer',rl?'64 hidden units':'3 layers · 4 heads',
 rl?'Share the encoder across machines':'Find relationships across four ticks',
 rl?'A gated recurrent unit (GRU) decides which parts of its memory to keep as each new frame arrives. The same weights process every host, so the model can compare their histories.':'Each frame becomes a 64-number token. Time embeddings mark the order. Four attention heads compare queries, keys and values across the history. A summary token gathers these relationships.',
 rl?'34 → 64 → GRU → 64':'D → 256 → 64 · 3 blocks',
 rl?'The last projected frame is added to the final recurrent state, normalized and projected again.':'Each attention block also has a feed-forward network, normalization and residual connections.'];
 const add=(a,x,y,w)=>chip(a[0],x,y,'sense',a[1],a[2],w,...a.slice(3));
 if(train){
   bus(184,'02   ENCODE');bus(396,'03   CONDITION ON ACTIONS');bus(705,'04   COMPARE');bus(1050,'05   UPDATE');
   add(input,92,111,154); add(enc,288,111,178);
   chip('plan',524,277,'model','Recorded actions',rl?'5 fields per step':'4 action tokens',194,
    'Tell the predictor what the defender did',
    rl?'A recorded plan distinguishes waiting, a request for this host, an ongoing Restore, its execution and intervention elsewhere. The training trace can include an action that begins before the forecast window.':'A Restore changes the observations that follow it. Conditioning on the recorded request lets the predictor learn different transitions from otherwise similar histories.',
    rl?'Wait · request · busy · execute · other':'Action + host + subnet + time + validity',
    'Recorded future actions are available for training only. Their associations do not prove the effects of an alternative action.',38);
   chip('predictor',524,111,'model',rl?'Recurrent predictor':'Causal Transformer',rl?'3 forecast heads':'3 layers · causal mask',200,
    'Learn what follows a defensive action',
    rl?'The predictor starts from the host representation. It steps through the recorded plan and emits a separate estimate after four, five and ten transitions.':'The predictor reads the zone summary and four encoded action tokens. A causal mask prevents a position from reading later tokens. A projection of the final position predicts the future representation.',
    rl?'zₜ + plan → ẑ₄, ẑ₅, ẑ₁₀':'zₜ + a₁…₄ → ẑ₄',
    rl?'At decision time, the recorded plan is replaced by an observable Wait assumption.':'At decision time, this predictor is removed. The original paper uses the learned encoder.');
   chip('prediction',799,111,'model','Forecast',rl?'Three vectors':'One vector',139,'Predict a compact future',
    'The prediction is a list of learned numbers in the same space as the target. It has no direct label for an infected machine. Training rewards agreement with the representation of later telemetry.',
    rl?'3 × 64 coordinates':'1 × 64 coordinates','The displayed shapes are tensor dimensions. No future observations feed this branch.');
   chip('future',92,277,'sense','Later telemetry',rl?'Later host windows':'One later frame',160,'Use the future as a teaching signal',
    rl?'Training supplies the actual eight-frame histories ending at each forecast horizon. Shorter horizons overlap part of the context, so predicting the vector well does not by itself prove new infections are predictable.':'For a context ending at time t, the target is the recorded observation four transitions later. A Restore just requested at t requires five transitions, so it has not finished by this target.',
    rl?'t + 4 · t + 5 · t + 10':'t + 4','This branch is unavailable to the deployed controller.',47);
   chip('teacher',288,277,'sense','Target encoder','Moving average',176,'Give the predictor a stable target',
    'A second encoder reads later telemetry. Its weights slowly track the online encoder through an exponential moving average (EMA). The loss cannot update this branch directly.',
    'θ̄ ← τ θ̄ + (1 − τ) θ','The moving average uses the online weights, while the gradient follows only the prediction branch.',48);
   chip('target',799,277,'sense','Target','Stop gradient',136,'Keep the answer out of the input',
    'The target vector provides a reference for training. The model cannot look ahead when it makes a real restoration decision.',
    'y = stop_grad(encoder(later))','The blocked gradient protects the reference branch from direct optimization.',48);
   chip('loss',959,191,'loss','Prediction loss','Regularized',156,'Make the prediction informative',
    'The objective compares batch-centered predictions and targets with a smooth L1 loss. Variance and covariance penalties discourage identical or redundant coordinates.',
    'Prediction + variance + covariance','These terms train the representation. The RL policy later receives a separate reward based on network compromise.');
   chip('update',1141,191,'loss','Learn weights','Backpropagation',169,'Keep the useful parts for defense',
    rl?'The encoder and predictor are frozen for the PPO experiment. A separate actor and critic train on simulated episodes, with a penalty of 0.1 for each compromised host per transition.':'Training updates the context encoder and predictor. After pretraining, the defender retains the encoder. Benign activity provides the calibration statistics for the deployment rule.',
    rl?'Reward = −0.1 × compromised hosts':'Freeze encoder → calibrate on benign runs',
    rl?'The critic estimates return during policy training. Neither the actor nor the encoder gets a hidden infection flag.':'The original gate needs no online future target or recorded future action.');
   link('encoder',rl?'M135 111H234':'M135 111H218');link('predictor',rl?'M341 111H476':'M357 111H462');link('predictor',rl?'M466 277H416V132H476':'M466 277H416V132H462');link('prediction',rl?'M571 111H758':'M585 111H758');
   link('teacher','M135 277H228');link('teacher',rl?'M244 154V204H212V260H228':'M231 155V204H212V260H228',true);
   link('target','M347 277H377V211H408Q416 197 424 211H668V277H758');
   link('loss','M839 111H959V159');link('loss','M839 277H959V223');
   link('update','M990 191H1092');link('update','M1141 155V43H288V59',true);
   link('update',rl?'M524 43V64':'M524 43V74',true);split(524,43);
   pin(733,43,'gradient to encoder + predictor',234,'loss');pin(403,111,'zₜ',35,'sense');pin(528,211,'target path',94,'sense');
 }else if(!rl){
   bus(180,'02   REPRESENT THE ZONE');bus(536,'03   SCORE THE CHANGE');bus(910,'04   INTERVENE');
   add(input,88,173,155);add(enc,284,173,176);
   chip('state',465,173,'sense','Zone latent','64 coordinates',132,'Represent an area with one vector',
    'The paper freezes the temporal encoder and normalizes its current summary. Every candidate in this area shares the same context. The model can flag an unusual zone without locating a particular compromised host.',
    'uₜ = zₜ / ‖zₜ‖','The grid is schematic. The replay’s host-level vectors belong to the newer model.');
   chip('distance',660,100,'model','Novelty distance','d = '+d.toFixed(2),158,'How unfamiliar is this activity?',
    'The original controller learns up to six reference patterns from normal activity. It compares the new zone vector to its closest reference using cosine similarity. Greater distance increases the anomaly score.',
    'd = 1 − max cosine(uₜ, cₖ)','Calibrated using five episodes with an inactive adversary. The slider below uses an example distance.',49);
   chip('movement',660,265,'model','Change in motion','q = '+m.toFixed(2),172,'Did activity change unusually fast?',
    'The controller compares the distance moved since the previous tick with the typical movement in a benign run. Both unusually large and unusually small movements can contribute.',
    'q = clip(|v / v_ref − 1|, 0, 1)','Here v is one minus cosine similarity between consecutive zone vectors. The denominator is floored at 0.0001.',49);
   chip('sum',832,173,'model','Anomaly score','S = '+s.toFixed(4),151,'Combine two signs of an unusual zone',
    'The paper gives three quarters of the score to distance from familiar activity and one quarter to atypical movement. Adjust the two inputs to see when the zone triggers a response.',
    'S = 0.75 d + 0.25 q','This score is a decision signal. It is not an infection probability.');
   chip('threshold',989,173,'act','Alert gate',s>=.5?'Open · S ≥ 0.50':'Closed · S < 0.50',146,'Spend an intervention only after an alert',
    'Each zone has its own threshold. The first four decisions collect context. Later, the score must reach the threshold before the controller considers a restoration.',
    'η = 95th percentile + 0.05','The threshold uses nominal scores. The interactive example fixes η at 0.50.');
   chip('response',1151,173,'act','Role priority',s>=.5?'Check eligibility':'Wait',146,'Choose a host by role and availability',
    'With the gate open, agents 1 and 3 prioritize user machines. Agents 0, 2 and 4 prioritize servers. The rule checks valid actions and cooldowns before choosing an eligible host.',
    'Alert → valid host → Restore','A Restore occupies five ticks. A four-transition prediction ends before a newly requested recovery can finish.');
   link('encoder','M131 173H214');link('state','M353 173H429');
   link('distance','M500 173H553V100H602');link('movement','M553 173V265H602');split(553,173);
   link('sum','M717 100H778V155H808');link('sum','M717 265H774V191H808');
   link('threshold','M861 173H949');link('response','M1028 173H1096');
   pin(748,100,'× 0.75',46);pin(747,265,'× 0.25',46);
   pin(284,68,'Action-conditioned pretraining',218,'sense');link('encoder','M284 79V121',true);
   pin(989,75,'Benign calibration',146,'act');link('threshold','M989 86V120H949V154H960');
   pin(1151,75,'Host mask',95,'act');link('response','M1151 86V132');
   pin(462,301,'Previous uₜ₋₁',107,'sense');link('movement','M516 301H575V280H602');
 }else{
   bus(153,'02   ENCODE');bus(434,'03   FORECAST UNDER WAIT');bus(880,'04   LEARN A RESPONSE');
   add(input,73,177,137);add(enc,224,177,139);
   chip('state',367,177,'sense','Host latent','64 coordinates',128,'Keep a separate state for each host',
    'The actor receives an individual representation for every eligible computer. The current state also initializes the recurrent predictor. Select another host to inspect the difference.',
    'zₜ ∈ ℝ⁶⁴','Host-specific evidence allows different scores. Two machines with identical observations can still tie.');
   chip('rollout',534,184,'model','Predictor','GRU cell × 10',149,'Ask what happens if the defender waits',
    'The predictor starts from the current latent and advances one step at a time. At tick 5 its input plan assumes no new Restore. It estimates how the host representation would evolve under that plan.',
    'State + Wait plan → rollout','The forecast cannot tell us the causal benefit of restoring this host. The policy must learn from the consequences of its choices.');
   chip('horizons',682,184,'model','Forecasts','3 × 64',128,'Look before, at and beyond recovery',
    'Four transitions end before a new Restore completes. Five cover the full delay. Ten extend beyond it. All three vectors reach the policy together. Use the horizon buttons below to inspect one.',
    'ẑ₄ · ẑ₅ · ẑ₁₀','Each horizon head learns a residual correction from the initial representation and the recurrent state.',96);
   chip('join',820,184,'model','Join states','256 values',112,'Give the actor present and future context',
    'The policy combines the current host vector with its three forecasts. A shared network processes each candidate. It uses the action mask, remaining time and budgets to keep choices legal.',
    '64 + 3 × 64 = 256','The original input slot for 102 raw summaries is zeroed for this arm. The actor sees the learned state and resource information.');
   chip('act',994,102,'act','Act or wait','g = '+pct(f.g),161,'Learn when intervention is worthwhile',
    'The gate reads the mean and maximum of eligible host features along with resources. A sigmoid gives the probability of acting in this defender’s area. When no host is eligible, the policy must wait.',
    'P(Wait) = 1 − g','The gate accounts for candidate count. Its output is a choice probability, not a detector confidence.',47);
   chip('host',994,265,'act','Which host?','qᵢ = '+pct(f.q),161,'Allocate action probability across hosts',
    'A shared scorer combines each host with pooled context and resources. A masked softmax assigns choice weights across all '+f.count+' eligible candidates for this defender. The map shows only a subset.',
    'P(host i | act) = qᵢ','Timing and selection train together with proximal policy optimization (PPO). There is no classifier selecting a host first.',47);
   chip('response',1162,184,'act','Joint action',requested(host)?'Restore':'Not chosen',148,'Combine timing and targeting',
    'The probability of restoring '+names[host]+' is the probability of acting multiplied by that host’s conditional weight. Sampling draws one action from the joint distribution. The greedy rule uses the gate and highest-ranked host.',
    'P(Restore i) = g × qᵢ','At tick 5 this checkpoint spent all three requests. The chosen restorations executed at tick 9. An execution can land on a clean host.');
   link('encoder','M116 177H170');link('state','M277 177H331');link('rollout','M402 177H452V184H486');
   link('horizons','M581 184H621V127H653');link('horizons','M621 184H653');link('horizons','M621 184V241H653');split(621,184);
   link('join','M710 127H753V165H791');link('join','M710 184H791');link('join','M710 241H753V203H791');
   link('join','M419 177V57H820V140');split(419,177);pin(654,57,'current state',112,'sense');
   pin(534,106,'Wait plan',83);link('rollout','M534 117V137');
   link('act','M848 184H899V102H937');link('host','M899 184V265H937');split(899,184);
   link('response','M1050 102H1080V164H1107');link('response','M1050 265H1080V204H1107');
   pin(804,332,'Time · budget · masks',158,'act');link('act','M883 332H899V187');split(899,265);
 }
 return {nodes,lines,extras,bands}
}

function circuitSVG(){
 const {nodes,lines,extras,bands}=buildCircuit(),s=circuit,f=get(5,s.host),active=nodes[s.index];
 const color=ink[active.type];
 const back=bands.map(([x,label],i)=>`${i?`<path d="M${x} 13V348" stroke="#d2def0" stroke-dasharray="4 5"/>`:''}<text x="${x+17}" y="23" class="zoneName">${label}</text>`).join('');
 const paths=lines.map(({key,path,training})=>{
 const on=key===active.key;
 return `<g color="${color}"><path class="wire ${training?'training':''} ${on?'charged':''}" marker-end="url(#${on?'arrActive':'arrIdle'})" d="${path}"/>${on?`<path d="${path}" class="travel" style="color:white;opacity:.9"/>`:''}</g>`
 }).join('');
 const parts=nodes.map((n,i)=>{
 const {key,x,y,title,sub,w,offset,type}=n;
 const up=key==='horizons'?89:key==='encoder'?58:offset-3;
 return `<g class="chip ${i===s.index?'live':''}" data-part="${i}" role="button" tabindex="0" aria-label="${title}, ${sub}" aria-pressed="${i===s.index}" transform="translate(${x} ${y})" style="color:${ink[type]}">
 <rect class="surround" x="${-w/2}" y="${-up}" width="${w}" height="${up+offset+29}" rx="12" fill="currentColor" fill-opacity=".073" stroke="currentColor" stroke-width="1.3"/>
 <rect x="${-w/2}" y="${-up}" width="${w}" height="${up+offset+29}" fill="transparent"/>
 <g class="symbol">${chipArt(key,f)}</g>${tx(0,offset+6,title,'titleLabel')}${tx(0,offset+22,sub,'subLabel')}</g>`
 }).join('');
 return `<svg viewBox="0 0 1240 364" role="group" aria-label="Interactive Cyber-JEPA circuit. Select a component for a description."><defs>${['Idle','Active'].map((k,i)=>`<marker id="arr${k}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto"><path d="M0 0L8 4 0 8Z" fill="${i?color:'#779aca'}"/></marker>`).join('')}</defs>${back+paths+extras.join('')+parts}</svg>`
}
function probe(){
 const s=circuit,f=get(5,s.host),item=buildCircuit().nodes[s.index];
 if(s.train)return `<div class="over">TRAINING &nbsp; / &nbsp; ${s.rl?'HOST REPRESENTATIONS':'ZONE REPRESENTATIONS'}</div><div class="equation">${item.math}</div><p>${item.foot}</p>`;
 if(!s.rl)return `<div class="split"><div class="over">TRY THE PAPER’S SCORE</div><span class="small">Example · η = 0.50</span></div>
 <div class="line"><label>Distance d <output id="dv"></output><input type="range" id="distance" min="0" max="2" step=".01" value="${s.d}"></label><label>Movement q <output id="mv"></output><input id="movement" type="range" min="0" max="1" step=".01" value="${s.m}"></label></div>
 <div class="equation" id="gate"></div><p class="fine">Illustrative inputs. The paper calibrates each defender separately.</p>`;
 if(['act','host','response'].includes(item.key))return `<div class="over">RECORDED DECISION &nbsp; / &nbsp; TICK 5</div><div class="metricSet"><div><span>Act in area</span><strong>${pct(f.g)}</strong></div><div><span>Host if acting</span><strong>${pct(f.q)}</strong></div><div><span>Restore host</span><strong>${pct(f.g*f.q)}</strong></div></div><p>${names[s.host]} ${requested(s.host)?'was selected':'was skipped'} in the ${mode?'greedy':'sampled'} run. These weights describe actions, not infection risk.</p>`;
 return `<div class="split"><div class="over">TICK 5 &nbsp; / &nbsp; WAIT FORECAST</div><div class="seg tiny">${[4,5,10].map(n=>`<button data-horizon="${n}" class="${s.k===n?'active':''}">+${n}</button>`).join('')}</div></div>
 ${pair(f.z[0],f.z[[0,4,5,10].indexOf(s.k)],'Current · 64 values','After '+s.k+' ticks')}<p class="fine">Recorded values. Blue is negative, violet positive. The policy reads all three horizons.</p>`
}
function gateReadout(){
 const {d,m}=circuit,v=.75*d+.25*m;
 $('dv').textContent=d.toFixed(2);$('mv').textContent=m.toFixed(2);
 $('gate').innerHTML=`<span>0.75d + 0.25q = ${v.toFixed(4)}</span><strong>${v>=.5?'Gate open':'Wait'}</strong>`
}
function centerChip(){
 const part=$('wiring').querySelector('.live'),box=$('wiring');
 if(!part||box.scrollWidth===box.clientWidth)return;
 const r=part.getBoundingClientRect(),p=box.getBoundingClientRect();
 box.scrollTo({left:box.scrollLeft+r.left-p.left+(r.width-p.width)/2,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})
}
function redraw(center=true){
 const s=circuit,{nodes}=buildCircuit(),item=nodes[s.index];
 $('wiring').innerHTML=circuitSVG();
 $('countPart').textContent=escNum(s.index+1)+' / '+escNum(nodes.length);
 $('partBack').disabled=s.index===0;
 $('partNext').disabled=s.index===nodes.length-1;
 $('explain').innerHTML=`<div class="over" style="color:${ink[item.type]}">COMPONENT ${escNum(s.index+1)} &nbsp; / &nbsp; ${item.title.toUpperCase()}</div>
 <h2>${item.caption}</h2><p>${item.description}</p>
 <div class="probeButtons"><button class="link" data-wire="look">Inspect component ↗</button>${s.rl&&!s.train?'<button class="link" data-wire="watch">See in replay →</button>':''}</div>`;
 $('probe').innerHTML=probe();
 if(!s.rl&&!s.train){
  gateReadout();
  for(const [id,k] of [['distance','d'],['movement','m']]){
   $(id).oninput=e=>{
    haltTrace();s[k]=+e.target.value;gateReadout();$('wiring').innerHTML=circuitSVG()
   }
  }
 }
 if(center)centerChip()
}
function haltTrace(){
 clearTimeout(circuit.timer);circuit.timer=0;
 if($('trace'))$('trace').innerHTML=icon('play')+'Trace signal'
}
function walk(){
 const s=circuit;
 if(s.timer){haltTrace();return}
 function advance(){
  if($('insidePage').hidden||s.index===buildCircuit().nodes.length-1){haltTrace();return}
  s.index++;redraw();s.timer=setTimeout(advance,4200)
 }
 s.index=0;redraw();$('trace').innerHTML=icon('pause')+'Pause trace';s.timer=setTimeout(advance,3500)
}
// The detail panel expands a high-level symbol into its internal operations.
function internals(n,f){
 const rl=circuit.rl, kind=n.key;
 const parts=[],paths=[];
 function box(x,y,w,top,sub){
  parts.push(atXY(x,y,block(-w/2,-20,w,40,'white',6)+tx(0,-2,top)+tx(0,13,sub,'pinNote')))
 }
 function wire(d){
  paths.push(`<path d="${d}" stroke="currentColor" stroke-width="1.5" fill="none" marker-end="url(#tip)"/>`)
 }
 let extra='';
 if(kind==='encoder'&&!rl){
  box(58,95,98,'4 frames','+ summary');
  ['Query','Key','Value'].forEach((s,i)=>{
   const y=34+i*61;
   box(176,y,79,s,['what to find','where to look','what to read'][i]);
   wire(`M107 95H121V${y}H136`)
  });
  box(336,66,107,'Q × Kᵀ','scale · softmax');
  wire('M216 34H250V57H282');wire('M216 95H250V75H282');
  box(336,156,107,'Weights × V','4 heads');
  wire('M216 156H282');wire('M336 86V135');
  box(469,156,94,'Add input','residual');wire('M390 156H421');
  box(469,66,94,'MLP + add','per token');wire('M469 136V87');
  wire('M469 46V19H564');parts.push(tx(547,38,'× 3'));
  extra='Each attention head finds relationships between observation times. The summary token carries them into the next block. A final normalization produces the zone vector.';
 }else if(kind==='encoder'||kind==='rollout'||(kind==='predictor'&&rl)){
  const host=kind==='encoder';
  box(66,93,110,host?'Host frame':'Plan token',host?'34 features':'5 fields');
  box(207,93,111,host?'Projection':'Embed + time','64 values');wire('M121 93H151');
  box(352,93,110,'GRU cell','reset · update');wire('M263 93H296');
  wire('M421 93V30H352V72');parts.push(tx(387,23,'memory'));
  box(504,93,112,host?'Last state':'Horizon head',host?'add last input':'add correction');
  wire('M407 93H447');wire('M278 93V154H504V114');
  parts.push(tx(389,170,host?'last frame projection':'current host state'));
  extra=host?'The reset gate controls how much history enters the candidate memory. The update gate blends it with the previous memory. The final projection also receives the last frame directly.':'The recurrent cell starts with the normalized host latent. At each requested horizon, a small network uses the initial latent and the recurrent state to predict a correction that is added to the state.';
  if(!host){paths.pop();wire('M245 154H503V114');wire('M278 154V122H352V114')}
 }else if(kind==='act'||kind==='host'||(kind==='response'&&rl)){
  box(69,42,118,'All candidates','masked pool');box(69,146,118,'Each host','shared scorer');
  box(235,42,123,'Act · sigmoid',pct(f.g));box(235,146,123,'Host · softmax',pct(f.q));
  wire('M128 42H173');wire('M128 146H173');wire('M149 42V93H235V125');
  box(375,94,74,'g × qᵢ','joint');
  wire('M297 42H375V73');wire('M297 146H375V115');
  box(500,94,110,'Restore i',pct(f.q*f.g));wire('M412 94H444');
  box(500,28,110,'Wait',pct(1-f.g));wire('M318 42V28H444');
  extra='The Restore value is for '+names[circuit.host]+' at tick 5. Remaining probability belongs to the other eligible hosts. The gate and shared host scorer both receive resource information.';
 }else if(kind==='predictor'){
  box(68,44,110,'Zone token','current state');box(68,143,110,'Action codes','five fields');
  box(217,143,111,'Embedding','+ projection');wire('M123 143H161');
  box(350,92,106,'Causal mask','3 blocks');wire('M123 44H350V71');wire('M273 143H350V113');
  box(492,92,122,'Final position','linear → 64');wire('M403 92H430');
  extra='Action type, host, subnet, horizon position and validity form one token per action. The final position can use earlier actions without reading future telemetry.';
 }else return `<svg viewBox="-125 -62 250 124" class="detailDrawing" style="color:${ink[n.type]}" aria-hidden="true"><g transform="scale(${kind==='horizons' ? .72 : 1})">${chipArt(kind,f)}</g></svg>`;
 return `<svg viewBox="0 0 574 188" class="detailDrawing subCircuit" style="color:${ink[n.type]}" aria-hidden="true">
 <defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto"><path d="M0 0L8 4 0 8Z" fill="${ink[n.type]}"/></marker></defs>${paths.join('')+parts.join('')}</svg><p class="fine">${extra}</p>`
}
function inspectPart(){
 haltTrace();
 const s=circuit,{nodes}=buildCircuit(),n=nodes[s.index],f=get(5,s.host);
 modal(`<h2>${n.title} · ${n.sub}</h2>
 ${internals(n,f)}
 <h3>${n.caption}</h3><p>${n.description}</p><div class="note"><b>${n.math}</b><br>${n.foot}</div>
 <p class="fine">${s.rl?'Implementation · host_jepa.py, factorized_rl.py and run_r6_r8.py.':'Original Cyber-JEPA manuscript · Section IV, training and deployment.'}</p>
 <button class="primary" data-wire="advance">${s.index===nodes.length-1?'Back to circuit':'Next component →'}</button>`)
}

function learn(){
 haltTrace();
 const s=circuit,root=$('insidePage');
 const sub=s.train?(s.rl?'Teach the model to forecast each host’s state across the five-tick recovery delay.':'Teach a local defender to predict what follows its own actions in the network.'):(s.rl?'The policy reads each host’s current state and three forecasts to decide when and where to restore.':'Cyber-JEPA learns from a defender’s actions, then uses changes in a whole zone to trigger recovery.');
 const legend=(key,name)=>`<span><i style="background:${ink[key]}"></i>${name}</span>`;
 root.innerHTML=`<div class="heading"><div><div class="eyebrow"><i></i>CYBER-JEPA &nbsp; / &nbsp; ARCHITECTURE EXPLORER</div><h1>${s.train?'Learning from network interventions':s.rl?'From host forecasts to recovery':'From zone activity to recovery'}</h1><p>${sub}</p></div>
 <div class="version" role="group" aria-label="Cyber-JEPA version"><button data-model="original" class="${s.rl?'':'on'}" aria-pressed="${!s.rl}">${icon('book')}Original paper</button><button data-model="rl" class="${s.rl?'on':''}" aria-pressed="${s.rl}">${icon('network')}JEPA + RL</button></div></div>
 <div class="schematic ${s.full?'enlarged':''}" id="schematic">
 <div class="circuitbar"><div class="phasebar"><div class="seg"><button data-phase="train" aria-pressed="${s.train}" class="${s.train?'active':''}">Training</button><button data-phase="run" aria-pressed="${!s.train}" class="${!s.train?'active':''}">Decision</button></div>
 <div class="traceSource">${s.rl&&!s.train?`<select id="probeHost" aria-label="Computer to inspect">${names.map((n,i)=>`<option value="${i}" ${i===s.host?'selected':''}>${n}</option>`).join('')}</select><i>· ${mode?'Greedy':'Sampled'}</i>`:s.train?'Learning phase':'Zone controller'}</div></div>
 <div class="tracekeys"><button class="primary" id="trace" data-wire="trace">${icon('play')}Trace signal</button>
 <button class="square" id="partBack" data-wire="back" aria-label="Previous component">${icon('prev')}</button><span class="stepcount" id="countPart"></span><button id="partNext" class="square" data-wire="next" aria-label="Next component">${icon('next')}</button>
 <button class="square" data-wire="expand" title="${s.full?'Exit expanded view':'Expand circuit'}" aria-label="${s.full?'Exit expanded view':'Expand circuit'}">${icon(s.full?'x':'expand')}</button></div></div>
 <div class="pcb" id="wiring"></div>
 <div class="boardfoot"><div class="parts">${legend('sense','Observation & state')+legend('model',s.train?'Action prediction':s.rl?'Forecasts':'Anomaly score')+legend(s.train?'loss':'act',s.train?'Weight update':s.rl?'Learned policy':'Recovery rules')}</div><span>${innerWidth<1100?'Swipe the circuit or step through components.':'Select a component to follow its signal.'}</span></div>
 <div class="experiment"><div id="explain" class="explain" aria-live="polite"></div><div id="probe" class="probe"></div></div>
 </div><div class="cirCaption"><span>${s.rl?'Research extension · GRU + factorized PPO · fit 17, update 250 · experimental':'Original manuscript · Cyber-JEPA: Latent Predictive Representations for Intervention-Aware Autonomous Cyber Defense'}</span><button class="link" data-wire="contribution">What did we change? →</button></div>`;
 if($('probeHost'))$('probeHost').onchange=e=>{haltTrace();s.host=+e.target.value;redraw(false)};
 redraw()
}
function contribution(){
 modal(`<h2>What Cyber-JEPA adds to network defense</h2>
 <p>A defender changes the system it observes. A machine that goes quiet after a Restore looks different from one that goes quiet on its own. Our paper gives the predictor a record of interventions while it learns from partial network observations.</p>
 <h3>Original paper · local anomaly gate</h3>
 <p>Each defender learns a compact summary of its area. At decision time it looks for unusual states and unusual changes, then applies role priorities and cooldowns. The predictor is used during training only.</p>
 <h3>Research extension · action selection</h3>
 <p>A later supervised ranker added local host features. Our reinforcement learning experiment goes further by forecasting individual machines and letting the policy choose both the timing and target of recovery.</p>
 <div class="note"><b>The security question</b><br>Does forecasting across a five-tick recovery delay reduce time spent compromised at the same intervention cost? The new architecture lets us test this. A general performance advantage is still unproven.</div>
 <p class="fine">Rohil Gujarathi, Srishti Motwani, Jayaram Somasi, Mayank Bajaj and Neeta Chavan · Cyber-JEPA</p>
 <button class="primary" data-wire="other">Switch to ${circuit.rl?'the original paper':'JEPA + RL'} →</button>`)
}
function circuitClick(b){
 const s=circuit,{model,phase,part,horizon,wire}=b.dataset;
 if(wire==='trace'){walk();return}
 haltTrace();
 if(model||phase||wire==='other'){
   if(model)s.rl=model==='rl';if(phase)s.train=phase==='train';
   if(wire==='other'){$('modal').close();s.rl=!s.rl}
   s.index=s.train?2:s.rl?4:5;learn();return
 }
 if(horizon){s.k=+horizon;redraw(false);return}
 if(part!==undefined){s.index=+part;redraw();return}
 if(wire==='look'){inspectPart();return}
 if(wire==='contribution'){contribution();return}
 if(wire==='watch'){s.full=false;focusId=s.host;h=s.k;page('sim');jump(5);return}
 if(wire==='expand'){s.full=!s.full;learn();return}
 if(wire==='advance'){$('modal').close();if(s.index===buildCircuit().nodes.length-1)return}
 s.index=Math.min(buildCircuit().nodes.length-1,Math.max(0,s.index+(wire==='back'?-1:1)));redraw()
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-model],[data-phase],[data-part],[data-horizon],[data-wire]');
 if(b)circuitClick(b)
});
document.addEventListener('keydown',e=>{
 if($('insidePage').hidden||$('modal').open)return;
 if(e.key==='Escape'&&circuit.full){circuit.full=false;learn();return}
 const el=e.target.closest('[data-part]');
 if(el&&['Enter',' '].includes(e.key)){
  e.preventDefault();circuitClick(el);$('wiring').querySelector('.live').focus()
 }
});
circuit.index=5;
if(location.hash==='#architecture'||location.hash==='#rl'){
 circuit.rl=location.hash==='#rl';circuit.index=circuit.rl?4:5;page('inside')
}
