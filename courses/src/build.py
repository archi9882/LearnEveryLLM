"""課程頁產生器：python3 -I build.py <課程模組路徑> <輸出 html>
課程模組定義 C = dict(code, title, subject, lede, search, book, chapters=[...], sources=[...])
chapter = dict(id, code, title, book, goals=[...], parts=[(小節標題, [blocks])], keys=[...], quiz=[(題目, [選項], 正確索引, 解析)])
block: ('p',html) ('ul',[html]) ('tbl',[表頭],[[列]]) ('steps',[(t,d)]) ('cards',[(t,d)]) ('vs',(左標,左),(右標,右)) ('tip',html) ('mm',html)
"""
import sys, runpy, html, json

PORTAL = 'https://claude.ai/artifact/4dG7oN5y11CA7FeytkoPm6'
MM = 'https://claude.ai/artifact/CzMj9z639Y8LSC448jLLeE'

CSS = r"""
:root{color-scheme:light dark;
--bg:light-dark(#f5f5ed,#16160f);--card:light-dark(#ffffff,#22221a);--ink:light-dark(#1b1b16,#efefe4);--mute:light-dark(#5d5d52,#b0b0a2);
--teal:light-dark(#0d7680,#4fb3bb);--claret:light-dark(#990f3d,#ec6b93);--line:light-dark(#dcdccd,#3a3a2e);--tealbg:light-dark(#d9eeee,#173a3c);--clbg:light-dark(#f4dbe3,#4a1d2c);--warn:light-dark(#fff1c2,#4a3d12);--ochre:light-dark(#8a5a00,#e0b24f)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.75 "Libre Franklin","Noto Sans TC",system-ui,sans-serif;overflow-x:clip}
.scroll{overflow-x:auto}.scroll a{flex:none}code{overflow-wrap:anywhere}html{scroll-padding-top:72px;scroll-behavior:smooth}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
.w{max-width:1240px;margin:0 auto;padding:0 20px}
h1{font:900 clamp(32px,5vw,52px)/1.08 "Noto Sans TC","Libre Franklin",sans-serif;margin:6px 0 12px}
h2{font:900 clamp(26px,3.4vw,36px)/1.15 "Noto Sans TC",sans-serif;margin:0 0 8px}
h3{font:700 21px/1.35 "Noto Sans TC",sans-serif;margin:30px 0 10px}
h4{font:700 16.5px/1.4 "Noto Sans TC",sans-serif;margin:0 0 4px}
p{margin:0 0 12px;max-width:72ch}
a{color:var(--teal)}
:focus-visible{outline:3px solid var(--claret);outline-offset:2px}
header.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 20px;max-width:1240px;margin:0 auto;flex-wrap:wrap}
header.top .brand{font:900 19px "Noto Sans TC",sans-serif;color:var(--ink);text-decoration:none}
header.top .lk{display:flex;gap:4px;flex-wrap:wrap}
header.top .lk a{color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;padding:10px 12px;border-radius:8px}
header.top .lk a:hover,header.top .lk a:focus-visible{background:var(--card)}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:32px;align-items:center;padding-block:14px 40px}
@media(max-width:860px){.hero{grid-template-columns:minmax(0,1fr)}}
.crumb{font:800 14px "Libre Franklin","Noto Sans TC";color:var(--claret)}
.lede{font-size:18px;max-width:54ch}
.kpis{display:flex;flex-wrap:wrap;gap:22px;margin:18px 0 8px}
.kpis div{font-size:14px;color:var(--mute)}
.kpis b{display:block;font:800 34px/1 "Libre Franklin",sans-serif;color:var(--ink)}
.prog{height:10px;background:var(--line);border-radius:99px;overflow:hidden;max-width:420px}
.prog i{display:block;height:100%;background:var(--claret);width:0;transition:width .3s}
.chmap{display:grid;gap:10px;counter-reset:c}
.chmap a{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:14px;align-items:center;background:var(--card);border-radius:12px;padding:16px 18px;text-decoration:none;color:var(--ink);border-inline-start:6px solid var(--teal)}
.chmap a:nth-child(2n){border-inline-start-color:var(--claret)}
.chmap a:hover,.chmap a:focus-visible{background:var(--tealbg)}
.chmap .no{font:800 30px/1 "Libre Franklin";color:var(--teal)}
.chmap a:nth-child(2n) .no{color:var(--claret)}
.chmap b{display:block;font:700 18px/1.3 "Noto Sans TC"}
.chmap small{color:var(--mute);font-size:13.5px}
.chmap .ck{font-size:13px;font-weight:700;color:var(--mute)}
.chmap .ck.on{color:var(--teal)}
nav.scroll{display:flex;gap:6px;padding:10px 20px;border-block:1px solid var(--line);background:var(--bg);white-space:nowrap}
nav.scroll a{text-decoration:none;color:var(--ink);padding:8px 12px;border-radius:99px;font-weight:600;font-size:14px}
nav.scroll a:hover,nav.scroll a:focus-visible{background:var(--tealbg)}
@media(min-width:900px){nav.scroll{position:sticky;top:0;z-index:5;justify-content:center}}
section.ch{padding:48px 0;border-bottom:1px solid var(--line)}
.chhead{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 18px;align-items:end;margin-bottom:16px}
.chhead .code{font:800 14px "Libre Franklin";color:var(--claret)}
.chhead .bk{font-size:13.5px;color:var(--mute);border:1px solid var(--line);border-radius:6px;padding:2px 8px;white-space:nowrap}
.goals{background:var(--tealbg);border-radius:10px;padding:14px 18px;margin:8px 0 6px;max-width:900px}
.goals h4{color:var(--teal)}
.goals ul{margin:0;padding-inline-start:20px}
.body{max-width:900px}
.body ul,.body ol{padding-inline-start:22px;margin:0 0 14px;max-width:72ch}
.body li{margin-bottom:4px}
table{border-collapse:collapse;width:100%;font-size:15px;background:var(--card);border-radius:10px;margin:6px 0 16px}
th,td{padding:9px 11px;text-align:start;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:13.5px;color:var(--mute);font-weight:700;background:var(--bg)}
td:first-child{font-weight:600}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:10px;margin:8px 0 16px;counter-reset:s;max-width:none}
.steps div{background:var(--card);border-radius:10px;padding:14px;border-top:4px solid var(--teal);font-size:15px}
.steps div h4::before{counter-increment:s;content:counter(s) "　";color:var(--claret);font-family:"Libre Franklin"}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px;margin:8px 0 16px}
.cards div{background:var(--card);border-radius:10px;padding:14px 16px;font-size:15px}
.cards h4{color:var(--teal)}
.vs{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;margin:8px 0 16px}
.vs div{background:var(--card);border-radius:10px;padding:14px 16px;font-size:15px;border-top:4px solid var(--teal)}
.vs div+div{border-top-color:var(--claret)}
@media(max-width:600px){.vs{grid-template-columns:minmax(0,1fr)}}
.tip{background:var(--warn);border-radius:10px;padding:12px 16px;font-size:15.5px;margin:6px 0 16px;max-width:900px}
.tip b:first-child{color:var(--ochre)}
.mmref{background:var(--clbg);border-radius:10px;padding:12px 16px;font-size:15px;margin:6px 0 16px;max-width:900px}
.keys{background:var(--card);border-radius:12px;padding:18px 20px;margin:26px 0 10px;border:2px solid var(--claret);max-width:900px}
.keys h4{color:var(--claret);font-size:18px;margin-bottom:8px}
.keys ul{margin:0;padding-inline-start:20px}
.quiz{margin-top:24px;max-width:900px}
.quiz>h4{font-size:18px;margin-bottom:10px}
.q{background:var(--card);border-radius:12px;padding:16px 18px;margin-bottom:12px}
.q p{font-weight:600;white-space:pre-wrap}
.q label{display:flex;gap:10px;align-items:flex-start;padding:8px 10px;border-radius:8px;cursor:pointer;min-height:44px;font-size:15.5px}
.q label:hover{background:var(--bg)}
.q input{margin-top:6px;width:18px;height:18px;accent-color:var(--teal);flex:none}
.q label.right{background:var(--tealbg)}
.q label.wrong{background:var(--clbg)}
.q .ex{display:none;margin-top:8px;padding:10px 12px;border-inline-start:4px solid var(--teal);background:var(--bg);font-size:15px;border-radius:0 8px 8px 0}
.q.done .ex{display:block}
.chfoot{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:18px;max-width:900px}
.done{display:flex;align-items:center;gap:8px;font-weight:700;min-height:44px;cursor:pointer}
.done input{width:22px;height:22px;accent-color:var(--claret)}
.score{font-size:14px;color:var(--mute)}
pre.code{background:light-dark(#1b1b16,#0c0c08);color:#efefe4;border-radius:10px;padding:14px 16px;font:14px/1.6 ui-monospace,Menlo,Consolas,monospace;margin:6px 0 16px;max-width:900px;overflow-x:auto}
pre.code code{overflow-wrap:normal;white-space:pre}
.src{font-size:14px;padding-inline-start:20px}
.src li{margin-bottom:6px}
footer{padding:30px 0 50px;color:var(--mute);font-size:14px}
.next{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:8px;background:var(--teal);color:#fff;text-decoration:none;font-weight:600}
@media(max-width:600px){table{font-size:13.5px}}
"""

