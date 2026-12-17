# 前向加噪：把一顆愛心一步步溶進雜訊裡
# 每一步都做同一件事：x_t = √ᾱ_t · x_0 + √(1−ᾱ_t) · 雜訊
# ᾱ_t（alpha-bar）是「原圖還剩多少比例」，由雜訊排程決定。
import math, random

SCHEDULE = "linear"   # 雜訊排程："linear"（DDPM 2020 原版）或 "cosine"（Nichol & Dhariwal 2021）
T = 1000              # 總步數
SEED = 0              # 亂數種子：換一個，雜訊長相會變，但消失的時間點不變
random.seed(SEED)

HEART = ["............",
         "..##....##..",
         ".####..####.",
         "############",
         "############",
         ".##########.",
         "..########..",
         "...######...",
         "....####....",
         ".....##....."]
x0 = [1.0 if c == "#" else -1.0 for row in HEART for c in row]   # 亮 = +1，暗 = −1
W = len(HEART[0])

def alpha_bar(t):
    if SCHEDULE == "linear":                  # β 從 0.0001 線性增加到 0.02
        ab = 1.0
        for s in range(1, t + 1):
            ab *= 1 - (1e-4 + (0.02 - 1e-4) * (s - 1) / (T - 1))
        return ab
    f = lambda u: math.cos((u / T + 0.008) / 1.008 * math.pi / 2) ** 2
    return f(t) / f(0)

eps = [random.gauss(0, 1) for _ in x0]       # 固定同一份雜訊，只改加的比例

def noisy(t):
    a = alpha_bar(t)
    return [math.sqrt(a) * p + math.sqrt(1 - a) * e for p, e in zip(x0, eps)], a

def draw(x):
    ch = " .:-=+*#%@"
    out = []
    for r in range(len(HEART)):
        row = x[r * W:(r + 1) * W]
        out.append("".join(ch[min(9, max(0, int((v + 2) / 4 * 10)))] for v in row))
    return out

def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return num / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))

shots = [0, 100, 300, 500, 700, T]
pics = []
print(f"排程：{SCHEDULE}，T={T}")
for t in shots:
    x, a = noisy(t)
    snr = a / (1 - a) if a < 1 else float("inf")
    print(f"t={t:4d}  原圖剩 √ᾱ={math.sqrt(a):.3f}  訊噪比={snr:8.3f}  和原圖的相關={corr(x, x0):+.2f}")
    pics.append(draw(x))
print()
print("   ".join(f"t={t:<9d}" for t in shots))
for r in range(len(HEART)):
    print("   ".join(p[r] for p in pics))

# 訊號「看不見」的時間點：相關係數第一次掉到 0.1 以下
for t in range(0, T + 1, 10):
    if corr(noisy(t)[0], x0) < 0.1:
        print(f"\n相關係數在 t≈{t} 第一次低於 0.1，之後的步數幾乎只在攪拌雜訊。")
        break
