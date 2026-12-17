# Score 與 Langevin 采樣：不知道山有多高，只知道「往哪邊是上坡」也能爬出分布
# score（分數函數）= 對數密度的斜率 ∇log p(x)，也就是「往機率更高處的方向」。
# Langevin 動態：每一步沿著 score 走一小步，再加一點隨機抖動。
import math, random

ANNEAL = True      # True：從大雜訊的平滑地形慢慢退到原地形（Song & Ermon 2019）；False：直接在原地形上走
STEPS = 100        # 每個雜訊等級走幾步（不退火時總步數 = STEPS × 10）
LEFT_WEIGHT = 0.8  # 左山佔 80%，右山佔 20%
N = 1000
rng = random.Random(0)

MIX = [(LEFT_WEIGHT, -4.0, 0.5), (1 - LEFT_WEIGHT, 4.0, 0.5)]

def score(x, sigma):
    """把資料加上寬 sigma 的雜訊後，地形的斜率（可以精確算出）。"""
    ws, gs = [], []
    for w, mu, sd in MIX:
        v = sd * sd + sigma * sigma
        ws.append(w * math.exp(-(x - mu) ** 2 / (2 * v)) / math.sqrt(v))
        gs.append(-(x - mu) / v)
    tot = sum(ws) or 1e-300
    return sum(w * g for w, g in zip(ws, gs)) / tot

sigmas = [10 * (0.01 ** (i / 9)) for i in range(10)] if ANNEAL else [0.0] * 10   # 10 → 0.1
xs = []
for _ in range(N):
    x = rng.uniform(-8, 8)                      # 起點：均勻撒在整片地上
    for sigma in sigmas:
        eta = 0.05 * (sigma * sigma + 0.25)     # 步長跟著雜訊大小調
        for _ in range(STEPS):
            x += eta * score(x, sigma) + math.sqrt(2 * eta) * rng.gauss(0, 1)
    xs.append(x)

left = sum(v < 0 for v in xs) / N
print(f"ANNEAL={ANNEAL}，每個樣本走了 {STEPS * 10} 步")
print(f"雜訊等級：{', '.join(f'{s:.2g}' for s in sigmas)}")
print(f"落在左山：{left:.1%}（真實 {LEFT_WEIGHT:.0%}）")
print(f"落在右山：{1 - left:.1%}（真實 {1 - LEFT_WEIGHT:.0%}）")
cross = 0
for _ in range(200):                             # 在原地形上，從左山出發，看會不會翻到右山
    x = -4.0
    for _ in range(STEPS * 10):
        x += 0.0125 * score(x, 0.0) + math.sqrt(0.025) * rng.gauss(0, 1)
    cross += x > 0
print(f"不加雜訊時，從左山出發 200 次，翻過山谷到右山的次數：{cross}")