JS = r"""
{
const KEY='aiap-mid-ch-'+document.body.dataset.course;
let st={};try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
const chs=[...document.querySelectorAll('section.ch')];
function upd(){
 let n=0;
 chs.forEach(c=>{const on=!!st[c.id];if(on)n++;
  const cb=c.querySelector('.done input');if(cb)cb.checked=on;
  const m=document.querySelector('.chmap a[href="#'+c.id+'"] .ck');if(m){m.textContent=on?'已讀完':'未讀';m.classList.toggle('on',on)}});
 document.getElementById('kdone').textContent=n;
 document.getElementById('pbar').style.width=(100*n/chs.length)+'%';
}
document.addEventListener('change',e=>{
 const t=e.target;
 if(t.matches('.done input')){const id=t.closest('section.ch').id;if(t.checked)st[id]=1;else delete st[id];save();upd();return}
 if(t.matches('.q input')){
  const q=t.closest('.q');if(q.classList.contains('done'))return;
  q.classList.add('done');
  const ok=+q.dataset.a;
  q.querySelectorAll('label').forEach((l,i)=>{if(i===ok)l.classList.add('right');else if(l.contains(t))l.classList.add('wrong');l.querySelector('input').disabled=true});
  const sec=q.closest('section.ch'),qs=[...sec.querySelectorAll('.q')],dn=qs.filter(x=>x.classList.contains('done'));
  const right=dn.filter(x=>x.querySelector('label.right input').checked).length;
  sec.querySelector('.score').textContent=`本章練習：答對 ${right}／${qs.length} 題`+(dn.length<qs.length?`（尚有 ${qs.length-dn.length} 題）`:'');
 }
});
document.querySelectorAll('.reset').forEach(b=>b.addEventListener('click',()=>{
 const sec=b.closest('section.ch');
 sec.querySelectorAll('.q').forEach(q=>{q.classList.remove('done');q.querySelectorAll('label').forEach(l=>{l.classList.remove('right','wrong');const i=l.querySelector('input');i.disabled=false;i.checked=false})});
 sec.querySelector('.score').textContent='';
}));
upd();
}
"""

