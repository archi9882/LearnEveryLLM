# AI 應用規劃師（中級）學習網站

iPAS「AI 應用規劃師」中級能力鑑定的讀書網站。全部是靜態 HTML，直接用 GitHub Pages 提供。

## 網站內容

| 路徑 | 內容 |
|---|---|
| `index.html` | 課程總覽：考綱課程與漣漪學習兩個書架、專題目錄、概念星圖 |
| `courses/l211/` … `courses/l234/`、`courses/py/` | 考綱課程，每門課一頁 |
| `model-matrix/` | 跨課程專題：模型分類矩陣 |
| `courses/ripple1/` | 漣漪專題第 1 圈：迴圈（agent、ReAct、LangGraph、強化學習、evals） |
| `courses/ripple2/` | 漣漪專題第 2 圈：擴散模型（加噪、DDPM、score、采樣器、CFG、latent diffusion、四家族、flow matching） |

漣漪頁的範例與練習在瀏覽器裡用 Pyodide 執行 Python，第一次執行需要下載約 10 MB。

## 原始檔與建置

| 路徑 | 用途 |
|---|---|
| `courses/src/*.py`、`courses/src/build.py` | 考綱課程的內容與產生器 |
| `courses/src/ripple/` | 漣漪學習的內容、範例程式與產生器，說明見該資料夾的 `README.md` |
| `portal/src/portal.template.html` | 總覽頁範本 |
| `courses/registry.txt` | 各頁的 artifact 網址登記 |
| `tools/export_site.py` | 把專案資料夾匯出成這個網站 |

原始專案中各頁以 claude.ai artifact 互相連結。`tools/export_site.py` 匯出時會把這些連結改成網站內的相對路徑，並把總覽頁放到根目錄：

```bash
python3 -I courses/src/ripple/build_all.py      # 在原始專案資料夾內建置並驗證漣漪頁（需 Python 3.13；LangGraph 節點需 langgraph==1.3.3）
python3 -I tools/export_site.py <輸出資料夾>      # 匯出成靜態網站
```

內容為讀書筆記與教學整理，非官方教材；評鑑範圍以 iPAS 官方最新簡章為準。
