# Classifier-free guidance：把「聽話程度」轉大，看多樣性怎麼消失
# 兩個類別互相重疊：「貓」在 −1、「狗」在 +1，寬度都是 1。我們要生成「狗」。
# 同一個去噪器算兩次：一次告訴它「要狗」（有條件），一次什麼都不說（無條件），
# 再把兩者的差距放大 W 倍：ε = ε_無條件 + (1 + W) × (ε_有條件 − ε_無條件)
import math, random

W = 3.0        # 引導強度（guidance scale 減 1）：0＝不引導，越大越「聽話」
STEPS = 50     # 用 DDIM 走 50 步
N = 1000
rng = random.Random(0)
T = 1000
CAT, DOG = (-1.0, 1.0), (1.0, 1.0)   # (中心, 寬度)
betas = [1e-4 + (0.02 - 1e-4) * i / (T - 1) for i in range(T)]
abar, p = [], 1.0
for b in betas:
    p *= 1 - b
    abar.append(p)

def eps_mix(x, ab, mix):
    a, s = math.sqrt(ab), math.sqrt(1 - ab)
    ws, es = [], []
    for w, (mu, sd) in mix:
        v = a * a * sd * sd + s * s
        ws.append(w * math.exp(-(x - a * mu) ** 2 / (2 * v)) / math.sqrt(v))
        es.append(s * (x - a * mu) / v)
    return sum(w * e for w, e in zip(ws, es)) / sum(ws)

def guided(x, ab):
    e_c = eps_mix(x, ab, [(1.0, DOG)])                  # 「要狗」
    e_u = eps_mix(x, ab, [(0.5, CAT), (0.5, DOG)])      # 「隨便」
    return e_u + (1 + W) * (e_c - e_u)

def sample():
    ts = [round(i * (T - 1) / (STEPS - 1)) for i in range(STEPS)]
    x = rng.gauss(0, 1)
    for k in range(STEPS - 1, -1, -1):
        ab = abar[ts[k]]
        ab_prev = abar[ts[k - 1]] if k > 0 else 1.0
        e = guided(x, ab)
        x0 = (x - math.sqrt(1 - ab) * e) / math.sqrt(ab)
        x = math.sqrt(ab_prev) * x0 + math.sqrt(1 - ab_prev) * e
    return x

def p_dog(x):   # 「看起來有多像狗」：真正的分類機率
    c, d = math.exp(-(x - CAT[0]) ** 2 / 2), math.exp(-(x - DOG[0]) ** 2 / 2)
    return d / (c + d)

xs = [sample() for _ in range(N)]
mean = sum(xs) / N
std = math.sqrt(sum((v - mean) ** 2 for v in xs) / N)
print(f"W={W}（guidance scale {1 + W}）")
print(f"平均位置：{mean:+.2f}（真正的狗在 +1.00）")
print(f"多樣性（標準差）：{std:.2f}（真正的狗是 1.00）")
print(f"平均「像狗程度」：{sum(map(p_dog, xs)) / N:.1%}")
print(f"像貓的狗（x<0）：{sum(v < 0 for v in xs) / N:.1%}（真實約 15.9%）")
print(f"誇張的狗（x>3，真實只有 2.3%）：{sum(v > 3 for v in xs) / N:.1%}")