def blk(b):
    t = b[0]
    if t == 'p': return f'<p>{b[1]}</p>'
    if t == 'ul': return '<ul>' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ul>'
    if t == 'ol': return '<ol>' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ol>'
    if t == 'tbl':
        h = ''.join(f'<th>{x}</th>' for x in b[1])
        r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in b[2])
        return f'<div class="scroll"><table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'
    if t == 'steps': return '<div class="steps">' + ''.join(f'<div><h4>{a}</h4>{d}</div>' for a, d in b[1]) + '</div>'
    if t == 'cards': return '<div class="cards">' + ''.join(f'<div><h4>{a}</h4>{d}</div>' for a, d in b[1]) + '</div>'
    if t == 'vs': return f'<div class="vs"><div><h4>{b[1][0]}</h4>{b[1][1]}</div><div><h4>{b[2][0]}</h4>{b[2][1]}</div></div>'
    if t == 'tip': return f'<div class="tip"><b>考點提醒　</b>{b[1]}</div>'
    if t == 'code': return f'<pre class="code"><code>{html.escape(b[1])}</code></pre>'
    if t == 'mm': return f'<div class="mmref"><b>延伸閱讀　</b>{b[1]}請見跨課程專題 <a href="{MM}">模型分類矩陣</a>。</div>'
    raise ValueError(t)

