{
const D=__DATA__,O=__OPTS__;
const svg=document.getElementById('atl-svg'),panel=document.getElementById('atl-panel'),cat=document.getElementById('atl-cat'),q=document.getElementById('atl-q'),tagBox=document.getElementById('atl-tags');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const byId=Object.fromEntries(D.nodes.map(n=>[n.id,n]));
const NB={};D.nodes.forEach(n=>NB[n.id]=[]);
D.edges.forEach(e=>{NB[e.a].push({id:e.b,why:e.why});NB[e.b].push({id:e.a,why:e.why})});
const ORD={node:0,exam:1,horizon:2},RAD={exam:12,node:17,horizon:8};
const KIND={exam:'考綱原點',node:'已展開節點',horizon:'地平線：尚未展開'};
const href=n=>n.kind==='node'&&O.local&&n.batch===O.local?'#'+n.id:n.url;
let view='focus',cur=byId[O.start]?O.start:D.nodes.find(n=>n.kind==='node').id,zoom=1,pan=[0,0],query='';
const tags=new Set(),openG={};
try{const v=localStorage.getItem('aiap-atlas-view');if(v==='full'||v==='focus')view=v}catch(e){}
const filtering=()=>tags.size>0||query!=='';
function match(n){
 if(tags.size&&!n.tags.some(t=>tags.has(t)))return false;
 if(!query)return true;
 return (n.title+' '+n.label+' '+n.text+' '+n.tags.join(' ')).toLowerCase().includes(query);
}
function layout(){
 const P={};
 if(view==='full'){
  const R={exam:.28,node:.6,horizon:.92};
  D.nodes.forEach(n=>{const a=n.fa*Math.PI/180,r=R[n.kind];P[n.id]=[500+470*r*Math.cos(a),350+318*r*Math.sin(a)]});
 }else{
  P[cur]=[500,350];
  const ns=NB[cur].slice().sort((a,b)=>ORD[byId[a.id].kind]-ORD[byId[b.id].kind]),n=ns.length,two=n>12;
  ns.forEach((x,i)=>{const a=i/n*2*Math.PI-Math.PI/2,r=two&&i%2?.62:1;P[x.id]=[500+390*r*Math.cos(a),350+265*r*Math.sin(a)]});
 }
 return P;
}
function applyZoom(){
 const z=view==='full'?zoom:1,p=view==='full'?pan:[0,0];
 svg.setAttribute('viewBox',`${500-500/z+p[0]} ${350-350/z+p[1]} ${1000/z} ${700/z}`);
}
function draw(){
 const P=layout(),near=new Set(NB[cur].map(x=>x.id).concat(cur)),f=filtering();
 let s='';
 if(view==='full')s+=[.28,.6,.92].map(r=>`<ellipse class="rr" cx="500" cy="350" rx="${470*r}" ry="${318*r}"/>`).join('')+'<text class="ctr" x="500" y="346">起點</text><text class="ctr" x="500" y="368">考綱</text>';
 s+=D.edges.filter(e=>P[e.a]&&P[e.b]).map(e=>`<line class="ed${e.a===cur||e.b===cur?' on':''}" x1="${P[e.a][0]}" y1="${P[e.a][1]}" x2="${P[e.b][0]}" y2="${P[e.b][1]}"/>`).join('');
 s+=D.nodes.filter(n=>P[n.id]).map(n=>{
  let c='nd k-'+n.kind;const m=match(n);
  if(n.id===cur)c+=' sel';
  if(view==='full'){
   if(f?!m:!near.has(n.id))c+=' dim';
   if(n.kind==='horizon'&&zoom<1.6&&!near.has(n.id)&&!(f&&m))c+=' quiet';
  }else if(f&&!m&&n.id!==cur)c+=' dim';
  const [x,y]=P[n.id],r=n.id===cur&&view==='focus'?22:RAD[n.kind];
  return `<g class="${c}" data-id="${n.id}" tabindex="0" role="button" aria-label="${esc(n.title)}"><circle cx="${x}" cy="${y}" r="${r}"/><text x="${x}" y="${y+r+18}">${esc(view==='focus'&&n.id===cur?n.title:n.label)}</text></g>`;
 }).join('');
 svg.innerHTML=s;applyZoom();
 document.querySelectorAll('#atlas [data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view));
 document.querySelectorAll('#atlas [data-z]').forEach(b=>b.disabled=view!=='full');
}
function showPanel(){
 const n=byId[cur],ns=NB[cur].slice().sort((a,b)=>ORD[byId[a.id].kind]-ORD[byId[b.id].kind]);
 const ask=n.kind==='exam'?'':`<button type="button" class="atl-b atl-ask" data-ask="${n.kind}" data-id="${n.id}">${n.kind==='horizon'?'展開這個':'我想往這裡拓展'}</button>`;
 const go=n.url?`<a class="atl-go" href="${esc(href(n))}">${n.kind==='exam'?'回到考綱章節':href(n).startsWith('#')?'跳到這個節點':'進入節點'}</a>`:'';
 panel.innerHTML=`<div class="k k-${n.kind}">${KIND[n.kind]}</div><h3>${esc(n.title)}</h3><p>${esc(n.text)}</p><div class="atl-acts">${go}${ask}</div><div class="askbox" hidden></div>
<ul>${ns.map(x=>`<li><button type="button" data-to="${x.id}"><b>${esc(byId[x.id].title)}</b>　${esc(x.why)}</button></li>`).join('')}</ul>
<div class="atl-legend"><span><i style="background:var(--ochre)"></i>考綱原點</span><span><i style="background:var(--teal)"></i>已展開節點</span><span><i style="border:1.5px dashed var(--mute)"></i>地平線</span><span>共 ${ns.length} 個相鄰概念</span></div>`;
}
function sel(id){if(!byId[id])return;cur=id;draw();showPanel()}
function card(n){
 const h=href(n);
 return `<div class="atl-card${n.kind==='horizon'?' hz':''}">${h?`<a class="t" href="${esc(h)}">${esc(n.title)}</a>`:`<b>${esc(n.title)}</b>`}<p>${esc(n.text)}</p>
<div class="tg">${n.tags.map(t=>`<span>${esc(t)}</span>`).join('')}</div><button type="button" data-to="${n.id}" data-scroll="1">在星圖上看</button></div>`;
}
function showCat(){
 if(!cat)return;
 const f=filtering(),groups=D.batches.map(b=>({k:b.id,t:'第 '+(D.batches.indexOf(b)+1)+' 圈：'+b.title,sub:b.blurb,url:b.url,items:D.nodes.filter(n=>n.batch===b.id)}));
 groups.push({k:'hz',t:'地平線',sub:'只標名字和一句話，等待展開的概念',items:D.nodes.filter(n=>n.kind==='horizon')});
 groups.push({k:'exam',t:'考綱原點',sub:'星圖上發亮的考綱章節',items:D.nodes.filter(n=>n.kind==='exam')});
 let total=0;
 const html=groups.map((g,i)=>{
  const items=g.items.filter(match);total+=items.length;
  if(f&&!items.length)return '';
  const open=f?true:(g.k in openG?openG[g.k]:false);
  return `<details data-g="${g.k}"${open?' open':''}><summary>${esc(g.t)}<small>${items.length} 個・${esc(g.sub)}</small>${g.url?`<a href="${esc(g.url)}">進入這一圈</a>`:''}</summary><div class="atl-grid">${items.map(card).join('')}</div></details>`;
 }).join('');
 cat.innerHTML=html||'';
 if(!total)cat.innerHTML='<p class="atl-empty">沒有符合的節點。試試別的關鍵字，或取消標籤篩選。</p>';
}
function refresh(){draw();showCat()}
if(tagBox)tagBox.innerHTML=D.tags.map(t=>`<button type="button" aria-pressed="false" data-tag="${esc(t)}">${esc(t)}</button>`).join('');
svg.addEventListener('click',e=>{if(moved)return;const g=e.target.closest('.nd');if(g)sel(g.dataset.id)});
svg.addEventListener('keydown',e=>{const g=e.target.closest('.nd');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();sel(g.dataset.id);const k=svg.querySelector(`.nd[data-id="${cur}"]`);if(k)k.focus()}});
document.getElementById('atlas').addEventListener('click',e=>{
 const t=e.target.closest('button');if(!t)return;
 if(t.dataset.to){sel(t.dataset.to);if(t.dataset.scroll)svg.scrollIntoView({block:'center',behavior:'smooth'});return}
 if(t.dataset.view){view=t.dataset.view;try{localStorage.setItem('aiap-atlas-view',view)}catch(err){}draw();return}
 if(t.dataset.z){const z=+t.dataset.z;if(z){zoom=Math.min(4,Math.max(1,zoom*z))}else{zoom=1;pan=[0,0]}draw();return}
 if(t.dataset.tag){const v=t.dataset.tag;if(tags.has(v))tags.delete(v);else tags.add(v);t.setAttribute('aria-pressed',tags.has(v));refresh();return}
});
if(cat)cat.addEventListener('toggle',e=>{const d=e.target;if(d.dataset&&d.dataset.g&&!filtering())openG[d.dataset.g]=d.open},true);
if(q){
 q.addEventListener('input',()=>{query=q.value.trim().toLowerCase();refresh()});
 q.addEventListener('keydown',e=>{if(e.key!=='Enter')return;e.preventDefault();const m=D.nodes.filter(match).sort((a,b)=>ORD[a.kind]-ORD[b.kind])[0];if(m)sel(m.id)});
}
let drag=null,moved=false;
svg.addEventListener('pointerdown',e=>{moved=false;if(view!=='full'||zoom===1||e.target.closest('.nd'))return;drag=[e.clientX,e.clientY];svg.setPointerCapture(e.pointerId)});
svg.addEventListener('pointermove',e=>{if(!drag)return;const k=1000/zoom/svg.clientWidth;pan[0]-=(e.clientX-drag[0])*k;pan[1]-=(e.clientY-drag[1])*k;drag=[e.clientX,e.clientY];moved=true;applyZoom()});
svg.addEventListener('pointerup',()=>{drag=null;setTimeout(()=>{moved=false},0)});
document.addEventListener('click',async e=>{
 const b=e.target.closest('button[data-ask]');if(!b)return;
 const n=byId[b.dataset.id],tpl=D.ask[b.dataset.ask==='horizon'?'horizon':'node'];if(!n||!tpl)return;
 const text=tpl.replace(/\{title\}/g,n.title).replace(/\{id\}/g,n.id);
 const box=b.closest('section,.atl-panel').querySelector('.askbox');
 let ok=false;try{await navigator.clipboard.writeText(text);ok=true}catch(err){}
 box.hidden=false;
 box.innerHTML=`<p class="askmsg">${ok?'已複製下面這段提問，貼到和 Claude 的對話裡就能開始。':'瀏覽器不允許自動複製，請選取下面這段文字後複製。'}</p><textarea class="asktxt" readonly rows="4" aria-label="提問文字"></textarea>`;
 const t=box.querySelector('textarea');t.value=text;if(!ok){t.focus();t.select()}
});
sel(cur);showCat();
}
