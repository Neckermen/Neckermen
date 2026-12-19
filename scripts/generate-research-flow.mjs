import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const out=fileURLToPath(new URL('../assets/',import.meta.url));
const themes={
 dark:{bg:'#0d1428',panel:'#17233c',line:'#405371',ink:'#f1f5ff',muted:'#afbfdf',a:'#b8a5fa',b:'#79efd1'},
 light:{bg:'#f0f3fc',panel:'#fbfcff',line:'#a6b4d5',ink:'#1e2c50',muted:'#4e6088',a:'#7251c4',b:'#087a6b'}
};
const nodes=[
 {pt:'Pergunta',en:'QUESTION',path:'M-8 -6C-8 -16 9 -16 9 -6C9 0 0 0 0 6M0 12v1'},
 {pt:'Experimento',en:'EXPERIMENT',path:'M-5 -13H5M-3 -13V-4L-12 10Q-13 13-9 13H9Q13 13 12 10L3-4V-13M-8 5H8'},
 {pt:'Evidência',en:'EVIDENCE',path:'M-12 12V-12M-12 12H13M-8 5L-2 0L3 3L12-8'},
 {pt:'Acervo',en:'ARCHIVE',path:'M-11 -8H11V13H-11ZM-13 -13H13V-8H-13ZM-4 -1H4'}
];
const x=[128,343,558,773], starts=[0,.22,.44,.66], duration='8s';
function generate(t) {
const cards=nodes.map(({pt,en,path},i)=>{
const j=starts[i];
const pulse=j===0?
 '<animate attributeName="opacity" values=".85;.85;0;0;.85" keyTimes="0;.15;.21;.98;1" dur="'+duration+'" repeatCount="indefinite"/>':
 '<animate attributeName="opacity" values="0;0;.85;.85;0;0" keyTimes="0;'+(j-.04)+';'+j+';'+(j+.15)+';'+(j+.21)+';1" dur="'+duration+'" repeatCount="indefinite"/>';
return `<g transform="translate(${x[i]} 135)">
 <rect x="-95" y="-30" width="190" height="119" rx="13" fill="${t.panel}" stroke="${t.line}"/>
 <rect class="motion" x="-95" y="-30" width="190" height="119" rx="13" fill="none" stroke="url(#signal)" stroke-width="2" opacity="0">${pulse}</rect>
 <circle cx="0" cy="2" r="21" fill="none" stroke="${t.line}"/>
 <path d="${path}" stroke="${t.b}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
 <text x="0" y="49" text-anchor="middle" fill="${t.ink}" font-size="20" font-weight="650">${pt}</text>
 <text x="0" y="69" text-anchor="middle" fill="${t.muted}" font-family="monospace" font-size="11" letter-spacing="1.5">${en}</text>
</g>`;
}).join('\n');
return `<svg xmlns="http://www.w3.org/2000/svg" width="900" height="263" viewBox="0 0 900 263" role="img" aria-labelledby="title desc">
<title id="title">Neckermen Research</title>
<desc id="desc">Da pergunta ao acervo. Um sinal percorre quatro etapas da pesquisa: pergunta, experimento, evidência e arquivo.</desc>
<defs>
 <linearGradient id="signal"><stop stop-color="${t.a}"/><stop offset="1" stop-color="${t.b}"/></linearGradient>
 <pattern id="grid" width="19" height="19" patternUnits="userSpaceOnUse"><path d="M19 0H0V19" fill="none" stroke="${t.line}" stroke-opacity=".23"/></pattern>
</defs>
<style>@media (prefers-reduced-motion: reduce) { .motion { display: none } }</style>
<rect x="1" y="1" width="898" height="261" rx="18" fill="${t.bg}" stroke="${t.line}"/>
<rect x="15" y="12" width="870" height="239" rx="10" fill="url(#grid)"/>
<g font-family="system-ui,sans-serif">
 <text x="34" y="47" fill="${t.ink}" font-weight="750" font-size="36">Neckermen Research</text>
 <text x="35" y="73" fill="${t.muted}" font-size="15">Da pergunta ao acervo / From question to archive</text>
 ${cards}
</g>
<path d="M128 92H773 M128 92v13 M343 92v13 M558 92v13 M773 92v13" fill="none" stroke="${t.line}"/>
${x.map(v=>'<circle cx="'+v+'" cy="92" r="3" fill="'+t.a+'"/>').join('')}
<g class="motion" opacity="1">
 <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.87;.95;.985;1" dur="${duration}" repeatCount="indefinite"/>
 <circle cy="92" cx="128" r="6" fill="${t.b}">
  <animate attributeName="cx" values="128;128;343;343;558;558;773;773" keyTimes="0;.13;.22;.35;.44;.57;.66;1" dur="${duration}" repeatCount="indefinite"/>
 </circle>
</g>
<text x="35" y="247" font-family="monospace" font-size="11" letter-spacing="1.05" fill="${t.muted}">MATEMÁTICA  /  ALGORITMOS  /  CIÊNCIA DA COMPUTAÇÃO</text>
</svg>\n`;
}
mkdirSync(out,{recursive:true});
for(const [name,theme] of Object.entries(themes))writeFileSync(join(out,'research-flow-'+name+'.svg'),generate(theme));
