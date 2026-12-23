"""漣漪學習節點頁產生器。
python3 -I ripple_build.py <內容模組 batch1.py> <輸出 html> <地圖資料 json> [節點頁網址]
會實際執行每個範例（含各種參數組合）與每題練習的起始碼和解答，結果不符就中止。"""
import sys, os, re, json, html, runpy, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
B = runpy.run_path(os.path.join(HERE, '..', 'build.py'), run_name='lib')
CSS0, blk0, PORTAL = B['CSS'], B['blk'], B['PORTAL']
PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/'
COLAB = 'https://colab.research.google.com/'

def run_py(code, python='python3', iso=True):
    args = [python] + (['-I'] if iso else []) + ['-c', code]
    p = subprocess.run(args, capture_output=True, text=True, timeout=120, cwd='/tmp')
    return (p.stdout + p.stderr).rstrip()

def set_knobs(code, kv):
    for k, v in kv.items():
        code, n = re.subn(rf'^({k} = )(.*?)(\s+#.*)?$', lambda m: m.group(1) + v + (m.group(3) or ''), code, count=1, flags=re.M)
        assert n == 1, k
    return code

def check_light(N):
    ex = N['example']
    ex['src'] = open(os.path.join(HERE, 'code', ex['file'])).read()
    ex['out'] = run_py(ex['src'])
    if N.get('colab'):
        c = N['colab']
        c['src'] = open(os.path.join(HERE, 'code', c['file'])).read()
        c['out'] = run_py(c['src'], iso=False)

def check(N):
    ex = N['example']
    src = open(os.path.join(HERE, 'code', ex['file'])).read()
    ex['src'] = src
    ex['out'] = run_py(src)
    assert 'Traceback' not in ex['out'], ex['out']
    for kv, expects in ex.get('variants', []):
        o = run_py(set_knobs(src, kv))
        for e in expects:
            assert e in o, (N['id'], kv, e, o)
    for k, opts in ex['knobs']:
        cur = re.search(rf'^{k} = (.*?)(\s+#.*)?$', src, re.M).group(1)
        assert cur in opts, (k, cur, opts)
    if N.get('colab'):
        c = N['colab']
        c['src'] = open(os.path.join(HERE, 'code', c['file'])).read()
        c['out'] = run_py(c['src'], iso=False)
        assert 'Traceback' not in c['out'], c['out']
    for x in N['exercises']:
        ok = run_py(x['solution'] + '\n' + x['test'])
        assert '✅' in ok, (N['id'], x['title'], ok)
        bad = run_py(x['starter'] + '\n' + x['test'])
        assert '✅' not in bad, (N['id'], x['title'], '起始碼不該通過')

