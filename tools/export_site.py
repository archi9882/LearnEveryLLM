"""把專案資料夾匯出成可放在 GitHub Pages 的靜態網站。
python3 -I tools/export_site.py <輸出資料夾>
- 網頁之間的 claude.ai artifact 連結改成網站內的相對路徑
- 總入口 portal/index.html 放在網站根目錄 index.html
- 一併複製建置需要的原始檔（courses/src、portal/src、registry、atlas.json）"""
import os, re, sys, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1])

# artifact 網址 → 網站內路徑（目錄以 / 結尾）
MAP = {'4dG7oN5y11CA7FeytkoPm6': '', 'CzMj9z639Y8LSC448jLLeE': 'model-matrix/'}
for line in open(os.path.join(ROOT, 'courses', 'registry.txt')):
    p = line.split()
    if len(p) == 3:
        code = p[0].lower()
        d = 'ripple' + code[1:] if code.startswith('r') and code[1:].isdigit() else code
        MAP[p[2].rsplit('/', 1)[1]] = f'courses/{d}/'

PAGES = {'portal/index.html': 'index.html', 'model-matrix/index.html': 'model-matrix/index.html'}
for d in sorted(os.listdir(os.path.join(ROOT, 'courses'))):
    f = os.path.join('courses', d, 'index.html')
    if os.path.exists(os.path.join(ROOT, f)):
        PAGES[f] = f

def rewrite(text, dest):
    up = '../' * dest.count('/')
    def sub(m):
        key = m.group(1)
        assert key in MAP, f'{dest} 連到未登記的 artifact：{key}'
        return (up + MAP[key]) or './'
    return re.sub(r'https://claude\.ai/artifact/([A-Za-z0-9]+)', sub, text)

for src, dest in PAGES.items():
    path = os.path.join(OUT, dest)
    os.makedirs(os.path.dirname(path) or OUT, exist_ok=True)
    open(path, 'w').write(rewrite(open(os.path.join(ROOT, src)).read(), dest))

skip = shutil.ignore_patterns('__pycache__', '*.pyc')
for d in ['courses/src', 'portal/src', 'tools']:
    shutil.copytree(os.path.join(ROOT, d), os.path.join(OUT, d), ignore=skip, dirs_exist_ok=True)
for f in ['courses/registry.txt', 'courses/atlas.json']:
    shutil.copy(os.path.join(ROOT, f), os.path.join(OUT, f))
open(os.path.join(OUT, '.nojekyll'), 'w').close()
print(f'已匯出 {len(PAGES)} 個網頁到 {OUT}')
