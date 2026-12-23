"""一鍵建置：python3 -I build_all.py [--fast]
1. 讀 atlas.py 的登記資料與各批次檔
2. 逐一執行每個範例、練習起始碼與解答（--fast 跳過）
3. 產生各批次頁 courses/<out>/index.html、星圖資料 courses/atlas.json
4. 由 portal/src/portal.template.html 產生總入口 portal/index.html
最後列出內容有變動、需要重新發布的檔案。"""
import sys, os, runpy, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlasgen, ripple_build as RB
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))   # 專案資料夾
A = runpy.run_path(os.path.join(HERE, 'atlas.py'))
fast = '--fast' in sys.argv

NODES, per = [], {}
for b in A['BATCHES']:
    ns = runpy.run_path(os.path.join(HERE, b['module']))['NODES']
    for n in ns:
        n['batch'] = b['id']
    per[b['id']] = ns
    NODES += ns
hz_ids = {h[0] for h in A['HORIZON']}
dup = hz_ids & {n['id'] for n in NODES}
assert not dup, f'這些 id 已展開成節點，請從 HORIZON 刪掉：{dup}'

data = atlasgen.data(A['BATCHES'], NODES, A['HORIZON'], A['EXAM'], A.get('ASK'))
changed = []
def write(path, text):
    old = open(path).read() if os.path.exists(path) else None
    if old != text:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w').write(text)
        changed.append(os.path.relpath(path, ROOT))

hz4 = [(h[0], h[1], h[2]) for h in A['HORIZON']]
REF = {x['id']: x for x in data['nodes']}
REF.update({x['label']: x for x in data['nodes'] if x['kind'] == 'exam'})
for k, b in enumerate(A['BATCHES'], 1):
    for n in per[b['id']]:
        if fast:
            RB.check_light(n)
        else:
            RB.check(n); print('驗證通過', n['id'])
    w = atlasgen.widget(data, local_batch=b['id'], start=per[b['id']][0]['id'], search=False, catalog=False)
    write(os.path.join(ROOT, 'courses', b['out'], 'index.html'), RB.render(per[b['id']], hz4, w, b, k, REF))
write(os.path.join(ROOT, 'courses', 'atlas.json'), json.dumps(data, ensure_ascii=False, indent=1))

tpl = open(os.path.join(ROOT, 'portal', 'src', 'portal.template.html')).read()
w = atlasgen.widget(data, start=NODES[0]['id'])
nn, nh = len(NODES), len(A['HORIZON'])
import html as _h
cols = ['var(--teal)', 'var(--claret)', 'var(--ochre)', 'var(--ink)']
topics = ''
for k, b in enumerate(A['BATCHES']):
    ns = per[b['id']]
    nq = sum(len(n['exercises']) for n in ns)
    topics += (f'<article class="course tcard" style="--c:{cols[k % len(cols)]}"><div class="band"><div class="k">第 {k + 1} 圈・漣漪專題</div><h3>{_h.escape(b["title"])}</h3></div>'
               f'<div class="body"><p>{_h.escape(b["blurb"])}</p><div class="meta">{len(ns)} 個節點・{nq} 題程式練習</div>'
               f'<div class="nodes">{"、".join(_h.escape(n["short"]) for n in ns)}</div>'
               f'<div class="vl"><a href="{b["url"]}#view-ripple">漣漪</a><a href="{b["url"]}#view-dig">地鼠</a><a href="{b["url"]}#view-collide">碰撞</a></div>'
               f'<div class="foot"><a class="go" href="{b["url"]}">進入專題</a></div></div></article>')
for k, v in {'@TOPICS@': topics, '@ATLAS_CSS@': w['css'], '@ATLAS_HTML@': w['html'], '@ATLAS_JS@': w['js'], '@NODES@': str(nn), '@HZ@': str(nh)}.items():
    assert k in tpl, k
    tpl = tpl.replace(k, v)
write(os.path.join(ROOT, 'portal', 'index.html'), tpl)
print(f'節點 {nn}、地平線 {nh}、連線 {len(data["edges"])}、批次 {len(A["BATCHES"])}')
print('需要重新發布：' + ('、'.join(changed) if changed else '無'))