CSS = CSS0 + r"""
.hero{grid-template-columns:minmax(0,4fr) minmax(0,7fr)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.chips a{font-size:14px;text-decoration:none;color:var(--ink);background:var(--tealbg);border-radius:99px;padding:6px 12px;font-weight:600}
.chips a b{color:var(--teal);margin-inline-end:6px;font-family:"Libre Franklin"}
.hook{background:var(--clbg);border-radius:14px;padding:20px 22px;margin:14px 0 8px;max-width:900px}
.hook h3{margin-top:0;color:var(--claret)}
.tagline{font-size:18px;color:var(--mute);max-width:60ch;margin:4px 0 0}
.lab{background:var(--card);border-radius:14px;padding:18px;margin:10px 0 18px;max-width:1000px}
.lab h4{font-size:18px}
.knobs{display:flex;flex-wrap:wrap;gap:10px 18px;margin:8px 0 10px}
.knobs label{display:flex;align-items:center;gap:8px;font:600 14px ui-monospace,Menlo,monospace}
select,button.b{font:600 15px "Noto Sans TC",sans-serif;min-height:44px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
button.b.pri{background:var(--teal);color:light-dark(#fff,#16160f);border-color:var(--teal)}
.next{color:light-dark(#fff,#16160f)}
button.b:disabled{opacity:.6;cursor:wait}
textarea.ed{width:100%;font:14px/1.6 ui-monospace,Menlo,Consolas,monospace;background:light-dark(#1b1b16,#0c0c08);color:#efefe4;border:0;border-radius:10px;padding:14px 16px;resize:vertical;tab-size:4;white-space:pre;overflow:auto}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.bar .st{font-size:14px;color:var(--mute)}
.outl{font-size:13.5px;font-weight:700;color:var(--mute);margin:10px 0 4px}
pre.out{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:12px 14px;font:13.5px/1.55 ui-monospace,Menlo,monospace;white-space:pre-wrap;margin:0;max-height:420px;overflow:auto}
pre.out.pass{border-color:var(--teal);background:var(--tealbg)}
pre.out.fail{border-color:var(--claret);background:var(--clbg)}
.ex3{display:grid;gap:14px;margin:8px 0 18px;max-width:1000px}
.exer{background:var(--card);border-radius:14px;padding:16px 18px;border-inline-start:6px solid var(--teal)}
.exer:nth-child(2){border-inline-start-color:var(--ochre)}.exer:nth-child(3){border-inline-start-color:var(--claret)}
.exer .lv{font:800 13px "Noto Sans TC";color:var(--mute)}
.exer.ok .lv::after{content:"　已通過";color:var(--teal)}
details{margin:6px 0}
summary{cursor:pointer;font-weight:600;min-height:32px}
.conf{display:inline-block;font-size:12.5px;font-weight:700;border-radius:99px;padding:2px 10px;margin-top:6px;background:var(--warn)}
.conf.hi{background:var(--tealbg);color:var(--teal)}.conf.no{background:var(--clbg);color:var(--claret)}
.exits{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:10px;margin:8px 0}
.exits a,.exits div{display:block;background:var(--card);border-radius:10px;padding:12px 14px;text-decoration:none;color:var(--ink);font-size:15px}
.exits a:hover,.exits a:focus-visible{background:var(--tealbg)}
.exits b{display:block;color:var(--teal)}
.exits .hz b{color:var(--ochre)}
.exits small{color:var(--mute);display:block;margin-top:4px}
.hero .atl-main{grid-template-columns:minmax(0,1fr)}
.askbox{max-width:900px;margin-top:10px}
.ring{font:800 14px "Libre Franklin","Noto Sans TC";color:var(--claret)}

.dig{list-style:none;padding:0;margin:8px 0 16px;max-width:900px}
.dig li{background:var(--card);border-radius:10px;padding:10px 14px;margin:0 0 6px;margin-inline-start:calc(var(--d) * 14px);border-inline-start:4px solid var(--ochre)}
.dig li b{color:var(--ochre);margin-inline-end:6px}
.dig .dref{display:inline-block;font-size:13px;font-weight:700;margin-inline-start:6px;color:var(--teal)}
.dig span.dref{color:var(--mute)}
.need{background:var(--clbg);border-radius:10px;padding:12px 16px;max-width:900px;margin:8px 0}
.need b:first-child{color:var(--claret)}
.tl{list-style:none;padding:0;margin:10px 0;max-width:900px;border-inline-start:3px solid var(--line)}
.tl li{display:grid;grid-template-columns:5.5em minmax(0,1fr) auto;gap:4px 12px;padding:8px 12px}
.tl .yr{font:800 15px "Libre Franklin","Noto Sans TC";color:var(--mute)}
.tl .mk{font-size:12.5px;font-weight:700;border-radius:99px;padding:2px 10px;align-self:start;white-space:nowrap}
.tl li.push .mk{background:var(--tealbg);color:var(--teal)}
.tl li.hit .mk{background:var(--clbg);color:var(--claret)}
.tl li.root .mk{background:var(--warn);color:var(--ochre)}
@media(max-width:600px){.tl li{grid-template-columns:minmax(0,1fr)}}
.vtabs{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0 6px}
.vtabs a{flex:1 1 200px;min-height:56px;display:flex;flex-direction:column;justify-content:center;padding:8px 16px;border-radius:12px;background:var(--card);color:var(--ink);text-decoration:none;font:800 17px "Noto Sans TC",sans-serif}
.vtabs a small{font:500 13px "Noto Sans TC",sans-serif;color:var(--mute)}
.vtabs a[aria-selected=true]{background:var(--teal);color:light-dark(#fff,#16160f)}
.vtabs a[aria-selected=true] small{color:inherit;opacity:.85}
.vsec{background:var(--card);border-radius:14px;padding:16px 20px;margin:0 0 14px;max-width:1000px}
.vsec h3{margin:0 0 8px;font-size:18px}
.vsec h3 a{color:var(--ink);text-decoration:none}.vsec h3 a:hover{color:var(--teal)}
@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7.5em}.stack td::before{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;color:var(--mute);font-size:13px;font-weight:700}.stack td:first-child{padding-inline-start:0;font-size:16px}.stack td:first-child::before{display:none}}
"""

