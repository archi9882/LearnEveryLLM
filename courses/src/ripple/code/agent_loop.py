# Agent 迴圈：模型決定 → 呼叫工具 → 結果放回對話 → 模型再決定 → ……直到給出答案
# fake_llm 是假的模型（規則寫死），真實系統這一步是一次 LLM API 呼叫。
# 星港市、霧川鎮是虛構地名，資料都是範例。

MAX_STEPS = 6          # 預算：最多讓模型決定幾次
WEATHER_DOWN = False   # 改成 True：天氣服務故障，看迴圈會怎樣

def weather(city):
    if WEATHER_DOWN:
        return "錯誤：服務暫時無法使用"
    return {"星港市": "小雨 18°C", "霧川鎮": "晴 24°C"}.get(city, "查無資料")

def calc(expr):
    return str(eval(expr, {"__builtins__": {}}))   # 只示範用；正式系統不要 eval 使用者輸入

TOOLS = {"weather": weather, "calc": calc}

def fake_llm(messages):
    """看目前對話，回傳下一步：{'tool':..., 'arg':...} 或 {'answer':...}"""
    seen = {m["call"]: m["content"] for m in messages if m["role"] == "tool"}
    for call in [("weather", "星港市"), ("weather", "霧川鎮"), ("calc", "240*4")]:
        if call not in seen or seen[call].startswith("錯誤"):
            return {"tool": call[0], "arg": call[1]}       # 還缺資料（或上次失敗）就去查
    better = "霧川鎮" if "晴" in seen[("weather", "霧川鎮")] else "星港市"
    return {"answer": f"{better}天氣比較好；4 人車資共 {seen[('calc', '240*4')]} 元。"}

def run_agent(task):
    messages = [{"role": "user", "content": task}]
    for step in range(1, MAX_STEPS + 1):
        decision = fake_llm(messages)                       # ① 模型決定
        if "answer" in decision:
            print(f"[{step}] 回答：{decision['answer']}")
            return decision["answer"]
        result = TOOLS[decision["tool"]](decision["arg"])   # ② 執行工具
        messages.append({"role": "tool", "call": (decision["tool"], decision["arg"]),
                         "content": result})                # ③ 觀察結果放回對話
        size = sum(len(str(m["content"])) for m in messages)
        print(f"[{step}] {decision['tool']}({decision['arg']}) → {result}  ｜對話長度 {size} 字")
    print(f"預算用完（{MAX_STEPS} 步），沒有答案。")
    return None

run_agent("我和 3 個朋友要從星港市去霧川鎮，車票每人 240 元。哪邊天氣比較好？車資總共多少？")
