const $=s=>document.getElementById(s), names=['Office PC 01','Office PC 02','Public server','Server A','Workstation A','Server B','Workstation B'];
const icons={
network:'M9 3h6v5H9zM2 16h6v5H2zM16 16h6v5h-6zM12 8v4M5 16v-4h14v4',
layers:'m2 7 10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
book:'M12 6Q7 2 2 5v15q5-3 10 0 5-3 10 0V5q-5-3-10 1v14',
globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2Q3 12 12 22Q21 12 12 2',
reset:'M3 4v6h6M3 10a9 9 0 1 1 2 8',prev:'M5 5v14M19 5 9 12l10 7z',next:'M19 5v14M5 5l10 7-10 7z',
play:'M6 3.5v17L20 12z',pause:'M6 4h4v16H6zM14 4h4v16h-4z',x:'M6 6l12 12M6 18 18 6',
expand:'M3 9V3h6M15 3h6v6M21 15v6h-6M9 21H3v-6',pc:'M2 4h20v13H2zM8 21h8M12 17v4',server:'M3 3h18v7H3zM3 14h18v7H3zM6 6.5h1M6 17.5h1',
arrow:'M3 12h17m-6-6 6 6-6 6',restore:'M12 3 3 7v5q0 6 9 10 9-4 9-10V7zM8 12l3 3 5-6',
pulse:'M2 12h5l3-9 4 18 3-9h5',clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 6v6l4 2',
info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 11v6M12 7v.5'};
function icon(k){return `<svg viewBox="0 0 24 24" fill="${['play','pause','next','prev'].includes(k)?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[k]}"/></svg>`}
document.querySelectorAll('[data-ic]').forEach(b=>b.insertAdjacentHTML('afterbegin',icon(b.dataset.ic)));
const repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
const stops=(id,a,b,c)=>`<linearGradient id="${id}" x1="0" x2=".7" y1="0" y2="1"><stop stop-color="${a}"/>${c?`<stop offset=".55" stop-color="${c}"/>`:''}<stop offset="1" stop-color="${b}"/></linearGradient>`;
const defs=`<defs>
${stops('plate','#fff','#d5e5ff','#f2f7ff')+stops('side','#89afe9','#4374c1')+stops('rim','#c8dcff','#93b2ec')+stops('casing','#324f8d','#142e67')+stops('screen','#548dff','#103bd3','#2467f6')+stops('indigo','#7cdaff','#183bdf','#376dfc')+stops('glass','#d6fcff','#69c2ff')+stops('slate','#5675bc','#1b3471')}
<pattern id="grid" width="76" height="38" patternUnits="userSpaceOnUse"><path d="M0 0L76 38M0 38L76 0" stroke="#a1bee8" opacity=".29" stroke-width=".8"/></pattern>
<filter id="blur" x="-75%" y="-75%" width="250%" height="250%"><feGaussianBlur stdDeviation="7"/></filter>
<filter id="sm" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.3"/></filter>
<g id="desk">
<path d="M-30 -8l14 -7 33 16 -13 7z" fill="#23468d" opacity=".25"/>
<path d="M-20 -4v4L0 10l16 -8v-4" fill="#4169ba"/>
<path d="M-20 -4l16 -8 20 10L0 6z" fill="url(#rim)"/>
<path d="M-9 -25v21l10 5 6-3v-23" fill="url(#slate)"/>
<path d="M-9 -23v19l10 5v-22" fill="#87a7e6"/>
<path d="M-32 -67l6-3 55 27q3 2 3 5v37l-5 3" fill="url(#rim)" stroke="#7398d8"/>
<path d="M-32 -67l56 27q4 2 4 6V1q0 3-4 2L-30 -23q-3-2-3-6v-36q0-3 1-2" fill="url(#casing)" stroke="#203b75"/>
<g transform="matrix(1 .49 0 1 -30 -63)">
<rect width="55" height="36" rx="1.6" fill="url(#screen)"/><path d="M0 28L28 0H55L19 36H0" fill="#89d3ff" opacity=".23"/>
<rect x="5" y="6" width="19" height="2.3" rx="1" fill="white" opacity=".95"/>
<path d="M5 12h30M5 16h14" stroke="#a3d7ff" stroke-width="1.5"/>
<path d="M5 27h7l4-5 5 8 4-4h7l6-12 5 12h8" stroke="#96fff7" fill="none" stroke-width="1.6"/>
</g>
<path d="M-36 1l11 -5 31 15v3l-11 5 -31 -15z" fill="#7497d6"/><path d="M-36 1l11 -5 31 15 -11 5z" fill="#fbfdff"/>
<path d="M-30 0l29 14m-25-16L2 12" stroke="#94b3e0" stroke-width="1.6" stroke-dasharray="2 1"/>
<ellipse cx="13" cy="12" rx="5" ry="3" fill="#85a5dd"/><ellipse cx="13" cy="10" rx="5" ry="3" fill="white"/>
</g>
<g id="rack"><path d="M-28 -59L4 -75 30 -62v63L0 16 -28 2Z" fill="url(#casing)"/>
<path d="M0 -45l30-17v63L0 16" fill="url(#slate)"/><path d="M-28 -59L4 -75 30 -62 0 -46Z" fill="url(#plate)" stroke="#91b6ef"/>
<path d="M-20 -59L4 -71 22 -62 0 -50Z" fill="url(#rim)"/>
<g transform="matrix(1 -.5 0 1 2 -44)">${repeat(4,i=>`<rect x="0" y="${i*14}" width="26" height="12" rx="1" fill="#112d62"/><rect x="3" y="${i*14+3}" width="12" height="2" fill="#628cde"/><circle cx="21" cy="${i*14+5}" r="1.55" fill="#6bffe4"/><path d="M3 ${i*14+8}h15" stroke="#4064a7" />`)}</g>
<path d="M-28 -59L0 -46V16L-28 2Z" fill="url(#side)"/><path d="M-25 -55l20 10v32l-20-10" fill="#3561b3"/>
${repeat(5,i=>`<path d="M-22 ${-49+i*4}l14 7" stroke="#7099e1" stroke-width="1.5"/>`)}<path d="M-24 -5l17 8" stroke="#86efff" stroke-width="2"/></g>
<g id="core"><ellipse cy="18" rx="80" ry="42" fill="#2867fc" opacity=".22" filter="url(#blur)"/>
${repeat(3,i=>`<g transform="translate(0 ${10-i*12})"><path d="M-65 0v10l65 33 65-33V0" fill="url(#screen)"/><path d="M0 32v11l65-33V0" fill="#193ed2"/><path d="M-65 0l65-33L65 0 0 33z" fill="url(#indigo)" stroke="#92eaff" stroke-width="1.7"/><path d="M-60 6l60 30L60 6" fill="none" stroke="#93ddff" stroke-width="1.2"/></g>`)}
<path d="M-45 -13l45-23 45 23L0 10Z" stroke="#c1edff" stroke-width="1.5" fill="#7ad7ff" opacity=".55"/>
<path d="M0 -82l35 14v25q0 30-35 48-35-18-35-48v-25Z" fill="#3784ff" opacity=".55" filter="url(#blur)"/>
<path d="M0 -87l34 14v26Q34 -14 0 3Q-34 -14-34-47v-26Z" fill="url(#glass)" stroke="#fff" stroke-width="2.5"/>
<path d="M0 -80l28 11v23Q28-20 0-5Q-28-20-28-46v-23Z" fill="url(#screen)"/>
<path d="M0-80v75q28-15 28-41v-23z" fill="#1137c2" opacity=".35"/>
<path d="M-14 -45l10 11L16 -56" fill="none" stroke="white" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>
</defs>`;
const layout=[[180,130],[112,270],[410,85],[645,125],[699,270],[528,353],[293,353]];
const wires=['M410 222L286 160 230 160 180 137','M410 222L261 222 164 270 112 270','M410 222V85','M410 222L534 160 590 160 645 132','M410 222L560 222 650 267 699 267','M410 222L410 292 528 353','M410 222L410 292 293 353'];
const server=i=>[2,3,5].includes(i);
const baseColors={idle:'#789fe1',amber:'#eaa02f',red:'#ed5b68',green:'#08a786'};
function node(i,x,y,state,chosen){
 const color=baseColors[state],label=names[i],w=label.length*7.3+39;
 const mark={amber:'M-4 -5h8l-1 3-3 2 3 2 1 3h-8l1-3 3-2-3-2Z',red:'M0 -5V1m0 4v.1',green:'M-5 0l3 3 7-7'}[state];
 return `<g class="node" role="button" tabindex="0" data-host="${i}" aria-pressed="${chosen}" aria-label="${label}, ${({idle:'monitored',amber:'restoring',red:'compromised',green:'cleared'})[state]}" transform="translate(${x} ${y})">
 <ellipse cy="11" rx="59" ry="29" fill="#6084c9" opacity=".23" filter="url(#blur)"/>
 ${chosen?'<ellipse cy="4" rx="81" ry="43" fill="#5385ff" opacity=".13"/><ellipse cy="4" rx="76" ry="40" stroke="#386efb" fill="none" stroke-width="1.8"/><ellipse cy="4" rx="85" ry="46" stroke="#709aff" opacity=".52" fill="none"/>':''}
 <path d="M-58 0v8l58 29L58 8V0" fill="${chosen?'#3264ef':'url(#rim)'}"/><path d="M0 29v8L58 8V0" fill="${chosen?'#154acb':'#90afe1'}"/>
 <path d="M-58 0L0-29 58 0 0 29Z" fill="url(#plate)" stroke="${chosen?'#5e94fc':'#a3c4f1'}" stroke-width="1.3"/>
 <path d="M-46 0L0-23 46 0 0 23Z" fill="${color}" opacity="${state==='idle'?'.12':'.22'}"/>
 <ellipse cy="4" rx="28" ry="11" fill="#102b79" opacity=".22" filter="url(#sm)"/>
 <g class="device"><use href="${server(i)?'#rack':'#desk'}"/>${mark?`<circle cx="34" cy="-55" r="13" fill="${color}" stroke="white" stroke-width="2.6"/><path transform="translate(34 -55)" d="${mark}" fill="none" stroke="white" stroke-width="2.15" stroke-linecap="round" stroke-linejoin="round"/>`:''}</g>
 <g transform="translate(${-w/2} 40)"><rect class="label" width="${w}" height="26" rx="8" stroke="${chosen?'#2357ec':'#cdddf4'}" fill="${chosen?'#265aec':'white'}"/>
 <circle cx="13" cy="13" r="4.3" fill="${color}" stroke="${chosen?'white':'none'}"/><text x="23" y="18" font-weight="600" font-size="14" fill="${chosen?'white':'#1a365e'}">${label}</text></g></g>`
}
function mapArt(states,chosen){
 const motion=!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 return `<rect width="820" height="428" fill="url(#grid)"/>`+wires.map((d,i)=>`<path d="${d}" stroke="white" stroke-width="7" fill="none"/><path d="${d}" stroke="${i===chosen?'#2c62fc':'#91b4ea'}" stroke-width="${i===chosen?3.2:2.5}" stroke-linejoin="round" fill="none"/>${motion?`<circle r="${i===chosen?4.5:3.2}" fill="${i===chosen?'#124aea':'#4b85fb'}" stroke="white"><animateMotion dur="${2.8+i*.24}s" begin="-${i*1.2+.8}s" path="${d}" repeatCount="indefinite"/></circle>`:''}`).join('')+
 `<g transform="translate(410 235) scale(.82)"><use href="#core"/></g><g transform="translate(410 225)"><rect x="-55" y="50" width="110" height="26" rx="9" fill="#15346a"/><text y="68" text-anchor="middle" font-size="14" fill="white" font-weight="600">Defense AI</text></g>`+layout.map(([x,y],i)=>node(i,x,y,states[i],i===chosen)).join('')
}
document.body.insertAdjacentHTML('afterbegin',`<svg width="0" height="0" style="position:absolute" aria-hidden="true">${defs}</svg>`)