JS = r"""
{
const PY='__PYODIDE__';
let pyP=null;
function loadPy(){
 if(!pyP)pyP=new Promise((res,rej)=>{const s=document.createElement('script');s.src=PY+'pyodide.js';
  s.onload=()=>loadPyodide({indexURL:PY}).then(res,rej);s.onerror=()=>{pyP=null;rej(new Error('Python 環境載入失敗，請檢查網路後再試'))};document.head.appendChild(s)});
 return pyP;
}
async function runPy(code){
 const py=await loadPy();const out=[];
 py.setStdout({batched:s=>out.push(s)});py.setStderr({batched:s=>out.push(s)});
 const g=py.globals.get('dict')();
 try{await py.runPythonAsync(code,{globals:g})}
 catch(e){const L=String(e.message||e).split('\n').filter(x=>x.trim());out.push('錯誤：'+(L[L.length-1]||e))}
 finally{g.destroy()}
 return out.join('\n');
}
let st={};try{st=JSON.parse(localStorage.getItem('aiap-ripple')||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem('aiap-ripple',JSON.stringify(st))}catch(e){}};
function upd(){
 document.querySelectorAll('.exer').forEach(x=>x.classList.toggle('ok',!!st[x.id]));
 const n=document.querySelectorAll('.exer.ok').length,t=document.querySelectorAll('.exer').length;
 document.getElementById('kpass').textContent=n;document.getElementById('pbar').style.width=(100*n/t)+'%';
 document.querySelectorAll('.chmap a').forEach(a=>{const sec=document.querySelector(a.getAttribute('href'));const k=sec.querySelectorAll('.exer.ok').length;const c=a.querySelector('.ck');c.textContent=k+'／3 題';c.classList.toggle('on',k===3)});
}
async function busy(btn,stEl,fn){
 btn.disabled=true;const t0=btn.textContent;btn.textContent='執行中…';
 if(!window.loadPyodide)stEl.textContent='第一次執行要下載瀏覽器內的 Python（約 10 MB），請稍候。';
 try{await fn();stEl.textContent=''}catch(e){stEl.textContent=String(e.message||e)}
 btn.disabled=false;btn.textContent=t0;
}
document.addEventListener('keydown',e=>{
 if(e.key==='Tab'&&e.target.matches('textarea.ed')&&!e.shiftKey){e.preventDefault();const t=e.target,s=t.selectionStart;t.setRangeText('    ',s,t.selectionEnd,'end')}
});
document.addEventListener('change',e=>{
 const s=e.target;if(!s.matches('.knobs select'))return;
 const ed=s.closest('.lab').querySelector('textarea.ed'),k=s.dataset.k;
 ed.value=ed.value.replace(new RegExp('^('+k+' = )(.*?)(\\s+#.*)?$','m'),(m,a,b,c)=>a+s.value+(c||''));
});
document.addEventListener('click',async e=>{
 const b=e.target.closest('button[data-act]');if(!b)return;
 const box=b.closest('.lab,.exer'),ed=box.querySelector('textarea.ed'),out=box.querySelector('pre.out'),lb=box.querySelector('.outl'),stEl=box.querySelector('.st');
 const act=b.dataset.act;
 if(act==='copy'){try{await navigator.clipboard.writeText(ed?ed.value:box.querySelector('pre.code').textContent);stEl.textContent='已複製，可貼到 Colab 的程式格執行。'}catch(err){stEl.textContent='瀏覽器不允許複製，請手動選取程式碼。'}return}
 if(act==='reset'){ed.value=ed.defaultValue;box.querySelectorAll('.knobs select').forEach(s=>s.value=s.dataset.v);return}
 if(act==='fill'){ed.value=box.querySelector('.sol').textContent;return}
 if(act==='run')await busy(b,stEl,async()=>{const o=await runPy(ed.value);out.textContent=o||'（沒有輸出）';out.className='out';lb.textContent='你的執行結果（瀏覽器內 Python）'});
 if(act==='check')await busy(b,stEl,async()=>{
  const o=await runPy(ed.value+'\n'+box.querySelector('.test').textContent);const ok=o.includes('✅');
  out.hidden=false;out.textContent=o||'（沒有輸出）';out.className='out '+(ok?'pass':'fail');
  if(ok){st[box.id]=1;save();upd()}
 });
});
upd();
}
"""