def build(C):
    chs = C['chapters']
    nparts = sum(len(c['parts']) for c in chs)
    nq = sum(len(c['quiz']) for c in chs)
    chmap = ''.join(f'<a href="#{c["id"]}"><span class="no">{i+1}</span><span><b>{c["title"]}</b><small>{c["code"]}{"・課本 "+c["book"] if c.get("book") else ""}</small></span><span class="ck">未讀</span></a>' for i, c in enumerate(chs))
    nav = ''.join(f'<a href="#{c["id"]}">{c["code"]} {c["short"]}</a>' for c in chs) + '<a href="#sources">來源</a>'
    secs = []
    for i, c in enumerate(chs):
        body = ''
        for (pt, bl) in c['parts']:
            body += f'<h3>{pt}</h3>' + ''.join(blk(b) for b in bl)
        goals = ''.join(f'<li>{g}</li>' for g in c['goals'])
        keys = ''.join(f'<li>{k}</li>' for k in c['keys'])
        qz = ''
        for qi, (qq, opts, a, ex) in enumerate(c['quiz']):
            name = f'{c["id"]}q{qi}'
            ol = ''.join(f'<label><input type="radio" name="{name}">{"ABCD"[j]}. {o}</label>' for j, o in enumerate(opts))
            qz += f'<div class="q" data-a="{a}"><p>{qi+1}. {qq}</p>{ol}<div class="ex"><b>答案 {"ABCD"[a]}</b>　{ex}</div></div>'
        nxt = f'<a class="next" href="#{chs[i+1]["id"]}">下一章：{chs[i+1]["title"]}</a>' if i + 1 < len(chs) else f'<a class="next" href="{PORTAL}">回課程總覽</a>'
        secs.append(f'''<section class="ch" id="{c["id"]}"><div class="w">
<div class="chhead"><div><div class="code">{c["code"]}・第 {i+1} 章</div><h2>{c["title"]}</h2></div>{"<span class=\"bk\">對照課本 "+c["book"]+"</span>" if c.get("book") else ""}</div>
<div class="goals"><h4>學完這章你能</h4><ul>{goals}</ul></div>
<div class="body">{body}</div>
<div class="keys"><h4>考點速記</h4><ul>{keys}</ul></div>
<div class="quiz"><h4>情境練習題</h4>{qz}<div class="chfoot"><span class="score"></span><button type="button" class="reset" style="font:600 15px 'Noto Sans TC';min-height:44px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer">重做本章練習</button></div></div>
<div class="chfoot"><label class="done"><input type="checkbox">本章已讀完</label>{nxt}</div>
</div></section>''')
    src = ''.join(f'<li>{s}</li>' for s in C['sources'])
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{C["title"]}</title>
<meta name="claude:search" content="{html.escape(C["search"])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body data-course="{C["code"]}">
<header class="top"><a class="brand" href="{PORTAL}">AI 應用規劃師・中級課程</a>
<nav class="lk" aria-label="主要"><a href="{PORTAL}">課程總覽</a><a href="#top">本課章節</a><a href="#sources">來源</a></nav></header>
<div class="w hero" id="top">
<div>
<div class="crumb">{C["subject"]}・{C["code"]}</div>
<h1>{C["title"]}</h1>
<p class="lede">{C["lede"]}</p>
<div class="kpis"><div><b>{len(chs)}</b>章</div><div><b>{nparts}</b>個小節</div><div><b>{nq}</b>題情境練習</div><div><b id="kdone">0</b>章已讀完</div></div>
<div class="prog" aria-hidden="true"><i id="pbar"></i></div>
</div>
<div class="chmap">{chmap}</div>
</div>
<nav class="scroll" aria-label="章節">{nav}</nav>
{''.join(secs)}
<section id="sources" style="padding:44px 0"><div class="w">
<h2>來源</h2>
<ol class="src">{src}</ol>
</div></section>
<footer><div class="w">本課程為讀書筆記與教學整理，非官方教材；評鑑範圍以 iPAS 官方最新簡章為準。<a href="{PORTAL}">回課程總覽</a></div></footer>
<script>{JS}</script>
</body>
</html>'''

if __name__ == '__main__':
    C = runpy.run_path(sys.argv[1])['C']
    open(sys.argv[2], 'w').write(build(C))
    print('ok', len(open(sys.argv[2]).read()))
