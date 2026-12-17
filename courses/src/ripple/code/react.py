# ReAct：讓模型交錯寫出「想法 Thought → 行動 Action → 觀察 Observation」
# 這是看清機制的玩具模擬：知識庫與人物都是虛構的，fake_llm 用規則代替真模型。
import re

MODE = "react"   # 試試 "react"、"cot"（只推理不查）、"act"（只查不推理）

WIKI = {   # 外部知識庫（可查、且是最新的）
    "霧川鎮": "霧川鎮是山區小鎮，現任鎮長是林曉星（2025 年上任）。",
    "林曉星": "林曉星出生於星港市，曾任國小老師。",
    "星港市": "星港市是沿海城市，人口約 42 萬。",
}
MEMORY = {"霧川鎮鎮長": "陳大川"}   # 模型「記得」的舊知識：2025 年前的鎮長

QUESTION = "霧川鎮現任鎮長出生的城市，人口大約多少？"

def search(term):
    return WIKI.get(term, f"找不到「{term}」")

def parse_action(text):
    m = re.search(r"Action:\s*(\w+)\[(.*?)\]", text)
    return (m.group(1), m.group(2)) if m else None

def fake_llm(transcript):
    """依目前紀錄寫出下一段 Thought + Action。"""
    obs = re.findall(r"Observation: (.*)", transcript)
    if MODE == "cot":   # 只靠記憶推理，不查資料
        mayor = MEMORY["霧川鎮鎮長"]
        return (f"Thought: 我記得霧川鎮鎮長是{mayor}，他應該是霧川鎮本地人，小鎮人口大概 1 萬。\n"
                f"Action: finish[約 1 萬（推測）]")
    if MODE == "act":   # 只會把整句問題丟去查
        if not obs:
            return f"Action: search[{QUESTION}]"
        return "Action: finish[查不到]"
    # ReAct：每一步先想要查什麼，再查
    if not obs:
        return "Thought: 先查霧川鎮，找出現任鎮長是誰。\nAction: search[霧川鎮]"
    last = obs[-1]
    if "鎮長是" in last:
        name = re.search(r"鎮長是(\w{3})", last).group(1)
        return f"Thought: 鎮長是{name}，接著查他的出生地。\nAction: search[{name}]"
    if "出生於" in last:
        city = re.search(r"出生於(\w{3})", last).group(1)
        return f"Thought: 他出生於{city}，查{city}的人口。\nAction: search[{city}]"
    pop = re.search(r"人口約\s?(.+?)。", last).group(1)
    return f"Thought: 找到了。\nAction: finish[約 {pop}]"

def run(max_turns=5):
    transcript = f"Question: {QUESTION}\n"
    for turn in range(max_turns):
        step = fake_llm(transcript)
        transcript += step + "\n"
        tool, arg = parse_action(step)
        if tool == "finish":
            break
        transcript += f"Observation: {search(arg)}\n"
    print(transcript)
    return arg

print("模式：", MODE, "→ 最後答案：", run())