VJS = r"""
function showView(){var h=location.hash.slice(1),ok={'view-ripple':1,'view-dig':1,'view-collide':1},v=ok[h]?h:'view-ripple';document.querySelectorAll('.view').forEach(function(e){e.hidden=e.id!==v});document.querySelectorAll('.vtabs a').forEach(function(a){a.setAttribute('aria-selected',String(a.getAttribute('href')==='#'+v))});var el=h&&document.getElementById(h);if(!ok[h]&&el)el.scrollIntoView();else if(ok[h]){var t=document.querySelector('.vtabs');if(t)window.scrollTo(0,t.getBoundingClientRect().top+scrollY-8)}}
addEventListener('hashchange',showView);showView();
"""

def esc(s): return html.escape(s, quote=True)

def conf_cls(t):
    return 'hi' if t.startswith('可信度高') else 'no' if t.startswith('未確認') else ''

def render(NODES, HZ, MAPJS, B, k, REF=None):
    REF = REF or {}
    DIGS, COLS = {}, {}
    ids = {n['id'] for n in NODES}
    hzd = {h[0]: h for h in HZ}
    nq = sum(len(n['exercises']) for n in NODES)
    chmap = ''.join(f'<a href="#{n["id"]}"><span class="no">{i+1}</span><span><b>{n["title"]}</b><small>{"、".join(e[0] for e in n["exam"])}</small></span><span class="ck">0／3 題</span></a>' for i, n in enumerate(NODES))
    nav = ''.join(f'<a href="#{n["id"]}">{n["short"]}</a>' for n in NODES) + '<a href="#sources">來源</a>'
    secs = []
    for i, n in enumerate(NODES):
        ex = n['example']
        chips = ''.join(f'<a href="{u}"><b>{c}</b>{t}</a>' for c, t, u in n['exam'])
        body = ''.join(f'<h3>{pt}</h3>' + ''.join(blk(b) for b in bl) for pt, bl in n['concept'])
        knobs = ''.join(
            f'<label>{k}<select data-k="{k}" data-v="{esc(cur)}">' + ''.join(f'<option{" selected" if o == cur else ""}>{esc(o)}</option>' for o in opts) + '</select></label>'
            for k, opts in ex['knobs'] for cur in [re.search(rf'^{k} = (.*?)(\s+#.*)?$', ex['src'], re.M).group(1)])
        rows = ex['src'].count('\n') + 2
        lab = f'''<div class="lab"><h4>動手玩：{ex["file"]}</h4><p>{ex["intro"]}</p>
<div class="knobs">{knobs}</div>
<textarea class="ed" rows="{min(rows, 28)}" spellcheck="false" aria-label="範例程式，可以直接修改">{esc(ex["src"])}</textarea>
<div class="bar"><button type="button" class="b pri" data-act="run">在網頁執行</button><button type="button" class="b" data-act="copy">複製到 Colab</button><button type="button" class="b" data-act="reset">還原</button><span class="st" role="status"></span></div>
<div class="outl">實際執行結果（預設參數，Python 3.13）</div><pre class="out">{esc(ex["out"])}</pre></div>{ex["after"]}'''
        colab = ''
        if n.get('colab'):
            c = n['colab']
            colab = f'''<h3>真正的 LangGraph 版本（在 Colab 執行）</h3><div class="lab"><p>{c["intro"]}</p>
<pre class="code"><code>%pip install -q {c["pkg"]}=={c["version"]}</code></pre>
<pre class="code"><code>{esc(c["src"])}</code></pre>
<div class="bar"><button type="button" class="b pri" data-act="copy">複製程式</button><a class="next" href="{COLAB}">開啟 Colab</a><span class="st" role="status"></span></div>
<div class="outl">實際執行結果（Python 3.13、{c["pkg"]} {c["version"]}）</div><pre class="out">{esc(c["out"])}</pre></div>{c["after"]}'''
        exs = ''
        for j, x in enumerate(n['exercises']):
            xid = f'{n["id"]}-x{j+1}'
            exs += f'''<div class="exer" id="{xid}"><div class="lv">第 {j+1} 級・{x["level"]}</div><h4>{x["title"]}</h4><p>{x["prompt"]}</p>
<textarea class="ed" rows="{min(x["starter"].count(chr(10)) + 2, 24)}" spellcheck="false" aria-label="練習程式">{esc(x["starter"])}</textarea>
<div class="bar"><button type="button" class="b pri" data-act="check">檢查</button><button type="button" class="b" data-act="reset">重來</button><button type="button" class="b" data-act="copy">複製</button><span class="st" role="status"></span></div>
<pre class="out" hidden></pre>
<details><summary>提示</summary><p>{x["hint"]}</p></details>
<details><summary>測試程式（檢查時會接在你的程式後面執行）</summary><pre class="code test"><code>{esc(x["test"])}</code></pre></details>
<details><summary>參考解答</summary><pre class="code sol">{esc(x["solution"])}</pre><button type="button" class="b" data-act="fill">把解答放進編輯區</button></details></div>'''
        cmp_ = '<div class="scroll"><table class="stack"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in ['概念', '本質', '使用條件', '優勢', '劣勢', '什麼時候不要用']) + '</tr></thead><tbody>' + \
            ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in n['compare']) + '</tbody></table></div>'
        deb = '<div class="cards">' + ''.join(f'<div><h4>{t}</h4>{d}<br><span class="conf {conf_cls(c)}">{c}</span></div>' for t, d, c in n['debate']) + '</div>'
        exits = ''
        for tid, why in n['exits']:
            if tid in ids:
                t = next(m for m in NODES if m['id'] == tid)
                exits += f'<a href="#{tid}"><b>{t["title"]}</b>{why}</a>'
            elif tid in REF and REF[tid]['kind'] == 'node':
                exits += f'<a href="{REF[tid]["url"]}"><b>{REF[tid]["title"]}</b>{why}<small>另一圈的節點</small></a>'
            else:
                h = hzd[tid]
                exits += f'<div class="hz"><b>{h[1]}</b>{why}<small>地平線：{h[2]}</small></div>'
        src = ''.join(f'<li>{s}</li>' for s in n['sources'])
        dig = ''
        if n.get('dig'):
            lis = ''
            for d, (name, text, ref) in enumerate(n['dig']):
                link = ''
                if ref in ids:
                    link = f'<a class="dref" href="#{ref}">本頁節點：{REF.get(ref, {}).get("label", ref)}</a>'
                elif ref in REF and REF[ref]['kind'] == 'node':
                    link = f'<a class="dref" href="{REF[ref]["url"]}">節點：{REF[ref]["label"]}</a>'
                elif ref in REF and REF[ref]['kind'] == 'exam':
                    link = f'<a class="dref" href="{REF[ref]["url"]}">考綱 {REF[ref]["label"]}</a>'
                elif ref in REF:
                    link = '<span class="dref">星圖上的地平線，可按「展開這個」</span>'
                lis += f'<li style="--d:{d}"><b>{name}</b>{text}{link}</li>'
            dig = ('<h3>地基：往下挖</h3><p>從這個概念往下逆推：每往下一層，都是上一層站著的地。讀不懂上一層時，就從下一層補起。</p>'
                   f'<ol class="dig">{lis}</ol>')
        col = ''
        if n.get('collide'):
            c = n['collide']
            cls = {'撞開': 'push', '被撞': 'hit', '前身': 'root'}
            tl = ''.join(f'<li class="{cls.get(m, "")}"><span class="yr">{y}</span><span>{ev}</span>' + (f'<span class="mk">{m}</span>' if m else '<span></span>') + '</li>' for y, ev, m in c['line'])
            col = (f'<h3>碰撞：它為什麼會出現</h3><div class="need"><b>缺口　</b>{c["need"]}</div>'
                   f'<ol class="tl">{tl}</ol><p>{c["now"]}</p>')
        DIGS[n['id']] = dig
        COLS[n['id']] = col
        nxt = f'<a class="next" href="#{NODES[i+1]["id"]}">下一個節點：{NODES[i+1]["title"]}</a>' if i + 1 < len(NODES) else f'<a class="next" href="{PORTAL}">回課程總覽</a>'
        secs.append(f'''<section class="ch" id="{n["id"]}"><div class="w">
<div class="ring">第 {k} 圈・節點 {i+1}</div><h2>{n["title"]}</h2><p class="tagline">{n["tag"]}</p>
<div class="chips">{chips}</div>
<div class="hook"><h3>{n["hook"][0]}</h3>{n["hook"][1]}</div>
<div class="body">{body}{dig}<h3>動手玩</h3>{lab}{colab}
<h3>三級練習</h3><p>從填空、改寫到獨立完成。按「檢查」會在瀏覽器裡執行你的程式與測試。</p></div>
<div class="ex3">{exs}</div>
<div class="body">{col}<h3>鄰近概念比較</h3>{cmp_}
<h3>爭議與未確認</h3>{deb}
<h3>漣漪出口</h3><div class="exits">{exits}</div>
<details><summary>本節來源</summary><ol class="src">{src}</ol></details></div>
<div class="chfoot"><button type="button" class="b" data-ask="node" data-id="{n["id"]}">我想往這裡拓展</button>{nxt}</div><div class="askbox" hidden></div>
</div></section>''')
    dv, cv = '', ''
    for n in NODES:
        if DIGS.get(n['id']):
            body = re.sub(r'^.*?(?=<ol class="dig")', '', DIGS[n['id']], flags=re.S)
            dv += f'<section class="vsec"><h3><a href="#{n["id"]}">{n["title"]}</a></h3>{body}</section>'
        if COLS.get(n['id']):
            body = re.sub(r'<h3>[^<]*</h3>', '', COLS[n['id']])
            cv += f'<section class="vsec"><h3><a href="#{n["id"]}">{n["title"]}</a></h3>{body}</section>'
    tabs = ('<nav class="vtabs" aria-label="視角">'
            '<a href="#view-ripple" aria-selected="true">漣漪<small>逐節點動手玩，橫向擴散</small></a>'
            '<a href="#view-dig" aria-selected="false">地鼠<small>每個節點往下挖到地基</small></a>'
            '<a href="#view-collide" aria-selected="false">碰撞<small>每個概念為什麼出現</small></a></nav>')
    views = (f'<div class="view" id="view-dig" hidden><div class="w" style="padding-top:28px"><h2>地鼠模型：往下挖到地基</h2>'
             f'<p class="tagline">每個節點往下逆推它站在哪些基礎上。讀不懂上一層時，就從下一層補起。點節點名稱回到它的漣漪頁面。</p>{dv}</div></div>'
             f'<div class="view" id="view-collide" hidden><div class="w" style="padding-top:28px"><h2>碰撞模型：為什麼會出現</h2>'
             f'<p class="tagline">每個概念都是因為它做到了其他方法做不到的事。看缺口、看時間軸上它撞開了什麼、又被誰撞回去。</p>{cv}</div></div>')
    return f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>漣漪學習：{B["short"]}</title>
