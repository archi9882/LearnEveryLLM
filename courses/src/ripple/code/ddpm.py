# DDPM 反向去噪：從純雜訊一路「猜雜訊、減雜訊」，雕出兩座山的分布
# 資料：一維的「兩座山」，左山在 −2、右山在 +2。
# 去噪器：這份資料夠簡單，可以算出「最完美的雜訊猜測」。真實系統用神經網路去逼近它。
import math, random

REVERSE_NOISE = True   # 反向每一步要不要再加一點新雜訊（DDPM 原版要加）
LEFT_WEIGHT = 0.5      # 左山佔多少比例（右山佔其餘）
N = 800                # 生成幾個樣本
SEED = 1
T = 1000
rng = random.Random(SEED)

MIX = [(LEFT_WEIGHT, -2.0, 0.4), (1 - LEFT_WEIGHT, 2.0, 0.4)]   # (比例, 中心, 寬度)
betas = [1e-4 + (0.02 - 1e-4) * i / (T - 1) for i in range(T)]
abar, p = [], 1.0
for b in betas:
    p *= 1 - b
    abar.append(p)

def eps_hat(x, t):
    """給加噪後的 x 與步數 t，猜出裡面混了多少雜訊（完美版）。"""
    a, s = math.sqrt(abar[t]), math.sqrt(1 - abar[t])
    ws, es = [], []
    for w, mu, sd in MIX:
        v = a * a * sd * sd + s * s
        ws.append(w * math.exp(-(x - a * mu) ** 2 / (2 * v)) / math.sqrt(v))
        es.append(s * (x - a * mu) / v)
    tot = sum(ws)
    return sum(w * e for w, e in zip(ws, es)) / tot

def sample():
    x = rng.gauss(0, 1)                      # 從純雜訊開始
    for t in range(T - 1, -1, -1):
        b = betas[t]
        x = (x - b / math.sqrt(1 - abar[t]) * eps_hat(x, t)) / math.sqrt(1 - b)
        if REVERSE_NOISE and t > 0:
            x += math.sqrt(b) * rng.gauss(0, 1)
    return x

def hist(xs, lo=-4, hi=4, bins=16, width=40):
    c = [0] * bins
    for v in xs:
        k = int((v - lo) / (hi - lo) * bins)
        if 0 <= k < bins:
            c[k] += 1
    m = max(c)
    for k in range(bins):
        left = lo + (hi - lo) * k / bins
        print(f"{left:+5.1f} | {'█' * round(c[k] / m * width)}")

xs = [sample() for _ in range(N)]
truth = sorted(rng.gauss(mu, sd) for w, mu, sd in MIX for _ in range(round(w * N)))[:N]
left = sum(v < 0 for v in xs) / N
peak = sum(abs(v) for v in xs) / N                       # 兩座山的山頂離 0 多遠
width = math.sqrt(sum((abs(v) - peak) ** 2 for v in xs) / N)  # 山有多寬
w1 = sum(abs(a - b) for a, b in zip(sorted(xs), truth)) / N
print(f"REVERSE_NOISE={REVERSE_NOISE}，去噪器被呼叫 {T} 次／樣本")
hist(xs)
print(f"落在左山的比例：{left:.1%}（目標 {LEFT_WEIGHT:.0%}）")
print(f"山頂位置：±{peak:.2f}（目標 ±2.00）｜山的寬度：{width:.2f}（目標 0.40）")
print(f"和真實分布的距離 W1：{w1:.3f}（越小越像）")
