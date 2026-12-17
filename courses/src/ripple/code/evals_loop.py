# Evals 回饋迴圈：改提示 → 跑測試集 → 比分數 → 決定上線或退回
# 兩個「模型版本」是寫死的假函式，用來模擬「改了一處、壞了另一處」。
import random

MAX_DROP = 0.0       # 任一類別允許下降多少才算可上線（0＝不准退步）
JUDGE_SWAP = True    # LLM 評審是否「正反順序各評一次」來抵銷位置偏誤

GOLDEN = [  # 黃金測試集：(類別, 問題, 標準答案)
    ("算術", "12*7", "84"), ("算術", "250/5", "50"), ("算術", "2**10", "1024"),
    ("日期", "2026-12-16 是星期幾", "星期三"), ("日期", "2024 年是閏年嗎", "是"),
    ("格式", "把 'ai' 轉大寫", "AI"), ("格式", "去掉 ' hi ' 的空白", "hi"),
    ("格式", "'a,b,c' 用逗號切開有幾段", "3"),
]

def model_v1(q):   # 舊版：格式題常多講一句客套話
    ans = {"12*7": "84", "250/5": "50", "2**10": "1024", "2026-12-16 是星期幾": "星期三",
           "2024 年是閏年嗎": "是", "把 'ai' 轉大寫": "答案是 AI", "去掉 ' hi ' 的空白": "hi",
           "'a,b,c' 用逗號切開有幾段": "答案是 3"}
    return ans[q]

def model_v2(q):   # 新版提示：「只輸出答案」→ 格式題修好了，但日期題變成只回數字
    ans = {**{k: model_v1(k) for k in ["12*7", "250/5", "2**10", "去掉 ' hi ' 的空白"]},
           "把 'ai' 轉大寫": "AI", "'a,b,c' 用逗號切開有幾段": "3",
           "2026-12-16 是星期幾": "3", "2024 年是閏年嗎": "是"}
    return ans[q]

def score(model):
    by_cat = {}
    for cat, q, gold in GOLDEN:
        by_cat.setdefault(cat, []).append(model(q).strip() == gold)   # 精確比對
    return {c: sum(v) / len(v) for c, v in by_cat.items()}

old, new = score(model_v1), score(model_v2)
overall = lambda s: sum(s.values()) / len(s)
print(f"{'類別':<4}{'舊版':>6}{'新版':>6}")
for c in old:
    print(f"{c:<4}{old[c]:>7.0%}{new[c]:>7.0%}{'  ← 退步' if new[c] < old[c] - MAX_DROP else ''}")
print(f"整體（類別平均）：舊 {overall(old):.0%} → 新 {overall(new):.0%}")
regress = [c for c in old if new[c] < old[c] - MAX_DROP]
print("上線判定：", "退回，退步類別 " + "、".join(regress) if regress else "通過")

# ── LLM 當評審：模擬「偏好先看到的答案」的位置偏誤 ──
rng = random.Random(42)
def judge(a, b):                 # 回傳 "A" 或 "B"；兩個答案品質相近時，70% 選排在前面的
    return "A" if rng.random() < 0.7 else "B"
wins = {"舊版": 0, "新版": 0, "平手": 0}
for _ in range(100):             # 100 題品質相近的開放式問答
    first = judge("舊版答案", "新版答案")
    if not JUDGE_SWAP:
        wins["舊版" if first == "A" else "新版"] += 1
    else:
        second = judge("新版答案", "舊版答案")   # 對調順序再評一次
        if first == "A" and second == "B":   wins["舊版"] += 1
        elif first == "B" and second == "A": wins["新版"] += 1
        else:                                wins["平手"] += 1   # 兩次結論矛盾 → 不算
print("LLM 評審結果（JUDGE_SWAP=%s）：" % JUDGE_SWAP, wins)