<meta name="claude:search" content="{esc(B["search"])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}{MAPJS["css"]}</style>
</head>
<body data-course="RIPPLE{k}">
<header class="top"><a class="brand" href="{PORTAL}">AI 應用規劃師・中級課程</a>
<nav class="lk" aria-label="主要"><a href="{PORTAL}#ripple">全部漣漪節點</a><a href="#top">星圖</a><a href="#sources">來源</a></nav></header>
<div class="w hero" id="top">
<div>
<div class="crumb">漣漪學習・第 {k} 圈：{B["short"]}</div>
<h1>{B["h1"]}</h1>
<p class="lede">{B["lede"]}</p>
<div class="kpis"><div><b>{len(NODES)}</b>個節點</div><div><b>{nq}</b>題程式練習</div><div><b id="kpass">0</b>題已通過</div></div>
<div class="prog" aria-hidden="true"><i id="pbar"></i></div>
<div class="chmap" style="margin-top:18px">{chmap}</div>
</div>
<div>{MAPJS["html"]}</div>
</div>
{tabs}
<div class="view" id="view-ripple"><nav class="scroll" aria-label="節點">{nav}</nav>
{''.join(secs)}</div>
{views}
<section id="sources" style="padding:44px 0"><div class="w">
<h2>來源與執行環境</h2>
<p>每個節點的來源列在該節最後。範例與練習的輸出都在 Python 3.13 實際執行取得；網頁內執行使用 Pyodide 0.28.3（瀏覽器內的 Python 3.13）。{B.get("env", "程式只用標準函式庫，貼到 Colab 也能直接執行。")}</p>
<p>網頁內執行的程式若寫出無窮迴圈，分頁會停止回應，重新整理頁面即可。</p>
</div></section>
<footer><div class="w">本頁為延伸學習內容，超出 iPAS 評鑑範圍；與考綱的對應僅供連結記憶。<a href="{PORTAL}">回課程總覽</a></div></footer>
<script>{JS.replace("__PYODIDE__", PYODIDE)}</script>
<script>{VJS}</script>
<script>{MAPJS["js"]}</script>
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document.body,{{childList:true,subtree:true}});document.querySelectorAll('.stack td').forEach(c=>{{c.dataset.l=c.closest('table').rows[0].cells[c.cellIndex].textContent}})</script>
</body>
</html>'''

def blk(b):
    return blk0(b)
