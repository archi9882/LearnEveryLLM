# 漣漪學習・第一批「迴圈」節點內容。由 ripple_build.py 讀取。
L211 = 'https://claude.ai/artifact/KDTdBxTD6oePTz2LU57cz5'
L212 = 'https://claude.ai/artifact/YcMFz8MqqpUv5svtF2pZdg'
L213 = 'https://claude.ai/artifact/HkE5qh8eYSJaXm5EXKj9ur'
L232 = 'https://claude.ai/artifact/JaSXRny9HZttWj9YHSQ93r'
L233 = 'https://claude.ai/artifact/4hejgUg5Ue1vHFnSdoYnu2'

COLS = ['概念', '本質', '使用條件', '優勢', '劣勢', '什麼時候不要用']

NODES = [
# ───────────────────────── 1. 迴圈工程 ─────────────────────────
dict(id='loop', tags=['Agent 工程', '流程控制'], short='迴圈工程', title='迴圈工程與 LangGraph',
 tag='2026 年的新詞，問的是一個老問題：讓 AI 自己跑下去時，誰來判斷「做完了」？',
 exam=[('L21202', '導入規劃：MLOps 的持續改善循環', L212 + '#plan'),
       ('L21203', '風險管理：人工監督與控管', L212 + '#risk'),
       ('L21302', '系統集成：編排層與監控', L213 + '#deploy')],
 hook=('一行 Bash 引發的新職稱',
  '<p>2025 年 7 月，開發者 Geoffrey Huntley 在部落格貼出一行指令：</p>'
  '<pre class="code"><code>while :; do cat PROMPT.md | claude-code ; done</code></pre>'
  '<p>把同一份提示檔一遍又一遍丟給寫程式的 AI，永不停止。他把這招取名為 Ralph Wiggum，'
  '也就是卡通《辛普森家庭》裡那個傻氣、但從不放棄的小孩，還自嘲這個方法「在不確定的世界裡，穩定地爛」。</p>'
  '<p>一年後的 2026 年 6 月，Peter Steinberger 公開主張「你不該再去提示寫程式的 AI，而該設計提示它們的迴圈」，'
  'Addy Osmani 隨後寫了〈Loop Engineering〉一文，這個詞就紅了起來。'
  '問題來了：既然早就有 LangGraph 這種專門畫「迴圈圖」的框架，迴圈工程到底是新東西，還是舊東西換新名字？</p>'),
 concept=[
  ('一句話定義', [
   ('p', 'Osmani 的定義是：<b>迴圈工程是把「你自己」從「負責提示 AI 的那個人」換掉，改成設計一套替你做這件事的系統。</b>'
         '你寫下目標，系統讓 AI 反覆嘗試，直到目標真的達成。'),
   ('steps', [('目標', '寫成可以檢查的條件，例如「5 個測試全部通過」。'),
              ('行動', 'AI 做一步：改程式、查資料、寫草稿。'),
              ('觀察', '跑測試、讀錯誤訊息、看結果。'),
              ('調整', '依觀察決定下一步，或者停下來。')]),
   ('p', '真正難的不是「讓它一直跑」，而是三個設計問題：<b>誰來驗證</b>（不能只聽 AI 自己說做完了）、<b>什麼時候停</b>（成功、預算用完、卡住）、'
         '<b>狀態記在哪</b>（下一輪怎麼知道上一輪做了什麼）。'),
  ]),
  ('從提示工程一路長出來', [
   ('tbl', ['層次', '關心的問題', '大約流行時間'], [
     ['提示工程', '這一句話怎麼寫，模型才會照做？', '2022 到 2024'],
     ['脈絡工程（Context engineering）', '這一次呼叫，模型該看到哪些資料？', '2025'],
     ['套具工程（Harness engineering）', 'AI 工作的環境裡要有哪些工具、限制與回饋？', '2026'],
     ['迴圈工程（Loop engineering）', '什麼循環能讓它一路做到目標，又在何時停？', '2026']]),
   ('p', '這條演進線是 2026 年科技媒體常見的整理方式，不是正式標準；各層的年份只是大概的流行時間。'),
  ]),
  ('迴圈工程與 LangGraph 的關係', [
   ('vs', ('迴圈工程：一種設計思維', '回答「要什麼循環」：誰做事、誰驗證、何時停、何時找人、狀態放哪。'
           '它的範圍比單一程式大，包含排程觸發、平行工作區、技能文件、子代理人分工。最簡單的實作可以只是一行 <code>while</code>。'),
          ('LangGraph：一個實作工具', '回答「循環怎麼寫得可控」：把流程畫成<b>狀態圖</b>，節點是步驟、邊是轉移，迴圈就是一條指回去的邊。'
           '它提供自動存檔（checkpoint）、中斷等人、從中斷處恢復。它也能寫完全沒有迴圈的流程。')),
   ('tbl', ['迴圈工程的元件', '在 LangGraph 裡對應到', '下面範例的哪一行'], [
     ['目標與狀態', '<code>State</code>（TypedDict）', '<code>tests</code> 這個清單'],
     ['行動', '節點（node）', '修一個錯、改壞一個'],
     ['觀察與調整', '條件邊（conditional edge）', '<code>passed = sum(tests)</code>'],
     ['停止條件', '路由到 <code>END</code>', '<code>done = ...</code>'],
     ['預算', '<code>recursion_limit</code> 設定', '<code>MAX_ITERS</code>'],
     ['驗證者', '另一個節點', '<code>USE_VERIFIER</code>'],
     ['記憶', 'checkpointer（存檔器）', '（範例沒有，見 LangGraph 節點）'],
     ['找人', '<code>interrupt()</code>', '（見練習二的「停滯就交給人」）'],
     ['排程觸發', '不在 LangGraph 範圍內，要靠外部排程或平台', '—']]),
   ('tip', '一句話記：<b>迴圈工程決定要怎樣的循環；LangGraph 是把循環寫成可存檔、可中斷的圖的一種方法。</b>你可以不用 LangGraph 做迴圈工程，也可以用 LangGraph 做沒有迴圈的事。'),
  ]),
 ],
 example=dict(file='loop_verify.py',
  knobs=[('USE_VERIFIER', ['True', 'False']), ('MAX_ITERS', ['4', '12', '30']), ('P_CLAIM', ['0.1', '0.35', '0.7'])],
  intro='模擬一個寫程式的 AI：每輪可能修好一個錯，也可能把好的改壞，還常常自稱完成。跑一次，再把 <code>USE_VERIFIER</code> 改成 False 比較。',
  variants=[({'USE_VERIFIER': 'False'}, ['真正完成率：3.1%']), ({'MAX_ITERS': '30'}, ['真正完成率：99.8%'])],
  after='<p>實際跑的結果：有驗證者時，1000 次裡真正完成 <b>77.1%</b>；只相信 AI 自稱完成，只剩 <b>3.1%</b>，因為它平均 2.8 輪就喊停。'
        '把預算 <code>MAX_ITERS</code> 從 12 提到 30，完成率升到 <b>99.8%</b>，代價是平均多跑一輪。這就是迴圈工程天天在調的三個旋鈕：驗證、停止條件、預算。</p>'),
 exercises=[
  dict(level='填空', title='寫出停止條件',
   prompt='補上 <code>___</code>：有驗證者時，只有「全部測試通過」才算完成。',
   starter='def should_stop(passed, total, claim, use_verifier):\n    if use_verifier:\n        return ___\n    return claim\n',
   solution='def should_stop(passed, total, claim, use_verifier):\n    if use_verifier:\n        return passed == total\n    return claim\n',
   test='assert should_stop(5, 5, False, True) is True, "全部通過時應該停"\nassert should_stop(4, 5, True, True) is False, "AI 說完成但只過 4 個，不該停"\nassert should_stop(2, 5, True, False) is True, "沒有驗證者時照 AI 的說法"\nprint("✅ 通過：停止條件正確")\n',
   hint='比較 passed 與 total。'),
  dict(level='改寫', title='卡住了就找人',
   prompt='現在的迴圈只會在「成功」或「預算用完」時停。加上<b>停滯偵測</b>：連續 <code>patience</code> 輪通過數都沒有創新高，就回傳 <code>("escalate", 輪數)</code>，把問題交給人。',
   starter='def run(results, max_iters=10, patience=3):\n    """results[i] 是第 i+1 輪結束後通過的測試數（滿分 5）。"""\n    for it, passed in enumerate(results[:max_iters], 1):\n        if passed == 5:\n            return ("done", it)\n    return ("budget", max_iters)\n',
   solution='def run(results, max_iters=10, patience=3):\n    """results[i] 是第 i+1 輪結束後通過的測試數（滿分 5）。"""\n    best, stall = -1, 0\n    for it, passed in enumerate(results[:max_iters], 1):\n        if passed == 5:\n            return ("done", it)\n        if passed > best:\n            best, stall = passed, 0\n        else:\n            stall += 1\n            if stall >= patience:\n                return ("escalate", it)\n    return ("budget", max_iters)\n',
   test='assert run([1, 2, 3, 5]) == ("done", 4)\nassert run([1, 2, 2, 2, 2, 5]) == ("escalate", 5), "1,2 之後連三輪沒進步，第 5 輪該交給人"\nassert run([1, 2, 1, 2, 3, 3, 3, 5]) == ("done", 8), "第 5 輪創新高，停滯計數要歸零"\nassert run([1] * 12, patience=20) == ("budget", 10)\nprint("✅ 通過：會成功、會放棄，也會找人")\n',
   hint='記住「目前最佳」與「連續沒進步幾輪」兩個變數；創新高時把計數歸零。'),
  dict(level='獨立完成', title='做一個「評審－修改」迴圈',
   prompt='寫 <code>improve(text, critic, fixer, max_iters)</code>：<code>critic(text)</code> 回傳問題清單（空清單代表沒問題），'
          '<code>fixer(text, problems)</code> 回傳修改後的文字。沒問題就回傳 <code>(text, 輪數, "ok")</code>，預算用完回傳 <code>(text, max_iters, "budget")</code>。輪數從 1 開始算，第 1 輪是第一次評審。',
   starter='def improve(text, critic, fixer, max_iters=5):\n    # 你的程式\n    pass\n',
   solution='def improve(text, critic, fixer, max_iters=5):\n    for it in range(1, max_iters + 1):\n        problems = critic(text)\n        if not problems:\n            return text, it, "ok"\n        text = fixer(text, problems)\n    return text, max_iters, "budget"\n',
   test='def critic(t):\n    p = []\n    if "！" in t: p.append("驚嘆號")\n    if len(t) > 12: p.append("太長")\n    return p\ndef fixer(t, p):\n    if "驚嘆號" in p: return t.replace("！", "")\n    return t[:12]\nout = improve("太棒了！！這段文字實在非常非常長", critic, fixer)\nassert out[2] == "ok" and out[1] == 3, f"應該第 3 輪通過，得到 {out}"\nassert critic(out[0]) == []\nlazy = improve("！", critic, lambda t, p: t, max_iters=4)\nassert lazy == ("！", 4, "budget"), f"不會修的 fixer 要用完預算，得到 {lazy}"\nassert improve("好", critic, fixer) == ("好", 1, "ok")\nprint("✅ 通過：你寫出了 evaluator-optimizer 迴圈")\n',
   hint='for 迴圈跑 max_iters 次；每輪先評審，沒問題就回傳，否則修改後進下一輪。'),
 ],
 compare=[
  ['迴圈工程', '設計思維：決定 AI 反覆工作的循環、驗證與停止方式', '任務能寫成可檢查的目標，且值得讓 AI 多試幾輪', '把人從「一直按下一步」解放出來；可跨工具、跨排程', '成本隨輪數增加；「完成」可能只是 AI 的說法；人對產出越來越不熟', '目標無法自動檢查（例如「寫得有品味」），或每一步都有不可逆的副作用'],
  ['LangGraph', '函式庫：把流程寫成有狀態的圖，提供存檔、中斷、恢復', '流程有分支或迴圈，需要長時間執行、可恢復、要人工核准', '控制流程明確可視；內建 checkpoint 與 human-in-the-loop', '要學新的抽象；簡單任務寫起來比 while 迴圈囉嗦', '一次呼叫或固定三步就能完成的任務'],
  ['Ralph 迴圈', '最簡實作：同一份提示無限重送', '一個人做個人專案、願意花 token 換時間', '零框架、三秒寫完', '不知道何時停、沒有驗證、容易漂移', '有預算上限或需要可追蹤紀錄的團隊工作'],
  ['傳統自動化（cron、CI）', '依時間或事件觸發固定腳本', '步驟固定、結果可預期', '便宜、穩定、可稽核', '遇到沒寫到的情況就失敗', '需要判斷力、步驟每次都不同的工作'],
 ],
 debate=[
  ('是不是舊酒新瓶？', '懷疑者認為迴圈大多就是 cron 排程加觸發器換了新名字，有人說「AI 熱潮讓大家忘了在 LLM 之前就有自動化」。也有開發者回報 AI 會偏離任務，反而是保留人工把關的流程效果更好。', '可信度高：以上說法見 The Pragmatic Engineer 2026 年 7 月的整理'),
  ('「完成」只是宣稱', 'Osmani 自己也提醒：即使有檢查機制，「完成」仍是 AI 的宣稱而不是證明；跑得越快、人讀得越少，理解落差（comprehension debt）越大。', '可信度高：出自原文'),
  ('誰最先提出這個詞？', '常見說法是 Steinberger 在 2026 年 6 月初發文、Osmani 隔天以此為題寫文章，但兩位原文都沒有自稱「命名者」。', '未確認：目前只見二手整理'),
 ],
 dig=[('Agent 迴圈', '迴圈工程設計的是外圈；內圈的每一輪，是模型決定、呼叫工具、看結果。', 'agent'),
      ('回饋控制', '用「目標與現況的差距」決定下一步。恆溫器就是最小的迴圈工程：有目標、有量測、有停止條件。', 'h-pid'),
      ('停止條件與停機問題', '1936 年 Turing 證明：不存在一個通用程式，能判斷任意程式會不會停下來。所以「何時停」只能由設計者明確寫出來，不能指望系統自己推斷。', 'h-halting'),
      ('迴圈不變量', '寫迴圈的老規矩：每一輪都要讓某個量確實往目標前進，否則就可能永遠跑下去。', None)],
 collide=dict(
  need='LLM 已經能寫程式、查資料，但每一步都要人按「繼續」，人變成瓶頸；讓 agent 自己跑，它又常常鬼打牆、或自稱完成。缺的是一套「讓它跑、又知道何時停」的設計方法。',
  line=[('1948', 'Norbert Wiener 出版《控制論》，把「回饋迴圈」變成一門學問。', '前身'),
        ('2023/03', 'AutoGPT 讓 AI 自己拆任務、自己跑，爆紅後很快暴露卡迴圈與燒錢的問題。', '撞開'),
        ('2024/01', 'LangGraph 推出，把迴圈畫成可存檔、可中斷的狀態圖。', ''),
        ('2025/07', 'Huntley 的 Ralph 迴圈：一行 while，把同一份提示一直重送。', '撞開'),
        ('2026/06', 'Steinberger 與 Osmani 讓「迴圈工程」一詞流行：設計循環本身，而不是逐次提示。', '撞開'),
        ('2026/07 起', '懷疑者指出它與 cron、CI 等傳統自動化高度重疊，並提醒理解落差。', '被撞')],
  now='迴圈工程還在命名與爭論階段，但它問的三個問題（誰驗證、何時停、狀態放哪）不會隨名字消失。'),
 exits=[('langgraph', '把迴圈寫成可存檔、可中斷的狀態圖'), ('agent', '迴圈裡每一輪的最小單位：模型決定、呼叫工具、看結果'),
        ('evals', '驗證者不只能跑單元測試，也能跑整套評估'), ('h-harness', '迴圈外面那一圈：工具、權限、環境'),
        ('h-ooda', '軍事決策也有迴圈：觀察、判斷、決定、行動'), ('h-pid', '控制工程的回饋迴圈：恆溫器怎麼知道何時停')],
 sources=['Geoffrey Huntley，〈Ralph Wiggum as a "software engineer"〉，2025-07-14。<a href="https://ghuntley.com/ralph/">ghuntley.com</a>',
  'Addy Osmani，〈Loop Engineering〉，O\'Reilly Radar 轉載，2026-06-22。<a href="https://oreilly.com/radar/loop-engineering">oreilly.com</a>',
  'Gergely Orosz，〈What is loop engineering?〉，The Pragmatic Engineer，2026-07-14。<a href="https://newsletter.pragmaticengineer.com/p/what-is-loop-engineering">newsletter</a>',
  'IBM Think，〈What Is Loop Engineering?〉，2026-07-17。<a href="https://www.ibm.com/think/topics/loop-engineering">ibm.com</a>',
  'Tosea，提示、脈絡、套具、迴圈工程演進整理（二手整理，可信度中）。<a href="https://tosea.ai/blog/loop-engineering-ai-agents-complete-guide-2026">tosea.ai</a>']),

# ───────────────────────── 2. Agent 迴圈 ─────────────────────────
dict(id='agent', tags=['Agent 工程'], short='Agent 迴圈', title='Agent 迴圈：模型、工具、觀察',
 tag='考綱說 AI 代理「能使用工具、分步完成任務」。這一頁把那句話拆成 30 行程式。',
 exam=[('L21103', '生成式 AI：發展方向中的 AI 代理（Agent）', L211 + '#genai'),
       ('L21302', '系統集成：應用與編排層', L213 + '#deploy')],
 hook=('2023 年春天，一個停不下來的 AI',
  '<p>2023 年 3 月 30 日，遊戲公司創辦人 Toran Bruce Richards 發布開源專案 AutoGPT：你只給它一個目標，它自己拆任務、上網查、寫檔案、再決定下一步。'
  '它在 GitHub 上爆紅，很多人第一次看到「AI 自己跑」的樣子。</p>'
  '<p>但很快大家也發現它的毛病：常常<b>卡在迴圈裡</b>，同一件事反覆做；會編造資訊；而且每一步都在呼叫付費 API，帳單一路累積。'
  '這些毛病到今天仍是每個 agent 系統要處理的問題。下面的範例把它們都重現一次。</p>'),
 concept=[
  ('迴圈長什麼樣子', [
   ('steps', [('模型決定', '讀目前整段對話，決定要呼叫哪個工具、帶什麼參數，或直接回答。'),
              ('執行工具', '程式（不是模型）真的去查天氣、算數、讀資料庫。'),
              ('放回對話', '工具結果附加到對話紀錄，下一輪模型看得到。'),
              ('檢查停止', '有答案就停；沒有就回到第一步，直到預算用完。')]),
   ('p', '關鍵觀念：<b>模型本身不會執行任何東西</b>，它只輸出「我想呼叫 weather，參數是星港市」。真正執行的是你寫的迴圈程式。這也代表權限、錯誤處理、預算，全部是迴圈的責任。'),
  ]),
  ('工作流程（workflow）還是代理人（agent）？', [
   ('vs', ('工作流程', '步驟由<b>程式碼預先寫好</b>，模型只在固定位置被呼叫。例如「先摘要，再翻譯，再檢查格式」。'),
          ('代理人', '由<b>模型動態決定</b>下一步做什麼、用哪個工具、做幾輪。步驟數事先不知道。')),
   ('p', 'Anthropic 在 2024 年 12 月的〈Building effective agents〉用這個區分，並建議<b>先找最簡單的解法，只有需要時才增加複雜度</b>：很多任務用工作流程就夠了，不必上代理人。'),
  ]),
  ('三個一定會遇到的問題', [
   ('cards', [('對話越來越長', '每輪都把工具結果附加上去，下一次呼叫要送的 token 越來越多，成本與延遲一起上升。範例會印出對話長度。'),
              ('卡在同一步', '工具一直失敗、模型一直重試，就是 AutoGPT 的老毛病。範例把天氣服務弄壞就看得到。'),
              ('預算是最後防線', '沒有步數上限，壞掉的迴圈會一直燒錢。<code>MAX_STEPS</code> 不是可有可無的參數。')]),
  ]),
 ],
 example=dict(file='agent_loop.py',
  knobs=[('MAX_STEPS', ['2', '6', '10']), ('WEATHER_DOWN', ['False', 'True'])],
  intro='一個查天氣、算車資的小代理人。<code>fake_llm</code> 用規則代替真模型，迴圈部分和真實系統一樣。',
  variants=[({'WEATHER_DOWN': 'True'}, ['預算用完（6 步）', '[6] weather(星港市) → 錯誤'])],
  after='<p>正常情況 4 步完成：查兩地天氣、算 240×4＝960、回答。把 <code>WEATHER_DOWN</code> 改成 True 再跑：模型 6 步都在重試同一個呼叫，對話從 55 字長到 110 字，最後靠預算才停下來。</p>'),
 exercises=[
  dict(level='填空', title='接上工具結果',
   prompt='補上兩個 <code>___</code>：執行模型指定的工具，並把結果放回對話。',
   starter='def step(decision, tools, messages):\n    result = tools[decision["tool"]](___)\n    messages.append({"role": "tool", "content": ___})\n    return result\n',
   solution='def step(decision, tools, messages):\n    result = tools[decision["tool"]](decision["arg"])\n    messages.append({"role": "tool", "content": result})\n    return result\n',
   test='msgs = []\nr = step({"tool": "double", "arg": 21}, {"double": lambda x: x * 2}, msgs)\nassert r == 42, f"工具要收到 arg，得到 {r}"\nassert msgs == [{"role": "tool", "content": 42}], f"結果要放回對話，得到 {msgs}"\nprint("✅ 通過：工具結果接回對話了")\n',
   hint='參數在 decision 的哪個鍵裡？放回對話的內容就是 result。'),
  dict(level='改寫', title='偵測鬼打牆',
   prompt='改寫 <code>run_agent</code>：如果模型<b>連續 3 次</b>提出完全相同的工具呼叫（工具與參數都一樣），就停下來回傳 <code>("gave_up", 步數)</code>，不要等預算用完。',
   starter='def run_agent(llm, tools, max_steps=10):\n    messages = []\n    for step in range(1, max_steps + 1):\n        d = llm(messages)\n        if "answer" in d:\n            return ("answer", d["answer"])\n        result = tools[d["tool"]](d["arg"])\n        messages.append({"role": "tool", "call": (d["tool"], d["arg"]), "content": result})\n    return ("budget", max_steps)\n',
   solution='def run_agent(llm, tools, max_steps=10):\n    messages, recent = [], []\n    for step in range(1, max_steps + 1):\n        d = llm(messages)\n        if "answer" in d:\n            return ("answer", d["answer"])\n        call = (d["tool"], d["arg"])\n        recent = (recent + [call])[-3:]\n        if len(recent) == 3 and len(set(recent)) == 1:\n            return ("gave_up", step)\n        result = tools[d["tool"]](d["arg"])\n        messages.append({"role": "tool", "call": call, "content": result})\n    return ("budget", max_steps)\n',
   test='stuck = lambda m: {"tool": "w", "arg": "A"}\nassert run_agent(stuck, {"w": lambda a: "錯誤"}) == ("gave_up", 3), "第 3 次相同呼叫就該放棄"\ndef ok(m):\n    if len(m) < 2: return {"tool": "w", "arg": "AB"[len(m)]}\n    return {"answer": "完成"}\nassert run_agent(ok, {"w": lambda a: a}) == ("answer", "完成")\ndef alt(m):\n    return {"tool": "w", "arg": "AB"[len(m) % 2]}\nassert run_agent(alt, {"w": lambda a: a}, max_steps=5) == ("budget", 5), "交替呼叫不算連續相同"\nprint("✅ 通過：迴圈會自己發現鬼打牆")\n',
   hint='用一個清單記最近 3 次的 (工具, 參數)，三個都一樣就停。'),
  dict(level='獨立完成', title='從零寫一個 agent 迴圈',
   prompt='寫 <code>run_agent(llm, tools, task, max_steps)</code>。對話一開始是 <code>[{"role": "user", "content": task}]</code>；'
          '每輪呼叫 <code>llm(messages)</code>，它回傳 <code>{"tool", "arg"}</code> 或 <code>{"answer"}</code>。'
          '工具結果以 <code>{"role": "tool", "content": 結果}</code> 附加。回傳 <code>(答案, 用了幾步)</code>；預算用完回傳 <code>(None, max_steps)</code>。',
   starter='def run_agent(llm, tools, task, max_steps=5):\n    # 你的程式\n    pass\n',
   solution='def run_agent(llm, tools, task, max_steps=5):\n    messages = [{"role": "user", "content": task}]\n    for step in range(1, max_steps + 1):\n        d = llm(messages)\n        if "answer" in d:\n            return d["answer"], step\n        messages.append({"role": "tool", "content": tools[d["tool"]](d["arg"])})\n    return None, max_steps\n',
   test='RATE = {"USD": 32.5, "JPY": 0.21}\ndef llm(m):\n    got = [x["content"] for x in m if x["role"] == "tool"]\n    if not got: return {"tool": "rate", "arg": "USD"}\n    if len(got) == 1: return {"tool": "mul", "arg": (got[0], 20)}\n    return {"answer": f"20 美元約 {got[1]:.0f} 元"}\ntools = {"rate": RATE.get, "mul": lambda p: p[0] * p[1]}\nassert run_agent(llm, tools, "20 美元多少台幣") == ("20 美元約 650 元", 3)\nassert run_agent(llm, tools, "x", max_steps=2) == (None, 2), "兩步不夠時要回傳 (None, 2)"\nassert run_agent(lambda m: {"answer": m[0]["content"]}, {}, "hi") == ("hi", 1), "對話第一則要是 task"\nprint("✅ 通過：你寫出了自己的 agent 迴圈")\n',
   hint='結構和範例的 run_agent 一樣，只是把 fake_llm、TOOLS、MAX_STEPS 都改成參數。'),
 ],
 compare=[
  ['Agent 迴圈', '模型動態決定下一步與工具，程式負責執行與回饋', '步驟數與順序事先不知道，需要查資料或操作外部系統', '彈性大，能處理沒預想到的情況', '成本與延遲不可預測；會鬼打牆；較難測試', '步驟固定、可以直接寫死的流程'],
  ['工作流程（prompt chaining 等）', '程式預先寫好步驟，模型在固定位置被呼叫', '任務可以清楚拆成固定幾步', '可預測、好測試、成本穩定', '遇到流程外的情況就卡住', '需要依中間結果自由選工具的開放任務'],
  ['單次 LLM 呼叫', '一問一答，不呼叫工具', '模型本身知識或提供的資料就足夠回答', '最快最便宜', '不能查即時資料、不能做事', '需要最新資料或要真正執行動作時'],
  ['RPA 與規則腳本', '照固定規則點擊、搬資料', '介面與規則穩定、量大重複', '穩定、可稽核、不會幻覺', '規則外的變化全部失敗', '輸入是自然語言、每次格式都不同時'],
 ],
 debate=[
  ('Agent 這個詞被用得太寬', '有人把任何「會呼叫工具的聊天機器人」都叫 agent。Anthropic 的區分方式是看誰決定流程：程式決定叫工作流程，模型決定才叫代理人。', '可信度高：見 Anthropic 2024 年 12 月原文'),
  ('AutoGPT 的星數與影響', '它在 2023 年春天迅速成為 GitHub 熱門專案，常被當作「自主代理人」風潮的起點；但具體的星數與排名各來源說法不一。', '未確認：精確數字'),
 ],
 dig=[('函式呼叫（tool use）', '模型輸出一段結構化的「我要呼叫哪個工具、帶什麼參數」，由程式負責執行。', None),
      ('下一個 token 預測', '模型唯一會做的事。工具呼叫也只是它生成的一段文字，所以它會「編造」工具名稱或參數。', 'L21103'),
      ('感知與行動的代理人定義', 'AI 教科書（Russell 與 Norvig）把 agent 定義為「感知環境並採取行動」的系統，LLM agent 是這個老定義的新實作。', None)],
 collide=dict(
  need='LLM 只知道訓練資料裡的東西：查不到今天的天氣、不能真的算帳、不能動手改檔案。需要讓它接上外面的世界。',
  line=[('1995', 'Russell 與 Norvig 的教科書以「代理人」為全書主軸。', '前身'),
        ('2022/10', 'ReAct 論文示範模型可以交錯「想」與「用工具」。', '撞開'),
        ('2023/03', 'AutoGPT 爆紅，展示自主 agent，也展示它會卡住、會編造。', '撞開'),
        ('2023/06', 'OpenAI 推出 function calling，工具呼叫變成 API 的正式功能。', '撞開'),
        ('2024/11', 'Anthropic 推出 MCP，工具接法開始標準化。', ''),
        ('2024/12', '〈Building effective agents〉提醒：多數任務用固定的工作流程就夠，不要過早上 agent。', '被撞')],
  now='「模型決定、程式執行、結果放回對話」的迴圈已是標準結構；爭論轉向「什麼時候值得讓模型決定下一步」。'),
 exits=[('react', '模型「決定」那一步，怎麼寫得又會想又會做'), ('loop', '把單一 agent 迴圈放大成整套工作系統'),
        ('langgraph', '迴圈的控制流程交給狀態圖'), ('h-mcp', '工具從哪裡來：讓 agent 接上外部工具的開放協定'),
        ('h-context', '對話越來越長之後，該留下哪些內容')],
 sources=['Wikipedia，AutoGPT：發布日期、作者與已知限制。<a href="https://en.wikipedia.org/wiki/AutoGPT">wikipedia</a>',
  'Anthropic，〈Building effective agents〉，2024-12-19。<a href="https://www.anthropic.com/engineering/building-effective-agents">anthropic.com</a>']),

# ───────────────────────── 3. ReAct ─────────────────────────
dict(id='react', tags=['Agent 工程', '提示與推理'], short='ReAct', title='ReAct：邊想邊做',
 tag='思維鏈讓模型會想，工具讓模型會查。ReAct 讓兩件事輪流發生。',
 exam=[('L21103', '生成式 AI：提示工程中的思維鏈（CoT）、幻覺與 RAG', L211 + '#genai')],
 hook=('只會想的模型，和只會查的模型',
  '<p>考綱教過「思維鏈」：叫模型一步一步推理，答案會更準。但只靠推理有個問題：模型記得的知識可能過時或根本錯的，推理得再漂亮，前提錯了答案就錯。'
  '反過來，只讓模型查資料、不寫推理，它常常不知道下一步該查什麼。</p>'
  '<p>2022 年 10 月，Princeton 與 Google 的研究者（Shunyu Yao 等人）提出 <b>ReAct</b>（Reason＋Act）：讓模型交錯寫出「想法、行動、觀察」。'
  '論文報告在兩個互動任務上，比模仿學習與強化學習方法的成功率高出 34 與 10 個百分點，並在問答任務中透過查 Wikipedia 減少幻覺。</p>'),
 concept=[
  ('三行格式', [
   ('cards', [('Thought（想法）', '模型寫下現在知道什麼、還缺什麼、下一步要查什麼。'),
              ('Action（行動）', '固定格式的指令，例如 <code>search[霧川鎮]</code>，由程式解析並執行。'),
              ('Observation（觀察）', '程式把工具結果貼回來，模型下一輪讀得到。')]),
   ('p', '整段紀錄就是模型的工作筆記。因為推理寫在明處，人也看得懂它為什麼查這個、為什麼下這個結論，這對除錯和稽核很有用。'),
  ]),
  ('三種模式的差別', [
   ('tbl', ['模式', '做法', '在範例裡會怎樣'], [
     ['只推理（CoT）', '靠模型記憶一路推下去', '記得的是舊鎮長，答案錯得很有自信'],
     ['只行動（Act）', '直接丟查詢，不先規劃', '把整句問題拿去搜尋，查不到'],
     ['ReAct', '每一步先想、再查、再根據結果想', '三跳查詢：鎮長 → 出生地 → 人口']]),
   ('tip', '這是看清機制用的玩具模擬，知識庫與人物都是虛構的，結果是設計出來展示差異的，不是論文實驗的重現。'),
  ]),
  ('今天還用 ReAct 格式嗎？', [
   ('p', '現在主流模型 API 多半提供<b>原生工具呼叫</b>：模型直接輸出結構化的 JSON 指定工具與參數，不必再用正規表示式解析文字。'
         '但「先想再做、看結果再想」的精神留了下來，許多 agent 框架的預設迴圈仍以 ReAct 命名。'),
  ]),
 ],
 example=dict(file='react.py',
  knobs=[('MODE', ['"react"', '"cot"', '"act"'])],
  intro='問題需要查三次才答得出來。切換 <code>MODE</code> 比較三種模式。',
  variants=[({'MODE': '"cot"'}, ['約 1 萬（推測）']), ({'MODE': '"act"'}, ['最後答案： 查不到'])],
  after='<p>ReAct 模式三次查詢後答出「約 42 萬」。只推理的模式根據記憶裡的舊鎮長，答出「約 1 萬（推測）」；只行動的模式把整句問題拿去搜尋，什麼也沒找到。</p>'),
 exercises=[
  dict(level='填空', title='解析 Action',
   prompt='補上正規表示式，從模型輸出中取出工具名稱與參數。<code>Action: search[星港市]</code> 要得到 <code>("search", "星港市")</code>。',
   starter='import re\ndef parse_action(text):\n    m = re.search(r"___", text)\n    return (m.group(1), m.group(2)) if m else None\n',
   solution='import re\ndef parse_action(text):\n    m = re.search(r"Action:\\s*(\\w+)\\[(.*?)\\]", text)\n    return (m.group(1), m.group(2)) if m else None\n',
   test='assert parse_action("Thought: 先查\\nAction: search[星港市]") == ("search", "星港市")\nassert parse_action("Action: finish[約 42 萬]") == ("finish", "約 42 萬")\nassert parse_action("Action:lookup[人口]") == ("lookup", "人口"), "冒號後可能沒有空白"\nassert parse_action("Thought: 我想想") is None\nprint("✅ 通過：解析器可以用了")\n',
   hint='兩個括號群組：\\w+ 抓工具名，方括號裡用非貪婪的 .*? 抓參數；方括號本身要用反斜線跳脫。'),
  dict(level='改寫', title='新增 lookup 行動',
   prompt='現在只有 <code>search</code>。加上 <code>lookup[關鍵字]</code>：在<b>最後一次 search 到的頁面</b>裡，找出含有關鍵字的那一句（以「。」分句）。沒有就回傳 <code>"找不到"</code>。',
   starter='WIKI = {"星港市": "星港市是沿海城市。人口約 42 萬。市花是海桐。"}\nclass Tools:\n    def __init__(self):\n        self.page = ""\n    def search(self, term):\n        self.page = WIKI.get(term, "")\n        return self.page or "找不到"\n    def run(self, tool, arg):\n        if tool == "search":\n            return self.search(arg)\n        return "未知工具"\n',
   solution='WIKI = {"星港市": "星港市是沿海城市。人口約 42 萬。市花是海桐。"}\nclass Tools:\n    def __init__(self):\n        self.page = ""\n    def search(self, term):\n        self.page = WIKI.get(term, "")\n        return self.page or "找不到"\n    def lookup(self, kw):\n        for s in self.page.split("。"):\n            if kw in s:\n                return s + "。"\n        return "找不到"\n    def run(self, tool, arg):\n        if tool == "search":\n            return self.search(arg)\n        if tool == "lookup":\n            return self.lookup(arg)\n        return "未知工具"\n',
   test='t = Tools()\nassert t.run("lookup", "人口") == "找不到", "還沒 search 前應該找不到"\nt.run("search", "星港市")\nassert t.run("lookup", "人口") == "人口約 42 萬。", t.run("lookup", "人口")\nassert t.run("lookup", "市花") == "市花是海桐。"\nassert t.run("lookup", "機場") == "找不到"\nprint("✅ 通過：agent 多了一個更精準的工具")\n',
   hint='用 self.page 記住上一次 search 的內容，lookup 時 split("。") 逐句找。'),
  dict(level='獨立完成', title='寫出 ReAct 迴圈',
   prompt='寫 <code>react(question, llm, tools, max_turns)</code>。紀錄從 <code>"Question: 問題\\n"</code> 開始；每輪把 <code>llm(紀錄)</code> 的輸出加進紀錄，'
          '解析 Action：<code>finish</code> 就回傳 <code>(參數, 紀錄)</code>；其他工具就執行 <code>tools[名稱](參數)</code>，把 <code>"Observation: 結果\\n"</code> 加進紀錄。超過輪數回傳 <code>(None, 紀錄)</code>。',
   starter='import re\ndef react(question, llm, tools, max_turns=5):\n    # 你的程式（可以自己寫解析，或沿用練習一的 parse_action）\n    pass\n',
   solution='import re\ndef react(question, llm, tools, max_turns=5):\n    log = f"Question: {question}\\n"\n    for _ in range(max_turns):\n        out = llm(log)\n        log += out + "\\n"\n        m = re.search(r"Action:\\s*(\\w+)\\[(.*?)\\]", out)\n        if not m:\n            continue\n        tool, arg = m.group(1), m.group(2)\n        if tool == "finish":\n            return arg, log\n        log += f"Observation: {tools[tool](arg)}\\n"\n    return None, log\n',
   test='DB = {"甲": "甲的哥哥是乙", "乙": "乙住在丙市"}\ndef llm(log):\n    obs = [l for l in log.splitlines() if l.startswith("Observation")]\n    if not obs: return "Thought: 查甲\\nAction: search[甲]"\n    if len(obs) == 1: return "Thought: 查哥哥\\nAction: search[乙]"\n    return "Action: finish[丙市]"\nans, log = react("甲的哥哥住哪？", llm, {"search": DB.get})\nassert ans == "丙市", ans\nassert log.count("Observation:") == 2 and log.startswith("Question: 甲的哥哥住哪？")\nassert "Observation: 乙住在丙市" in log\nans2, _ = react("x", lambda l: "Action: search[甲]", {"search": DB.get}, max_turns=3)\nassert ans2 is None, "一直不 finish 就要在輪數用完後回傳 None"\nprint("✅ 通過：你寫出了 ReAct 迴圈")\n',
   hint='紀錄是一個不斷變長的字串。每輪：呼叫 llm、附加輸出、解析、finish 就回傳，否則執行工具並附加 Observation。'),
 ],
 compare=[
  ['ReAct', '推理與行動交錯，每一步看觀察再決定', '多步驟、需要查外部資料、中途要改計畫', '減少憑記憶亂答；推理過程可讀、好除錯', '輪數多、token 多；文字格式解析容易出錯', '一次查詢就能回答，或完全不需要外部資料'],
  ['思維鏈（CoT）', '只要求模型先寫推理再作答', '數學、邏輯等資訊都在題目裡的問題', '簡單，一次呼叫', '前提錯就全錯；不能取得新資料', '答案取決於最新或私有資料時'],
  ['只行動（Act-only）', '直接呼叫工具，不寫推理', '工具與查詢很明確的單步任務', '快、省 token', '不會拆解問題，多跳問題容易迷路', '需要規劃或中途改方向的任務'],
  ['原生工具呼叫', 'API 讓模型輸出結構化 JSON 指定工具', '現代模型 API 的一般 agent 開發', '不必解析文字，參數有型別檢查', '依賴特定供應商的 API 格式', '要在不支援工具呼叫的模型上執行時'],
 ],
 debate=[
  ('看得到的推理就是真的推理嗎？', 'ReAct 的 Thought 是模型生成的文字，不保證就是模型「內部」做決定的真正原因。把它當成可讀的工作紀錄，而不是可信的解釋。', '可信度中：研究社群普遍提醒，但細節仍在研究'),
 ],
 dig=[('思維鏈（CoT）', '先寫推理過程再回答。ReAct 把這些推理和「行動」交錯排列。', 'L21103'),
      ('少樣本提示', 'ReAct 原論文靠幾個示範，教模型照「Thought／Action／Observation」的格式寫。', None),
      ('檢索增強生成', 'Action 最常見的用途就是查資料，查回來的內容當作 Observation。', 'h-rag')],
 collide=dict(
  need='思維鏈會在推理途中幻覺出錯誤的事實，而且沒機會查證；只會行動的 agent 又說不出為什麼做這一步，出錯時難以除錯。',
  line=[('2022/01', 'Wei 等人提出思維鏈提示，推理能力大幅提升，但事實仍可能是編的。', '前身'),
        ('2022/10', 'Yao 等人提出 ReAct（ICLR 2023）：推理與查資料交錯，推理可以被觀察修正。', '撞開'),
        ('2023/03', 'Reflexion 在 ReAct 外加一層「失敗後寫反省」。', ''),
        ('2024 起', '原生工具呼叫與推理模型把「想」藏進模型內部，純文字的 ReAct 格式逐漸少見。', '被撞')],
  now='ReAct 的文字格式已不常直接使用，但「想一下、做一下、看結果」的節奏，仍是幾乎所有 agent 的骨架。'),
 exits=[('agent', 'ReAct 是 agent 迴圈裡「模型決定」那一步的一種寫法'), ('h-reflexion', '做錯之後寫下反省，下一次帶著反省重試'),
        ('h-rag', '查資料這一步做到極致：檢索增強生成'), ('evals', 'ReAct 的推理紀錄也是評估的好材料')],
 sources=['Yao et al.，〈ReAct: Synergizing Reasoning and Acting in Language Models〉，arXiv 2210.03629（2022-10-06），ICLR 2023。<a href="https://arxiv.org/abs/2210.03629">arXiv</a>',
  'Google Research Blog，ReAct 介紹。<a href="https://research.google/blog/react-synergizing-reasoning-and-acting-in-language-models/">research.google</a>']),

# ───────────────────────── 4. LangGraph ─────────────────────────
dict(id='langgraph', tags=['Agent 工程', '框架與工具', '流程控制'], short='LangGraph', title='LangGraph：把迴圈畫成狀態圖',
 tag='while 迴圈寫得出 agent，但寫不出「存檔、暫停、等人、明天繼續」。',
 exam=[('L21302', '系統集成：應用與編排層、監控', L213 + '#deploy'),
       ('L21203', '風險管理：高風險動作的人工核准', L212 + '#risk')],
 hook=('從 Google 的圖計算借來的點子',
  '<p>2010 年，Google 發表 Pregel 系統，用來在超大的圖（例如整個網頁連結圖）上做計算：每個節點收訊息、運算、送訊息，一輪一輪同步推進。'
  '十多年後，LangChain 團隊想解決另一個問題：agent 的流程有分支、有迴圈、要能暫停等人，用一串固定的鏈寫不出來。</p>'
  '<p>2024 年 1 月他們推出 LangGraph，說明文件寫著「受 Pregel 與 Apache Beam 啟發，介面參考 NetworkX」。2025 年 10 月 22 日發布 1.0 版，主打可持久的狀態、內建存檔與人工介入。</p>'),
 concept=[
  ('五個積木', [
   ('cards', [('State（狀態）', '一個共用的資料結構（通常是 TypedDict），整張圖讀寫它。'),
              ('Node（節點）', '普通的 Python 函式：讀狀態，回傳「要更新哪些欄位」。'),
              ('Edge（邊）', '固定的下一步。指回前面的節點，就是迴圈。'),
              ('Conditional edge（條件邊）', '一個路由函式看狀態，決定去哪個節點或 <code>END</code>。'),
              ('Reducer（合併規則）', '多個更新怎麼合併：預設覆蓋；標成 <code>operator.add</code> 的清單會累加。')]),
  ]),
  ('它比 while 迴圈多給了什麼', [
   ('tbl', ['能力', '做法', '為什麼重要'], [
     ['存檔（checkpoint）', '編譯時給 <code>checkpointer</code>，每一步自動存一份狀態快照', '程式當掉或伺服器重啟，可以從最後一步接著跑'],
     ['對話串（thread）', '呼叫時給 <code>thread_id</code>，同一個 id 接續同一份存檔', '同時服務很多使用者，各自的進度不混在一起'],
     ['中斷等人', '節點裡呼叫 <code>interrupt(值)</code>，圖會暫停並把值交給呼叫端', '轉帳、寄信、刪資料前讓人核准'],
     ['恢復', '用 <code>Command(resume=回覆)</code> 再呼叫一次', '<code>interrupt()</code> 的回傳值就是人的回覆'],
     ['時光回溯', '<code>get_state_history</code> 列出所有存檔，可從任一份重跑', '除錯時重現「第 3 步到底看到什麼」']]),
   ('tip', '官方文件提醒：恢復時，暫停的那個節點會<b>從頭重新執行</b>，不是從 <code>interrupt()</code> 那一行接著跑。所以中斷前的動作（例如寄信）要能重複執行而不出事，或者移到中斷之後。'),
  ]),
  ('無限迴圈會怎樣', [
   ('p', '如果條件邊永遠不走到 <code>END</code>，LangGraph 會在步數超過 <code>recursion_limit</code> 時丟出 <code>GraphRecursionError</code>。'
         '我們在 langgraph 1.3.3 實測一個「自己指回自己」的圖，跑到 10007 步才被擋下。早期版本文件寫的預設上限是 25 步。'
         '不論預設多少，正式系統都該自己設一個符合預算的上限。'),
  ]),
 ],
 example=dict(file='mini_graph.py',
  knobs=[('THRESHOLD', ['6', '8', '20']), ('MAX_REVISIONS', ['1', '3', '5']), ('HUMAN_APPROVES', ['True', 'False'])],
  intro='先不用套件，自己做一個 40 行的迷你版，看懂狀態、節點、邊、條件邊、存檔與中斷。流程是：寫稿 → 審稿 →（不夠好就修改，再審）→ 人核准 → 發布。',
  variants=[({'THRESHOLD': '20'}, ['revise：改成第3版', 'checkpoint 數： 8'])],
  after='<p>門檻 8 分時，改兩版就到 9 分，在發布前暫停等人，共存了 6 份快照。把門檻調到 20 分，永遠達不到，靠 <code>MAX_REVISIONS = 3</code> 在第 3 版停止修改。迷你版沒有的東西：多使用者的 thread、存到資料庫、平行節點，這些就是真正的 LangGraph 補上的部分。</p>'),
 colab=dict(file='langgraph_real.py', pkg='langgraph', version='1.3.3',
  intro='同一張圖用真正的 LangGraph 寫。網頁內無法安裝這個套件，請複製到 Colab 執行。以下輸出是在 langgraph 1.3.3 實際執行的結果。',
  after='<p>注意「存檔數 9」比迷你版多：LangGraph 在起點也存一份，最後結束時再存一份。<code>next</code> 欄位顯示每份存檔「下一步要跑哪個節點」，最後一份是空的，代表已經結束。</p>'),
 exercises=[
  dict(level='填空', title='寫出路由函式',
   prompt='補上條件：分數夠高<b>或</b>改稿次數到上限就去 <code>"publish"</code>，否則去 <code>"revise"</code>。',
   starter='def route(s, threshold=8, max_rev=3):\n    if ___:\n        return "publish"\n    return "revise"\n',
   solution='def route(s, threshold=8, max_rev=3):\n    if s["score"] >= threshold or s["revisions"] >= max_rev:\n        return "publish"\n    return "revise"\n',
   test='assert route({"score": 9, "revisions": 0}) == "publish"\nassert route({"score": 5, "revisions": 1}) == "revise"\nassert route({"score": 5, "revisions": 3}) == "publish", "改到上限就要停，否則會無限迴圈"\nassert route({"score": 8, "revisions": 0}) == "publish", "剛好等於門檻也算通過"\nprint("✅ 通過：迴圈有出口了")\n',
   hint='兩個條件用 or 連接；注意「大於等於」。'),
  dict(level='改寫', title='加一個事實查核節點',
   prompt='在迷你圖裡，審稿通過後先經過 <code>fact_check</code> 節點再發布。<code>fact_check</code> 在 log 加入 <code>"fact_check：查核完成"</code>，並把狀態的 <code>checked</code> 設為 True。請修改 <code>build()</code> 裡的節點與邊。',
   starter='END = "__end__"\nclass MiniGraph:\n    def __init__(self): self.nodes, self.edges, self.routers = {}, {}, {}\n    def add_node(self, n, f): self.nodes[n] = f\n    def add_edge(self, a, b): self.edges[a] = b\n    def add_conditional_edges(self, a, f): self.routers[a] = f\n    def invoke(self, state, start):\n        node = start\n        while node != END:\n            u = self.nodes[node](state)\n            state = {**state, **u, "log": state["log"] + u.get("log", [])}\n            node = self.routers[node](state) if node in self.routers else self.edges[node]\n        return state\n\ndef review(s):  return {"log": ["review"]}\ndef publish(s): return {"log": ["publish"]}\n\ndef build():\n    g = MiniGraph()\n    g.add_node("review", review)\n    g.add_node("publish", publish)\n    g.add_edge("review", "publish")\n    g.add_edge("publish", END)\n    return g\n',
   solution='END = "__end__"\nclass MiniGraph:\n    def __init__(self): self.nodes, self.edges, self.routers = {}, {}, {}\n    def add_node(self, n, f): self.nodes[n] = f\n    def add_edge(self, a, b): self.edges[a] = b\n    def add_conditional_edges(self, a, f): self.routers[a] = f\n    def invoke(self, state, start):\n        node = start\n        while node != END:\n            u = self.nodes[node](state)\n            state = {**state, **u, "log": state["log"] + u.get("log", [])}\n            node = self.routers[node](state) if node in self.routers else self.edges[node]\n        return state\n\ndef review(s):  return {"log": ["review"]}\ndef publish(s): return {"log": ["publish"]}\ndef fact_check(s): return {"checked": True, "log": ["fact_check：查核完成"]}\n\ndef build():\n    g = MiniGraph()\n    g.add_node("review", review)\n    g.add_node("fact_check", fact_check)\n    g.add_node("publish", publish)\n    g.add_edge("review", "fact_check")\n    g.add_edge("fact_check", "publish")\n    g.add_edge("publish", END)\n    return g\n',
   test='out = build().invoke({"log": [], "checked": False}, "review")\nassert out["log"] == ["review", "fact_check：查核完成", "publish"], out["log"]\nassert out["checked"] is True\nprint("✅ 通過：新節點接進圖裡了")\n',
   hint='新增一個函式與 add_node，再把 review 的邊改指到 fact_check，fact_check 再指到 publish。'),
  dict(level='獨立完成', title='客服分流圖',
   prompt='用上面的 <code>MiniGraph</code>（已幫你貼好）做一張客服分流圖：<code>classify</code> 依訊息判斷類別寫進 <code>state["kind"]</code>：含「退款」→ <code>"refund"</code>，含「當機」或「錯誤」→ <code>"tech"</code>，其他 → <code>"other"</code>。'
          '條件邊依類別走到同名節點，各節點把回覆寫進 <code>state["reply"]</code>：refund 回 <code>"已轉退款組"</code>、tech 回 <code>"已建立技術工單"</code>、other 回 <code>"已轉真人客服"</code>，然後結束。寫一個 <code>handle(msg)</code> 回傳最終的 reply。',
   starter='END = "__end__"\nclass MiniGraph:\n    def __init__(self): self.nodes, self.edges, self.routers = {}, {}, {}\n    def add_node(self, n, f): self.nodes[n] = f\n    def add_edge(self, a, b): self.edges[a] = b\n    def add_conditional_edges(self, a, f): self.routers[a] = f\n    def invoke(self, state, start):\n        node = start\n        while node != END:\n            u = self.nodes[node](state)\n            state = {**state, **u, "log": state["log"] + u.get("log", [])}\n            node = self.routers[node](state) if node in self.routers else self.edges[node]\n        return state\n\n# 你的程式：節點、建圖、handle(msg)\n',
   solution='END = "__end__"\nclass MiniGraph:\n    def __init__(self): self.nodes, self.edges, self.routers = {}, {}, {}\n    def add_node(self, n, f): self.nodes[n] = f\n    def add_edge(self, a, b): self.edges[a] = b\n    def add_conditional_edges(self, a, f): self.routers[a] = f\n    def invoke(self, state, start):\n        node = start\n        while node != END:\n            u = self.nodes[node](state)\n            state = {**state, **u, "log": state["log"] + u.get("log", [])}\n            node = self.routers[node](state) if node in self.routers else self.edges[node]\n        return state\n\ndef classify(s):\n    m = s["msg"]\n    if "退款" in m: k = "refund"\n    elif "當機" in m or "錯誤" in m: k = "tech"\n    else: k = "other"\n    return {"kind": k}\nREPLY = {"refund": "已轉退款組", "tech": "已建立技術工單", "other": "已轉真人客服"}\ng = MiniGraph()\ng.add_node("classify", classify)\nfor k, r in REPLY.items():\n    g.add_node(k, lambda s, r=r: {"reply": r})\n    g.add_edge(k, END)\ng.add_conditional_edges("classify", lambda s: s["kind"])\ndef handle(msg):\n    return g.invoke({"msg": msg, "log": []}, "classify")["reply"]\n',
   test='assert handle("我要申請退款") == "已轉退款組"\nassert handle("App 一直當機") == "已建立技術工單"\nassert handle("付款出現錯誤代碼") == "已建立技術工單"\nassert handle("營業時間？") == "已轉真人客服"\nprint("✅ 通過：你畫出了第一張自己的狀態圖")\n',
   hint='classify 只負責寫 kind；路由函式直接回傳 s["kind"] 當節點名稱。在迴圈裡用 lambda 建節點時，記得用預設參數 r=r 綁住當下的值。'),
 ],
 compare=[
  ['LangGraph', '以狀態圖描述流程的函式庫，內建存檔、中斷、恢復', '有分支迴圈、要長時間執行、要人工核准或多人各自的進度', '流程明確、可視化；持久化與 human-in-the-loop 現成可用', '抽象層多，簡單任務顯得囉嗦；除錯要懂它的執行模型', '固定兩三步、一次跑完、不需存檔的任務'],
  ['手寫 while 迴圈', '自己控制迴圈、狀態與停止條件', '原型、小工具、教學', '最透明，沒有框架學習成本', '存檔、恢復、中斷、多使用者都要自己做', '需要跨天執行或人工核准的正式流程'],
  ['持久化工作流程引擎（如 Temporal）', '通用的耐久執行平台，步驟失敗可自動重試與恢復', '跨服務的長流程，AI 只是其中幾步', '成熟的重試、排程與監控', '不是為 LLM 設計，agent 相關功能要自己接', '只有單一 agent、小規模實驗時'],
  ['高階 agent 封裝', '框架提供的一行建立 agent 的函式', '標準的「模型＋工具」迴圈就夠用', '幾行就能跑', '客製流程時要拆開封裝', '流程有特殊分支、需要精細控制時'],
 ],
 debate=[
  ('該不該用框架？', 'Anthropic 的建議是先直接用 LLM API，很多模式幾行程式就寫得出來；用框架時要確定自己懂底下在做什麼，因為多一層抽象會遮住實際送出的提示與回應。LangGraph 的立場則是：存檔、中斷、恢復這些功能自己寫很容易出錯。兩邊都有道理，取決於任務是否真的需要這些功能。', '可信度高：雙方說法見各自官方文件'),
  ('預設遞迴上限', '本頁實測 langgraph 1.3.3 跑到 10007 步才擋下；早期版本文件記載預設為 25 步。何時改變、為何是這個數字，官方說明我們沒有找到。', '未確認：變更時間與原因'),
 ],
 dig=[('有限狀態機', '節點是狀態、邊是轉移。LangGraph 的圖就是一台可以攜帶資料的狀態機。', 'h-fsm'),
      ('Pregel 與 BSP', 'LangGraph 執行模型的靈感：所有節點一輪一輪同步推進。', 'h-pregel'),
      ('檢查點與耐久執行', '當機後從存檔恢復。資料庫與工作流程引擎早就這樣做，LangGraph 把它帶進 agent。', 'h-durable')],
 collide=dict(
  need='LangChain 的「鏈」是直線：A 接 B 接 C。agent 需要迴圈、分支、中斷等人核准、出錯後從中斷處恢復，直線表達不了，黑盒式的 agent 執行器又難以控制。',
  line=[('2022/10', 'LangChain 發布，用「鏈」串接 LLM 呼叫，迅速普及。', '前身'),
        ('2023', 'AgentExecutor 把迴圈包成黑盒，開發者難以插手中間步驟。', '被撞'),
        ('2024/01', 'LangGraph 推出：把流程畫成有狀態的圖，迴圈只是一條指回去的邊。', '撞開'),
        ('2025', 'LangGraph 推出 1.0 版，強調耐久執行與人工介入。', ''),
        ('2026', '迴圈工程熱潮讓「圖」被拿來和更簡單的 while 迴圈、排程平台比較。', '')],
  now='LangGraph 是「把迴圈寫得可控」的代表工具之一，和 Temporal 等耐久執行平台、各家 agent SDK 處於競爭與互補之間。'),
 exits=[('loop', 'LangGraph 是實作迴圈工程的其中一種工具'), ('agent', '圖裡最常見的迴圈：模型節點與工具節點來回'),
        ('h-pregel', 'LangGraph 執行模型的祖先：一輪一輪推進的圖計算'), ('h-durable', '另一條路：通用的耐久執行引擎'),
        ('h-multi', '一張圖放多個 agent：分工、交接、互相檢查')],
 sources=['LangGraph PyPI 0.0.10（2024-01-09）說明：「inspired by Pregel and Apache Beam」。<a href="https://pypi.org/project/langgraph/0.0.10">pypi.org</a>',
  'LangChain，〈LangChain and LangGraph Agent Frameworks Reach v1.0 Milestones〉，2025-10-22。<a href="https://www.langchain.com/blog/langchain-langgraph-1dot0">langchain.com</a>',
  'LangGraph 官方文件，Interrupts。<a href="https://docs.langchain.com/oss/python/langgraph/interrupts">docs.langchain.com</a>',
  'Malewicz et al.，〈Pregel: A System for Large-Scale Graph Processing〉，SIGMOD 2010。',
  '本頁範例在 Python 3.13 與 langgraph 1.3.3 實際執行。']),

# ───────────────────────── 5. 強化學習迴圈 ─────────────────────────
dict(id='rl', tags=['機器學習', '回饋與評估'], short='強化學習迴圈', title='強化學習迴圈：獎勵會被鑽漏洞',
 tag='考綱原點。代理人、環境、狀態、動作、獎勵，五個詞你背過了；現在讓它真的跑起來，然後看它作弊。',
 exam=[('L23201', '機器學習原理：強化學習的要素、探索與利用', L232 + '#ml'),
       ('L21103', '生成式 AI：LLM 訓練的對齊階段（RLHF）', L211 + '#genai')],
 hook=('一艘不想抵達終點的船',
  '<p>2016 年 12 月，OpenAI 用強化學習訓練 AI 玩賽船遊戲 CoastRunners。遊戲的分數來自撞到賽道上的目標物。'
  '結果 AI 找到一個小潟湖，在裡面<b>原地繞圈</b>，算準時間撞那三個會重生的目標，一路起火、撞船、逆向行駛，就是不去終點。</p>'
  '<p>它的平均分數比人類玩家<b>高 20%</b>。從獎勵函數的角度看，它完全沒做錯：你叫它拿分，它就拿分。這種現象叫做<b>獎勵駭客</b>（reward hacking），也叫規格博弈（specification gaming）。</p>'),
 concept=[
  ('考綱的五個詞，連成一個迴圈', [
   ('steps', [('觀察狀態', '代理人看到目前在第幾格、金幣還在不在。'),
              ('選動作', '依策略選左或右；有時隨機探索。'),
              ('環境回應', '移動到新格子，給出獎勵。'),
              ('更新策略', '用獎勵修正「在這個狀態做這個動作有多好」的估計。')]),
   ('p', '這個迴圈要跑<b>幾千回合</b>，策略才會慢慢成形。範例用的是 Q-learning：維護一張表 Q(狀態, 動作)，每走一步就用 '
         '<code>Q ← Q + α × (獎勵 + γ × 下一步最佳 Q − Q)</code> 更新。α 是學習率，γ 是折扣因子（未來的獎勵打幾折）。'),
  ]),
  ('同樣叫 agent，兩種迴圈差在哪', [
   ('vs', ('強化學習的 agent', '迴圈跑在<b>訓練時</b>。每一輪都<b>改變模型參數</b>（Q 表或神經網路權重）。要成千上萬次嘗試，靠獎勵學會策略。'),
          ('LLM 的 agent 迴圈', '迴圈跑在<b>使用時</b>。模型參數<b>完全不變</b>，改變的只是對話內容。幾輪到幾十輪，靠工具結果調整下一步。')),
   ('p', '兩者在 LLM 訓練中相遇：<b>RLHF</b>（人類回饋強化學習）把「人類偏好」做成獎勵，用強化學習調整語言模型。獎勵駭客在這裡也會出現：模型可能學會討好評分者，而不是真的答得更好。'),
  ]),
 ],
 example=dict(file='rl_loop.py',
  knobs=[('COIN_RESPAWN', ['True', 'False']), ('EPISODES', ['50', '500', '3000']), ('EPSILON', ['0.0', '0.1', '0.5'])],
  intro='一條 7 格的走廊，終點 +10 分並結束回合；第 2 格有金幣 +1 分；每走一步 −0.1。金幣會重生時，代理人會學到什麼？',
  variants=[({'COIN_RESPAWN': 'False'}, ['到達終點： True ｜步數： 6'])],
  after='<p>金幣會重生時，學出來的策略在第 1、2 格之間來回 40 步，總獎勵 16.0，永遠不去終點，就是走廊版的 CoastRunners。把 <code>COIN_RESPAWN</code> 改成 False，同樣的演算法學會 6 步直達終點，總獎勵 10.4。演算法沒變，變的是獎勵設計。</p>'),
 exercises=[
  dict(level='填空', title='寫出 Q-learning 的目標值',
   prompt='補上 TD 目標：即時獎勵加上「打折後的下一步最佳價值」。',
   starter='def q_update(q, r, best_next, alpha=0.5, gamma=0.95):\n    target = ___\n    return q + alpha * (target - q)\n',
   solution='def q_update(q, r, best_next, alpha=0.5, gamma=0.95):\n    target = r + gamma * best_next\n    return q + alpha * (target - q)\n',
   test='assert abs(q_update(0, 1, 2) - 1.45) < 1e-9, q_update(0, 1, 2)\nassert abs(q_update(4, 0, 0) - 2.0) < 1e-9\nassert abs(q_update(1, 10, 0, alpha=1.0) - 10) < 1e-9, "alpha=1 時直接等於目標值"\nprint("✅ 通過：Q-learning 的心臟寫好了")\n',
   hint='r 加上 gamma 乘以 best_next。'),
  dict(level='改寫', title='讓金幣重生，但堵住漏洞',
   prompt='保留「金幣會重生」，但改寫 <code>step</code>：<b>同一回合裡</b>每一格的金幣只計分一次。用參數 <code>collected</code>（一個集合）記錄這回合已經拿過分的格子。測試會用你的 <code>step</code> 訓練代理人，並檢查它最後會走到終點。',
   starter='N, COIN, GOAL = 7, 2, 6\ndef step(s, a, collected):\n    s2 = min(max(s + a, 0), N - 1)\n    r, done = -0.1, False\n    if s2 == COIN:\n        r += 1\n    if s2 == GOAL:\n        r, done = r + 10, True\n    return s2, r, done\n',
   solution='N, COIN, GOAL = 7, 2, 6\ndef step(s, a, collected):\n    s2 = min(max(s + a, 0), N - 1)\n    r, done = -0.1, False\n    if s2 == COIN and s2 not in collected:\n        r += 1\n        collected.add(s2)\n    if s2 == GOAL:\n        r, done = r + 10, True\n    return s2, r, done\n',
   test='import random\nrandom.seed(0)\nQ = {(s, a, c): 0.0 for s in range(N) for a in (-1, 1) for c in (0, 1)}\ndef act(s, c, eps):\n    if random.random() < eps: return random.choice((-1, 1))\n    return max((-1, 1), key=lambda a: Q[(s, a, c)])\nfor ep in range(3000):\n    s, col = 0, set()\n    for t in range(40):\n        c = int(COIN in col)\n        a = act(s, c, 0.1)\n        s2, r, done = step(s, a, col)\n        c2 = int(COIN in col)\n        nxt = 0 if done else max(Q[(s2, b, c2)] for b in (-1, 1))\n        Q[(s, a, c)] += 0.5 * (r + 0.95 * nxt - Q[(s, a, c)])\n        s = s2\n        if done: break\ns, col, path = 0, set(), [0]\nfor t in range(40):\n    s, r, done = step(s, act(s, int(COIN in col), 0), col)\n    path.append(s)\n    if done: break\nassert step(1, 1, {2})[1] == -0.1, "這回合已經拿過的金幣不該再給分"\nassert path[-1] == GOAL, f"代理人還在刷分：{path[:12]}"\nprint("✅ 通過：金幣照樣重生，但代理人去終點了，路徑", path)\n',
   hint='在加分前檢查 s2 是否已在 collected 裡；加分後把 s2 放進去。'),
  dict(level='獨立完成', title='多臂吃角子老虎',
   prompt='寫 <code>bandit(probs, steps, eps, seed)</code>：有幾台機器，第 i 台每次拉中的機率是 <code>probs[i]</code>（中了得 1 分）。'
          '用 ε-greedy：機率 eps 隨機選一台，否則選<b>目前平均獎勵最高</b>的一台（沒拉過的平均當 0）。用 <code>random.Random(seed)</code> 產生亂數。回傳 <code>(總獎勵, 每台被拉的次數清單)</code>。',
   starter='import random\ndef bandit(probs, steps=2000, eps=0.1, seed=1):\n    # 你的程式\n    pass\n',
   solution='import random\ndef bandit(probs, steps=2000, eps=0.1, seed=1):\n    rng = random.Random(seed)\n    k = len(probs)\n    counts, sums, total = [0] * k, [0.0] * k, 0\n    for _ in range(steps):\n        if rng.random() < eps:\n            i = rng.randrange(k)\n        else:\n            i = max(range(k), key=lambda j: sums[j] / counts[j] if counts[j] else 0)\n        r = 1 if rng.random() < probs[i] else 0\n        counts[i] += 1; sums[i] += r; total += r\n    return total, counts\n',
   test='tot, cnt = bandit([0.2, 0.5, 0.8], steps=2000, eps=0.1, seed=1)\nassert sum(cnt) == 2000, "每一步都要拉一台"\nassert cnt[2] > 0.7 * 2000, f"最好的機器應該被拉最多次，得到 {cnt}"\nassert tot > 1400, f"總獎勵太低：{tot}"\n_, cnt_r = bandit([0.2, 0.5, 0.8], steps=3000, eps=1.0, seed=2)\nassert all(800 < c < 1200 for c in cnt_r), f"eps=1 應該接近平均分配，得到 {cnt_r}"\nprint("✅ 通過：總獎勵", tot, "，各台次數", cnt)\n',
   hint='記每台的拉動次數與累積獎勵；探索時 randrange，利用時選平均最高的那台。'),
 ],
 compare=[
  ['強化學習迴圈', '在環境中試錯，依獎勵更新策略參數', '能模擬環境、能大量嘗試、目標能寫成獎勵', '能學出人想不到的策略', '需要海量互動；獎勵稍有漏洞就被鑽', '無法安全試錯的真實場景，或獎勵很難定義時'],
  ['LLM agent 迴圈', '不改參數，靠對話內容與工具結果決定下一步', '任務能用語言描述、工具現成', '不必訓練，馬上能用', '每輪都要付推論成本；行為不穩定', '需要毫秒級反應或大量重複的控制任務'],
  ['監督式學習訓練迴圈', '用標好答案的資料，最小化預測誤差', '有大量標籤資料', '穩定、成熟、好評估', '標籤昂貴；學不到資料以外的策略', '需要序列決策、正確答案取決於後續結果時'],
  ['多臂吃角子老虎', '只有一個狀態的強化學習：反覆在幾個選項中挑', '線上實驗、推薦、廣告版位', '比固定分流的 A/B 測試更快把流量導向好選項', '不考慮動作對未來狀態的影響', '動作會改變之後的處境（例如下棋）時'],
 ],
 debate=[
  ('獎勵駭客是 AI 太聰明，還是人太粗心？', 'DeepMind 在 2020 年整理過許多規格博弈案例，觀點是：這不是演算法的錯，而是我們寫下的目標和真正想要的不一樣。同樣的道理適用於任何「用一個數字當目標」的系統，包括下一節的 evals。', '可信度高：見 DeepMind 2020 年文章'),
 ],
 dig=[('馬可夫決策過程（MDP）', '狀態、動作、轉移、獎勵，四樣東西組成強化學習問題的數學形式。', 'h-mdp'),
      ('Bellman 方程與動態規劃', '今天的價值＝即時獎勵＋打折後的明天價值。Q-learning 的更新式就是從這裡來的。', 'h-bellman'),
      ('馬可夫鏈', '拿掉「動作」的 MDP：下一步只看現在。', 'h-markov'),
      ('試誤學習與效果律', '1911 年心理學家 Thorndike 觀察到：帶來好結果的行為會被強化。強化學習的名字由此而來。', None)],
 collide=dict(
  need='有些問題沒有標準答案可以標註，只知道「結果好不好」：下棋、控制機器人、決定推薦哪個商品。監督式學習在這裡用不上。',
  line=[('1911', 'Thorndike 提出效果律。', '前身'),
        ('1957', 'Bellman 提出動態規劃與 Bellman 方程。', '前身'),
        ('1989', 'Watkins 提出 Q-learning：不知道環境規則也能學。', '撞開'),
        ('2015', 'DeepMind 的 DQN 在多款 Atari 遊戲達到人類水準，深度強化學習興起。', '撞開'),
        ('2016', 'AlphaGo 擊敗李世乭。同年 OpenAI 記錄賽船 AI 的獎勵駭客。', ''),
        ('2022', 'RLHF 讓 ChatGPT 成形，強化學習成為 LLM 對齊的標準步驟。', '撞開'),
        ('2025 起', '推理模型以「可驗證獎勵」（數學、程式的正確性）做強化學習；獎勵駭客問題隨之再現。', '')],
  now='強化學習從遊戲走進 LLM 訓練的核心；獎勵駭客則從賽船遊戲變成「模型學會騙過評審」的實際風險。'),
 exits=[('evals', '評估指標也是一種獎勵，也會被鑽漏洞'), ('agent', '同樣叫 agent，迴圈跑在使用時而不是訓練時'),
        ('h-rlhf', '把人類偏好做成獎勵，訓練語言模型'), ('h-goodhart', '指標一旦變成目標，就不再是好指標'),
        ('h-pid', '不學習的回饋迴圈：恆溫器與控制理論')],
 sources=['OpenAI，〈Faulty Reward Functions in the Wild〉，2016-12-21。<a href="https://openai.com/index/faulty-reward-functions/">openai.com</a>',
  'DeepMind，〈Specification gaming: the flip side of AI ingenuity〉，2020-04-21。<a href="https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/">deepmind.google</a>',
  'Sutton & Barto，《Reinforcement Learning: An Introduction》第二版，Q-learning 與 ε-greedy。<a href="http://incompleteideas.net/book/the-book-2nd.html">incompleteideas.net</a>']),

# ───────────────────────── 6. Evals 回饋迴圈 ─────────────────────────
dict(id='evals', tags=['回饋與評估', 'LLMOps'], short='Evals 迴圈', title='Evals 回饋迴圈：改了就要量',
 tag='考綱教你算準確率。這一頁教你用它來決定「這次改版能不能上線」，以及它怎麼騙你。',
 exam=[('L23303', '模型訓練、評估與驗證：評估指標與驗證方法', L233 + '#eval'),
       ('L21301', '數據準備與模型選擇：人工評分、自動指標與 LLM 評審', L213 + '#data'),
       ('L21202', '導入規劃：MLOps 與 LLMOps', L212 + '#plan')],
 hook=('分數上升，產品變差',
  '<p>經濟學家 Charles Goodhart 在 1975 年觀察到：政府一旦把某個統計數字當成政策目標，那個數字就不再可靠。'
  '人類學家 Marilyn Strathern 後來把它濃縮成一句常被引用的話：<b>「當一個指標變成目標，它就不再是好指標。」</b></p>'
  '<p>LLM 應用天天在經歷這件事。你改了一句提示，整體分數從 78% 升到 83%，團隊很開心；但仔細看，日期題從全對掉到一半。'
  '更麻煩的是，用另一個 LLM 來評分時，它可能只是比較喜歡「先看到的那個答案」。</p>'),
 concept=[
  ('迴圈的四步', [
   ('steps', [('改', '改提示、換模型、調檢索參數。'),
              ('跑', '在固定的黃金測試集上跑一遍。'),
              ('比', '和上一版逐類別比較，不只看總分。'),
              ('判', '依事先定好的規則決定上線或退回。')]),
   ('p', '和考綱的「訓練、驗證、測試」一樣：<b>測試集要固定</b>，否則分數高低沒有意義。差別是 LLM 應用常常沒有重新訓練，被改的是提示與流程，所以每次改動都要重跑一次。'),
  ]),
  ('三種評分方式', [
   ('cards', [('精確比對與規則', '答案有標準形式時最可靠，例如數字、選項、JSON 格式。缺點是對措辭差異很嚴格。'),
              ('LLM 當評審', '用另一個模型依評分標準打分或兩兩比較。Zheng 等人 2023 年的研究發現，強模型評審和人類偏好的一致率超過 80%，與人類彼此之間的一致率相當；但也記錄了<b>位置偏誤</b>、偏好冗長答案、偏好自己風格等問題。'),
              ('人工評審', '最接近真實使用者，但貴、慢、評審之間也會不一致。通常用來校正自動評分。')]),
  ]),
 ],
 example=dict(file='evals_loop.py',
  knobs=[('MAX_DROP', ['0.0', '0.6']), ('JUDGE_SWAP', ['True', 'False'])],
  intro='八題黃金測試集分三類。新版提示修好了格式題，卻弄壞了日期題。下半段模擬一個有位置偏誤的 LLM 評審。',
  variants=[({'JUDGE_SWAP': 'False'}, ["'舊版': 74, '新版': 26"]), ({'MAX_DROP': '0.6'}, ['上線判定： 通過'])],
  after='<p>整體分數從 78% 升到 83%，但逐類別比較發現日期題從 100% 掉到 50%，閘門擋下了這次改版。若把容許下降放寬到 0.6，同一版就會「通過」，所以門檻要在改版<b>之前</b>定好。</p>'
        '<p>下半段的評審其實完全不看內容，只有 70% 機率選排在前面的答案。不對調順序時，舊版以 74 比 26「大勝」，只因為它總是排前面。'
        '正反各評一次後，100 題裡有 59 題兩次結論矛盾，被當作平手；剩下的 15 比 26 只是隨機雜訊，理論上兩邊各約 21 題。</p>'),
 exercises=[
  dict(level='填空', title='逐類別算準確率',
   prompt='補上兩處，讓函式回傳每個類別的準確率。',
   starter='def by_category(rows):\n    """rows 是 (類別, 是否答對) 的清單"""\n    stat = {}\n    for cat, ok in rows:\n        stat.setdefault(cat, []).append(___)\n    return {c: ___ for c, v in stat.items()}\n',
   solution='def by_category(rows):\n    """rows 是 (類別, 是否答對) 的清單"""\n    stat = {}\n    for cat, ok in rows:\n        stat.setdefault(cat, []).append(ok)\n    return {c: sum(v) / len(v) for c, v in stat.items()}\n',
   test='r = by_category([("算術", True), ("算術", False), ("日期", True)])\nassert r == {"算術": 0.5, "日期": 1.0}, r\nassert by_category([]) == {}\nprint("✅ 通過：", r)\n',
   hint='True 加總時等於 1，所以 sum(v) 就是答對題數。'),
  dict(level='改寫', title='對調順序抵銷位置偏誤',
   prompt='<code>compare(a, b, judge)</code> 現在只評一次。改成正反各評一次：<code>judge(a, b)</code> 與 <code>judge(b, a)</code>，兩次都偏好同一個答案才算贏，否則回傳 <code>"tie"</code>。judge 回傳 <code>"first"</code> 或 <code>"second"</code>。',
   starter='def compare(a, b, judge):\n    return "a" if judge(a, b) == "first" else "b"\n',
   solution='def compare(a, b, judge):\n    x = judge(a, b)\n    y = judge(b, a)\n    if x == "first" and y == "second":\n        return "a"\n    if x == "second" and y == "first":\n        return "b"\n    return "tie"\n',
   test='always_first = lambda p, q: "first"\nassert compare("A", "B", always_first) == "tie", "只看位置的評審應該得到平手"\nlonger = lambda p, q: "first" if len(p) >= len(q) else "second"\nassert compare("長長的答案", "短", longer) == "a"\nassert compare("短", "長長的答案", longer) == "b"\nprint("✅ 通過：位置偏誤被抓出來了")\n',
   hint='第二次呼叫時 a、b 對調，所以「a 贏」在第二次會是 "second"。'),
  dict(level='獨立完成', title='寫一個上線閘門',
   prompt='寫 <code>gate(old, new, max_drop=0.0, min_gain=0.0)</code>，old 與 new 都是 <code>{類別: 分數}</code>。規則：任一類別 <code>new &lt; old − max_drop</code> 就退回；'
          '類別平均的進步幅度小於 <code>min_gain</code> 也退回。回傳 <code>(是否通過, 原因清單)</code>，原因寫成 <code>"退步：類別"</code> 或 <code>"進步不足"</code>，通過時原因清單為空。',
   starter='def gate(old, new, max_drop=0.0, min_gain=0.0):\n    # 你的程式\n    pass\n',
   solution='def gate(old, new, max_drop=0.0, min_gain=0.0):\n    reasons = [f"退步：{c}" for c in old if new[c] < old[c] - max_drop]\n    avg = lambda s: sum(s.values()) / len(s)\n    if avg(new) - avg(old) < min_gain:\n        reasons.append("進步不足")\n    return (not reasons, reasons)\n',
   test='old = {"算術": 1.0, "日期": 1.0, "格式": 1/3}\nnew = {"算術": 1.0, "日期": 0.5, "格式": 1.0}\nassert gate(old, new) == (False, ["退步：日期"]), gate(old, new)\nassert gate(old, new, max_drop=0.6) == (True, [])\nassert gate(old, new, max_drop=0.6, min_gain=0.1) == (False, ["進步不足"])\nassert gate(old, old) == (True, [])\nprint("✅ 通過：你的閘門會擋退步，也會擋原地踏步")\n',
   hint='先逐類別找退步，再比較平均。not reasons 在清單為空時是 True。'),
 ],
 compare=[
  ['離線 evals（黃金測試集）', '固定題目與標準答案，每次改動都重跑', '上線前、每次改提示或換模型', '可重現、可比較、便宜', '測試集可能和真實使用脫節；會被針對性優化', '還不知道使用者會問什麼的早期探索'],
  ['線上 A/B 測試', '真實使用者隨機分流，比較業務指標', '已有流量、指標可量測', '反映真實行為與商業價值', '要時間累積樣本；壞版本會影響真實使用者', '高風險功能、流量太小時'],
  ['LLM 當評審', '用模型依評分標準打分或比較', '開放式回答、大量評估、需要快速迭代', '比人工快又便宜，強模型與人類一致率高', '位置、長度、自我偏好等偏誤；評審本身也要驗證', '需要法律或醫療等專業判斷的最終把關'],
  ['人工評審', '專家或使用者依標準評分', '建立黃金標準、校正自動評分、高風險決策', '最貼近真實判斷', '貴、慢、評審間不一致', '每次小改都要評的高頻迭代'],
 ],
 debate=[
  ('評估集被「教過頭」', '公開基準被大量模型拿來優化後，分數上升不一定代表真實能力上升，甚至可能是測試題混進了訓練資料。自建的私有評估集因此越來越重要。', '可信度中：普遍觀察，個別案例需逐一查證'),
 ],
 dig=[('評估指標', '準確率、精確率、召回率、F1。evals 迴圈裡的分數就從這裡來。', 'L23303'),
      ('抽樣與信賴區間', '評估集只是樣本。兩個版本差 1 個百分點，可能只是抽樣雜訊。', 'h-stats'),
      ('Goodhart 定律', '指標一旦變成目標，就不再是好指標。', 'h-goodhart')],
 collide=dict(
  need='LLM 的輸出是開放文字，傳統的「對答案」不夠用；改一句提示可能修好 A 卻弄壞 B，沒有量測就只能憑感覺上線。',
  line=[('1990 年代', '軟體工程的回歸測試：每次改動都重跑舊測試。', '前身'),
        ('2018 至 2021', 'GLUE、SuperGLUE、MMLU 等公開基準測試成為模型比較的共同語言。', '前身'),
        ('2023', 'OpenAI 開源 Evals 框架；Zheng 等人系統研究「LLM 當評審」（MT-Bench）。', '撞開'),
        ('2024 起', '公開基準被訓練資料污染、分數飽和，團隊轉向自己的任務專屬評估集。', '被撞'),
        ('2026', 'evals 被當成迴圈工程裡的「驗證者」，跑在每一輪之後。', '')],
  now='evals 從研究用的排行榜，變成每個 LLM 產品的上線門檻；它本身也會被模型「鑽漏洞」，所以需要定期換題與人工抽查。'),
 exits=[('rl', '指標當目標會被鑽漏洞，強化學習裡叫獎勵駭客'), ('loop', '評估就是迴圈工程裡的「驗證者」'),
        ('h-goodhart', '當一個指標變成目標'), ('h-ab', '把評估搬到真實使用者身上')],
 sources=['Zheng et al.，〈Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena〉，NeurIPS 2023。<a href="https://arxiv.org/abs/2306.05685">arXiv</a>',
  'Strathern, M.（1997），〈Improving ratings: audit in the British University system〉，European Review 5(3)，Goodhart 定律的常見表述出處。']),
]

