C = dict(
code='PY', title='Python 程式題判讀', subject='補充課 科目二、三適用',
lede='科目二、三的試題約有四分之一是程式題，重點在讀懂程式片段、推算輸出。三章依序練基本語法、程式邏輯，以及 NumPy、pandas、scikit-learn 的常見寫法。',
search='iPAS AI 應用規劃師中級科目二、三程式題的補充課程頁，分三章練 Python 基本語法與資料結構（索引、切片、字典、推導式）、程式邏輯與輸出推算（迴圈、條件、函式、例外），以及 NumPy、pandas、scikit-learn 常見片段（形狀、廣播、軸、groupby、fit 與 predict）。每章有「猜輸出」練習題。',
chapters=[
dict(id='syntax', code='語法', short='語法與資料結構', title='基本語法與資料結構', book=None,
goals=['正確判讀索引與切片結果','分辨 list、tuple、dict、set 的特性','讀懂串列推導式與常用內建函式'],
parts=[
('索引與切片', [
 ('p','索引從 <b>0</b> 開始，負數從尾巴算起（−1 是最後一個）。切片 <b>a[起:迄:步]</b> 包含起點、<b>不包含迄點</b>。'),
 ('code','a = [10, 20, 30, 40, 50]\nprint(a[1])      # 20\nprint(a[-1])     # 50\nprint(a[1:3])    # [20, 30]   不含索引 3\nprint(a[:2])     # [10, 20]\nprint(a[::2])    # [10, 30, 50]\nprint(a[::-1])   # [50, 40, 30, 20, 10]  反轉\nprint(len(a))    # 5'),
 ('tip','切片最常考「不含迄點」：a[1:3] 只有 2 個元素。range(1, 5) 也一樣，是 1、2、3、4。'),
]),
('四種資料結構', [
 ('tbl',['型別','寫法','可修改','有順序','可重複'],[
  ['list 串列','[1, 2, 2]','是','是','是'],
  ['tuple 元組','(1, 2, 2)','否','是','是'],
  ['dict 字典','{"a": 1}','是','是（3.7 起依插入順序）','鍵不可重複'],
  ['set 集合','{1, 2}','是','否','否，自動去重']]),
 ('code','d = {"apple": 3, "banana": 5}\nd["cherry"] = 7\nprint(d["banana"])        # 5\nprint(d.get("kiwi", 0))   # 0，鍵不存在時回傳預設值\nprint(list(d.keys()))     # [\'apple\', \'banana\', \'cherry\']\n\ns = set([1, 2, 2, 3])\nprint(s, len(s))          # {1, 2, 3} 3'),
]),
('推導式與常用函式', [
 ('code','sq = [x**2 for x in range(5)]            # [0, 1, 4, 9, 16]\neven = [x for x in range(10) if x % 2 == 0] # [0, 2, 4, 6, 8]\nprint(sum(sq), max(sq))                   # 30 16\n\nnames = ["Amy", "Bob"]\nfor i, n in enumerate(names):\n    print(i, n)                            # 0 Amy / 1 Bob\nprint(list(zip(names, [90, 80])))         # [(\'Amy\', 90), (\'Bob\', 80)]\nprint(sorted([3, 1, 2], reverse=True))    # [3, 2, 1]'),
 ('tbl',['運算子','意思','例子'],[
  ['/','除法，結果是浮點數','7 / 2 → 3.5'],
  ['//','整數除法（向下取整）','7 // 2 → 3'],
  ['%','餘數','7 % 2 → 1'],
  ['**','次方','2 ** 3 → 8'],
  ['==、is','值相等、是否同一物件','[1] == [1] 為 True']]),
]),
],
keys=['索引從 0 開始；切片不含迄點。','a[::-1] 反轉串列。','tuple 不可修改；set 自動去重；dict 用鍵取值。','dict.get(鍵, 預設) 避免 KeyError。','/ 得浮點數，// 整數除法，% 餘數，** 次方。'],
quiz=[
 ('a = [1, 2, 3, 4, 5, 6]，print(a[1:5:2]) 的輸出為？',['[2, 4]','[2, 3, 4, 5]','[1, 3, 5]','[2, 4, 6]'],0,'從索引 1 開始、到 5（不含）、每次跳 2：索引 1 與 3，即 [2, 4]。'),
 ('print(len({1, 1, 2, 3, 3}))的輸出為？',['5','3','4','2'],1,'set 會去除重複，剩 {1, 2, 3}，長度 3。'),
 ('print(17 // 5, 17 % 5) 的輸出為？',['3.4 2','3 2','3 3','4 2'],1,'17 整除 5 得 3，餘數 2。'),
 ('[x * 2 for x in range(1, 4)] 的結果為？',['[2, 4, 6]','[0, 2, 4, 6]','[2, 4, 6, 8]','[1, 2, 3]'],0,'range(1, 4) 是 1、2、3，各乘 2。'),
]),

dict(id='logic', code='邏輯', short='邏輯與輸出', title='程式邏輯判斷與輸出推算', book=None,
goals=['逐行追蹤迴圈與條件判斷','讀懂函式、預設參數與回傳值','判斷例外處理的執行路徑'],
parts=[
('迴圈與條件', [
 ('code','total = 0\nfor i in range(1, 6):\n    if i % 2 == 0:\n        continue        # 跳過偶數\n    total += i          # 1 + 3 + 5\nprint(total)            # 9\n\nn = 0\nwhile True:\n    n += 3\n    if n > 10:\n        break           # 跳出迴圈\nprint(n)                # 12'),
 ('tip','解題技巧：畫一張表，每一輪寫下變數的值。<b>continue</b> 跳到下一輪，<b>break</b> 直接結束整個迴圈。'),
]),
('函式', [
 ('code','def score(x, bonus=5):\n    if x >= 60:\n        return "pass"\n    return x + bonus\n\nprint(score(70))      # pass\nprint(score(50))      # 55\nprint(score(50, 20))  # 70\n\nf = lambda a, b: a * b\nprint(f(3, 4))        # 12'),
 ('p','函式遇到 <b>return</b> 就結束，後面的程式不會執行；沒有寫 return 的函式會回傳 <b>None</b>。'),
]),
('例外處理', [
 ('code','def safe_div(a, b):\n    try:\n        r = a / b\n    except ZeroDivisionError:\n        return "error"\n    else:\n        return round(r, 2)\n    finally:\n        print("done")\n\nprint(safe_div(1, 0))   # 先印 done，再印 error\nprint(safe_div(1, 3))   # 先印 done，再印 0.33'),
 ('tbl',['區塊','何時執行'],[
  ['try','先嘗試執行'],
  ['except','try 發生對應錯誤時'],
  ['else','try 沒有發生錯誤時'],
  ['finally','無論如何都會執行，即使前面已 return']]),
]),
],
keys=['continue 跳下一輪，break 結束迴圈。','逐行追蹤變數值是解題關鍵。','return 後函式立即結束；沒 return 則回傳 None。','預設參數可被呼叫時的引數覆蓋。','finally 無論有無錯誤都執行。'],
quiz=[
 ('下列程式輸出為？\nx = 0\nfor i in range(5):\n    if i == 3:\n        break\n    x += i\nprint(x)',['3','6','10','0'],0,'i 為 0、1、2 時累加，i＝3 時跳出：0＋1＋2＝3。'),
 ('def f(a, b=2): return a ** b\nprint(f(3), f(2, 3)) 的輸出為？',['9 8','6 6','9 6','8 9'],0,'f(3)＝3²＝9；f(2, 3)＝2³＝8。'),
 ('try 區塊中沒有發生錯誤時，下列哪個區塊不會執行？',['try','except','else','finally'],1,'沒有錯誤時不會進入 except；else 與 finally 都會執行。'),
]),

dict(id='libs', code='套件', short='NumPy pandas sklearn', title='NumPy、pandas、scikit-learn 常見片段', book=None,
goals=['判斷 NumPy 陣列的形狀、軸向運算與廣播結果','讀懂 pandas 的選取、篩選、groupby 與缺失值處理','說出 scikit-learn 建模流程每一行在做什麼'],
parts=[
('NumPy', [
 ('code','import numpy as np\n\na = np.array([[1, 2, 3],\n              [4, 5, 6]])\nprint(a.shape)         # (2, 3)  2 列 3 欄\nprint(a.sum(axis=0))   # [5 7 9]  沿列方向加，每欄一個值\nprint(a.sum(axis=1))   # [ 6 15]  沿欄方向加，每列一個值\nprint(a * 2)           # 每個元素乘 2\nprint(a + np.array([10, 20, 30]))  # 廣播：每一列都加上 [10 20 30]\nprint(a.reshape(3, 2).shape)       # (3, 2)\nprint(a[:, 1])         # [2 5]  第 2 欄\nprint(a[a > 3])        # [4 5 6]  布林篩選'),
 ('tip','<b>axis=0 把列壓扁（結果是每欄一個值），axis=1 把欄壓扁（結果是每列一個值）</b>。* 是逐元素相乘，@ 或 np.dot 才是矩陣乘法。'),
]),
('pandas', [
 ('code','import pandas as pd\n\ndf = pd.DataFrame({\n    "city":  ["台北", "台中", "台北", "高雄"],\n    "sales": [100, 80, 120, None]\n})\nprint(df.shape)                       # (4, 2)\nprint(df["sales"].isnull().sum())     # 1  缺失值數量\ndf["sales"] = df["sales"].fillna(df["sales"].mean())  # 用平均 100 補值\nprint(df[df["sales"] > 90])           # 篩選銷售大於 90 的列\nprint(df.groupby("city")["sales"].sum())  # 台中 80、台北 220、高雄 100\nprint(df.iloc[0, 1], df.loc[0, "sales"])  # 100.0 100.0'),
 ('tbl',['寫法','意思'],[
  ['df.head()、df.info()、df.describe()','看前 5 列、欄位型別與缺失、統計摘要'],
  ['df.loc[列標籤, 欄名]','用標籤選取'],
  ['df.iloc[列位置, 欄位置]','用位置選取'],
  ['df.dropna()、df.fillna(v)','刪除或補上缺失值'],
  ['pd.get_dummies(df["city"])','獨熱編碼'],
  ['df.groupby(欄)[欄].agg()','分組統計']]),
]),
('scikit-learn', [
 ('code','from sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.metrics import accuracy_score\n\nX_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)\nsc = StandardScaler()\nX_tr = sc.fit_transform(X_tr)   # 訓練集：學平均與標準差並轉換\nX_te = sc.transform(X_te)       # 測試集：只轉換，不重新 fit\nmodel = LogisticRegression().fit(X_tr, y_tr)\npred = model.predict(X_te)\nprint(accuracy_score(y_te, pred))'),
 ('tip','最常考的錯誤寫法：對測試集呼叫 <b>fit_transform</b>。這會用測試資料重新計算參數，造成資料洩漏。'),
]),
],
keys=['shape 是（列, 欄）。','axis=0 結果每欄一個值；axis=1 結果每列一個值。','* 逐元素；@ 矩陣乘法；形狀相容時會廣播。','loc 用標籤、iloc 用位置。','isnull().sum() 算缺失；fillna 補值；groupby 分組。','訓練集 fit_transform，測試集只 transform。'],
quiz=[
 ('a = np.array([[1, 2], [3, 4], [5, 6]])，a.sum(axis=0) 的結果為？',['[9 12]','[3 7 11]','21','[1 2]'],0,'axis=0 沿列方向相加，每欄一個值：1＋3＋5＝9、2＋4＋6＝12。'),
 ('np.zeros((3, 4)).reshape(2, -1).shape 為？',['(2, 6)','(2, 4)','(6, 2)','(3, 4)'],0,'共 12 個元素，2 列時 −1 自動算成 6 欄。'),
 ('下列哪一行寫法會造成資料洩漏？',['X_tr = sc.fit_transform(X_tr)','X_te = sc.transform(X_te)','X_te = sc.fit_transform(X_te)','model.fit(X_tr, y_tr)'],2,'對測試集 fit 會用到測試資料的統計量，應只用 transform。'),
 ('df.iloc[2, 0] 的意思是？',['標籤為 2 的列、名為 0 的欄','第 3 列、第 1 欄（依位置）','前 2 列','第 2 欄的平均'],1,'iloc 依位置選取，從 0 開始計算。'),
]),
],
sources=[
 '方格子 iPAS 備考文章，中級科目二、三自 114 年第二梯次起納入程式題型、約占 25%。<a href="https://vocus.cc/article/69cb83fefd897800010606bb">文章</a>（官方簡章未列題型比例）',
 'Python 官方教學文件。<a href="https://docs.python.org/zh-tw/3/tutorial/">docs.python.org</a>',
 'NumPy 官方文件。<a href="https://numpy.org/doc/stable/">numpy.org</a>',
 'pandas 官方文件。<a href="https://pandas.pydata.org/docs/">pandas.pydata.org</a>',
 'scikit-learn User Guide。<a href="https://scikit-learn.org/stable/user_guide.html">scikit-learn.org</a>',
],
)
