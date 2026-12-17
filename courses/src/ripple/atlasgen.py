"""漣漪星圖：由登記資料產生星圖資料（含自動版面）與共用元件。"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))

def _cmean(angles):
    x = sum(math.cos(math.radians(a)) for a in angles); y = sum(math.sin(math.radians(a)) for a in angles)
    return math.degrees(math.atan2(y, x)) % 360

def _spread(items, gap):
    """items: [(id, 想要的角度)] → 依角度排序，保持最小間距，整體平移回原中心。"""
    if not items:
        return {}
    items = sorted(items, key=lambda t: (t[1], t[0]))
    gap = min(gap, 360 / len(items))
    out = [items[0][1]]
    for _, a in items[1:]:
        out.append(max(a, out[-1] + gap))
    shift = sum(a for _, a in items) / len(items) - sum(out) / len(out)
    return {i: (o + shift) % 360 for (i, _), o in zip(items, out)}

def data(BATCHES, NODES, HZ, EXAM, ASK=None):
    nodes, edges, seen = [], [], {}
    burl = {b['id']: b['url'] for b in BATCHES}
    for eid, code, name, url in EXAM:
        nodes.append(dict(id=eid, kind='exam', label=code, title=f'{code} {name}', text='考綱原點：iPAS 中級評鑑內容，點連結回到課程章節。', url=url, tags=['考綱'], batch=''))
    for n in NODES:
        nodes.append(dict(id=n['id'], kind='node', label=n['short'], title=n['title'], text=n['tag'], url=burl[n['batch']] + '#' + n['id'], tags=n['tags'], batch=n['batch']))
    for hid, name, text, tags in HZ:
        nodes.append(dict(id=hid, kind='horizon', label=name, title=name, text=text, url='', tags=tags, batch=''))
    ids = [x['id'] for x in nodes]
    assert len(ids) == len(set(ids)), '有重複的 id'
    code2id = {e[1]: e[0] for e in EXAM}
    def add(a, b, why):
        k = tuple(sorted((a, b)))
        if k in seen:
            e = edges[seen[k]]
            if why not in e['why']:
                e['why'] += '；' + why
            return
        seen[k] = len(edges); edges.append(dict(a=a, b=b, why=why))
    for n in NODES:
        for code, label, url in n['exam']:
            add(n['id'], code2id[code], label)
        for t, why in n['exits']:
            assert t in ids, f'{n["id"]} 的出口 {t} 不存在：請在節點或地平線登記'
            add(n['id'], t, why)
        for name, _, ref in n.get('dig', []):
            if ref:
                t = code2id.get(ref, ref)
                assert t in ids, f'{n["id"]} 的地基 {ref} 不存在：請在節點、地平線或考綱登記'
                add(n['id'], t, '地基：' + name)
    lonely = [i for i in ids if not any(i in (e['a'], e['b']) for e in edges)]
    assert not lonely, f'沒有任何連線的節點：{lonely}'
    # 自動版面：考綱平均分布在內圈；節點取相鄰考綱的平均角度；地平線取相鄰節點的平均角度
    nb = {i: [] for i in ids}
    for e in edges:
        nb[e['a']].append(e['b']); nb[e['b']].append(e['a'])
    kind = {x['id']: x['kind'] for x in nodes}
    ang = {eid: (i * 360 / len(EXAM) - 90) % 360 for i, (eid, *_) in enumerate(EXAM)}
    want = [(n['id'], _cmean([ang[j] for j in nb[n['id']] if kind[j] == 'exam'] or [i * 37.0])) for i, n in enumerate(NODES)]
    ang.update(_spread(want, 24))
    want = [(h[0], _cmean([ang[j] for j in nb[h[0]] if j in ang] or [0])) for h in HZ]
    ang.update(_spread(want, 15))
    for x in nodes:
        x['fa'] = round(ang[x['id']], 1)
    tags = []
    for x in nodes:
        for t in x['tags']:
            if t not in tags and t != '考綱':
                tags.append(t)
    return dict(nodes=nodes, edges=edges, tags=tags, ask=ASK or {},
                batches=[dict(id=b['id'], title=b['title'], blurb=b['blurb'], url=b['url']) for b in BATCHES])

CSS = lambda: open(os.path.join(HERE, 'atlas.css')).read()
JS = lambda: open(os.path.join(HERE, 'atlas.js')).read()

def widget(d, local_batch='', start='loop', search=True, catalog=True):
    opts = dict(local=local_batch, start=start, search=search, catalog=catalog)
    html = '<div class="atlas" id="atlas">' + \
        ('<div class="atl-bar"><input type="search" id="atl-q" placeholder="搜尋節點、概念或考綱代碼" aria-label="搜尋漣漪節點"><div class="atl-tags" id="atl-tags" role="group" aria-label="標籤篩選"></div></div>' if search else '') + \
        '''<div class="atl-main"><div class="atl-map"><div class="atl-tools"><div role="group" aria-label="星圖檢視"><button type="button" class="atl-b" data-view="focus">焦點</button><button type="button" class="atl-b" data-view="full">全圖</button></div>
<div role="group" aria-label="縮放" class="atl-zoom"><button type="button" class="atl-b" data-z="1.25" aria-label="放大">＋</button><button type="button" class="atl-b" data-z="0.8" aria-label="縮小">－</button><button type="button" class="atl-b" data-z="0" aria-label="重設縮放">重設</button></div></div>
<svg id="atl-svg" viewBox="0 0 1000 700" role="group" aria-label="漣漪星圖：點選節點看它和哪些概念相鄰"></svg></div>
<div class="atl-panel" id="atl-panel" aria-live="polite"></div></div>''' + \
        ('<div class="atl-cat" id="atl-cat"></div>' if catalog else '') + '</div>'
    js = JS().replace('__DATA__', json.dumps(d, ensure_ascii=False).replace('</', '<\\/')).replace('__OPTS__', json.dumps(opts))
    return dict(html=html, js=js, css=CSS())
