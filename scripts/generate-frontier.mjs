import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';

const ids=process.argv.slice(2);
if(ids.length!==6 || ids.some(x=>!(/^[a-f0-9]{7,12}$/).test(x)) || new Set(ids).size!==6){
  throw new Error('Pass six distinct abbreviated commits from the public archive.');
}
const out=fileURLToPath(new URL('../assets/',import.meta.url));
mkdirSync(out,{recursive:true});
const themes={
 dusk:{base:'#141322',sky:'#34243f',sun:'#fbac6e',ridge:'#5b3657',ridge2:'#28243c',ground:'#1c192a',ink:'#fff1df',muted:'#ceb9c3',grid:'#52405a',panel:'#211b2d',edge:'#6d5369',pixel:'#1b1526',hat:'#b36b47',glint:'#ffd179',teal:'#72edcc'},
 dawn:{base:'#fff1de',sky:'#f7c79e',sun:'#ffebaa',ridge:'#ca90a0',ridge2:'#e7ab98',ground:'#f8e0c9',ink:'#372439',muted:'#634559',grid:'#d0a49d',panel:'#fff1e1',edge:'#b48792',pixel:'#2e2032',hat:'#a5593e',glint:'#915317',teal:'#067b69'}
};
const end=9, timeline=ids.map((_,i)=>.65+i*1.20);
const time=xs=>xs.map(v=>(v/end).toFixed(5)).join(';');
function anim(a,v,ts,discrete=false){
  return '<animate attributeName="'+a+'" values="'+v.join(';')+'" keyTimes="'+time(ts)+'" dur="'+end+'s" repeatCount="indefinite"'+(discrete?' calcMode="discrete"':'')+'/>';
}
function windowOn(a,b,c,d){return anim('opacity',[0,0,1,1,0,0],[0,a,b,c,d,end]);}
const coords=[[1,3],[2,1],[4,4],[6,2],[8,3],[10,1]];
const cell=(col,row)=>[459+col*35,146+row*26];
const R=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>';
function ranger(p){
const P=(d,c)=>'<path d="'+d+'" fill="'+c+'"/>';
return [
 P('M8 1h10v2h3v4h4v4h-4v6h-3v3h5v3h6v-2h6v5h-5v3H22v7h-2v6h3v3h-8v-8h-2v5h-2v3H4v-3h3v-9H5v-6H2v-9h3v-4h4v-4H4V7h4Z',p.pixel),
 P('M9 3h9v2h2v3h4v2H5V8h4Z',p.hat),
 R(10,7,10,2,'#d58d51'),R(20,8,3,1,'#ffc978'),
 P('M10 11h10v5h-3v2h-6v-3h-1Z','#d7906c'),R(13,11,8,2,p.pixel),R(19,12,2,1,'#ffe3a1'),
 P('M9 16h10v3h-3v2h-4v2H8v-4h1Z','#be5257'),
 P('M7 20h5v4h7v-4h3v4h4v3h-7v8H8v-8H6v-5Z',p.hat),
 P('M7 23H5v7H3v-7h2v-4h2ZM9 27h2v6H8v-3h1Z','#d88a52'),
 R(12,24,2,8,'#f2be72'),R(14,29,4,2,'#e8a855'),R(9,33,10,2,'#533747'),R(13,33,3,2,'#f1c177'),
 P('M9 35h9v6h2v2h-4v-4h-4v3H8v-3h1Z','#554969'),R(6,43,5,1,'#8e6981'),R(16,43,5,1,'#8e6981'),
 R(25,24,4,3,'#e4a17f'),R(30,22,7,2,'#96a5b8'),R(31,24,4,1,'#65718a'),
].join('');
}
function build(p,staticOnly=false){
 let tiles='';
 for(let row=0;row<5;row++) for(let col=0;col<12;col++){
  const [x,y]=cell(col,row), idx=coords.findIndex(a=>a[0]===col&&a[1]===row);
  const t=timeline[idx];const fill=idx<0?p.grid:p.teal;
  tiles+='<rect x="'+(x-10)+'" y="'+(y-9)+'" width="20" height="18" rx="3" fill="'+fill+'" opacity="'+(idx<0?.52:staticOnly?.82:.28)+'">'
     +(idx<0||staticOnly?'':anim('opacity',[.28,.28,1,.72,.72,.28],[0,t+.23,t+.35,t+.56,8.60,9]))+'</rect>';
 }
 const motion=coords.map(([c,r],i)=>{
  const [x,y]=cell(c,r), t=timeline[i];
  const sx=248,sy=215,len=Math.hypot(x-sx,y-sy);
  return `<g>
   <path d="M${sx} ${sy}L${x} ${y}" fill="none" stroke="${p.glint}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="23 ${len+32}" stroke-dashoffset="25" opacity="0">
    ${windowOn(t-.03,t,t+.30,t+.34)}
    ${anim('stroke-dashoffset',[25,25,-len,-len],[0,t,t+.32,end])}
   </path>
   <path d="M${sx} ${sy-11}v6m0 10v6m-11-11h6m10 0h7" stroke="${p.glint}" stroke-width="2.5" opacity="0">${windowOn(t-.025,t,t+.045,t+.105)}</path>
   <g transform="translate(${x} ${y})" opacity="0">${windowOn(t+.25,t+.34,t+.45,t+.67)}
     <path d="M0-17V-12M0 12v5M-16 0h5m22 0h5m-27-11 4 4m14 14 4 4m-22 0 4-4m14-14 4-4" stroke="${p.glint}" stroke-width="2"/>
     <path d="M0-8 8 0 0 8-8 0Z" fill="${p.glint}"/>
   </g>
   <text x="847" y="117" text-anchor="end" fill="${p.teal}" opacity="0" font-size="12">${ids[i]}${windowOn(t+.26,t+.36,t+.98,t+1.10)}</text>
  </g>`;
 }).join('\n');
 const ts=[0], vals=['0 0'];
 for(const t of timeline){ts.push(t-.04,t+.015,t+.11);vals.push('0 0','-4 1','0 0');}
 ts.push(9);vals.push('0 0');
 const frame=staticOnly?'':'<animateTransform attributeName="transform" type="translate" values="'+vals.join(';')+'" keyTimes="'+time(ts)+'" dur="9s" repeatCount="indefinite"/>';
 return `<svg xmlns="http://www.w3.org/2000/svg" width="900" height="339" viewBox="0 0 900 339" role="img" aria-labelledby="title desc">
<title id="title">Neckermen · Commit Frontier</title>
<desc id="desc">Um pistoleiro de pixel art acerta seis células que representam commits públicos do Neckermen Research. A grade é uma ilustração, não o calendário de contribuições do GitHub.</desc>
<defs>
 <linearGradient id="sky" x2="0" y2="1"><stop stop-color="${p.base}"/><stop offset="1" stop-color="${p.sky}"/></linearGradient>
 <linearGradient id="sun" x2="0" y2="1"><stop stop-color="${p.sun}"/><stop offset="1" stop-color="${p.hat}"/></linearGradient>
 <clipPath id="frame"><rect x="1" y="1" width="898" height="337" rx="17"/></clipPath>
</defs>
<g clip-path="url(#frame)">
 <rect width="900" height="339" fill="url(#sky)"/>
 <path d="M30 101h40m-28 8h70m183-10h66m-29 9h41m-66 17h60" stroke="${p.edge}" stroke-width="2"/>
 <circle cx="215" cy="176" r="84" fill="url(#sun)"/>
 <path d="M132 192h166m-161 11h155m-149 12h143m-127 12h110" stroke="${p.sky}" opacity=".75" stroke-width="3"/>
 <path d="M0 246h38l24-31h30l20 22h48l21-13 20 10h75l29-37h30l41 35h45l39-20h90l49 26h76l29-32h51l22 24h49v103H0Z" fill="${p.ridge}"/>
 <path d="M0 267h59l35-25h45l35 22h57l30-15h49l28-33h36l53 47h473v70H0Z" fill="${p.ridge2}"/>
 <path d="M0 284h900v55H0Z" fill="${p.ground}"/>
 <path d="M34 301h58m-37 6h59m130-6h27m21 9h52M356 293h34" stroke="${p.edge}" opacity=".65"/>
 <path d="M64 282v-38h8v12h8v-9h6v15H72v20zm280 0v-21h-7v-13h6v8h7v-15h6v41z" fill="${p.pixel}" opacity=".8"/>
 <ellipse cx="184" cy="283" rx="59" ry="7" fill="${p.pixel}" opacity=".55"/>
 <g transform="translate(126 139) scale(3.3)" shape-rendering="crispEdges"><g>${frame}${ranger(p)}</g></g>
 <rect x="421" y="92" width="449" height="183" rx="12" fill="${p.panel}" stroke="${p.edge}"/>
 <path d="M438 129h414" stroke="${p.edge}"/>
 <g font-family="monospace">
  <text x="440" y="117" fill="${p.muted}" font-size="12" letter-spacing="1.8">TRILHA DE COMMITS</text>
  ${tiles}${staticOnly?'':motion}
  <text x="440" y="300" fill="${p.muted}" font-size="12">06 commits do acervo · grade ilustrativa</text>
  <text x="32" y="74" fill="${p.muted}" font-size="13" letter-spacing="2.1">NECKERMEN / PESQUISA INDEPENDENTE</text>
  <text x="32" y="319" fill="${p.muted}" font-size="11" letter-spacing="1.6">MATEMÁTICA  ·  ALGORITMOS  ·  CIÊNCIA DA COMPUTAÇÃO</text>
 </g>
 <text x="30" y="49" font-family="system-ui,sans-serif" font-weight="850" font-size="36" fill="${p.ink}">Commit Frontier</text>
 <text x="868" y="46" font-family="monospace" font-size="13" fill="${p.muted}" text-anchor="end">01 / PERFIL</text>
</g>
<rect x="1" y="1" width="898" height="337" rx="17" fill="none" stroke="${p.edge}"/>
</svg>\n`;
}
for(const [theme,p] of Object.entries(themes)){
  writeFileSync(join(out,'frontier-'+theme+'.svg'),build(p));
  writeFileSync(join(out,'frontier-'+theme+'-still.svg'),build(p,true));
}
function card(n,label,desc,tag,c,icon){
return `<svg xmlns="http://www.w3.org/2000/svg" width="416" height="132" viewBox="0 0 416 132" role="img" aria-label="${label}">
 <rect x="1" y="1" width="414" height="130" rx="13" fill="#211b2d" stroke="#6d5369"/>
 <path d="M20 100h376" stroke="#514056"/>
 <rect x="20" y="21" width="48" height="48" rx="8" fill="#32273d" stroke="#6d5369"/>
 <path d="${icon}" fill="none" stroke="${c}" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"/>
 <text x="84" y="37" fill="${c}" font-family="monospace" font-size="11" letter-spacing="1.25">${n} / ${tag}</text>
 <text x="84" y="63" fill="#fff1df" font-family="system-ui,sans-serif" font-size="23" font-weight="730">${label}</text>
 <text x="20" y="88" fill="#d2bec9" font-family="system-ui,sans-serif" font-size="14">${desc}</text>
 <text x="20" y="119" fill="#d2bec9" font-family="monospace" font-size="10" letter-spacing="1">ABRIR / OPEN</text>
 <path d="M383 115h12m-5-5 5 5-5 5" stroke="${c}" stroke-width="1.5" fill="none"/>
</svg>\n`;
}
writeFileSync(join(out,'card-archive.svg'),card('01','Neckermen Research','Estudos públicos, evidências e como reproduzir.','ACERVO','#ffd179','M34 37h20v17H34zm-2-5h24v5H32zm8 11h8'));
writeFileSync(join(out,'card-profile.svg'),card('02','Bastidores do perfil','Arte em SVG e código que gera a animação.','CÓDIGO','#72edcc','m39 38-7 7 7 7m10-14 7 7-7 7m-3-17-4 20'));
