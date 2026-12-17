# Flow matching：把雜訊到資料的路「拉直」，少走幾步也不會迷路
# 做法：把一個雜訊點 z 和一個資料點 x1 用直線連起來，x_t = (1 − t)·z + t·x1，
# 學一個速度場 v(x, t)，告訴每個點「現在該往哪走、走多快」。生成時從 t=0 沿速度場走到 t=1。
# 這份資料夠簡單，可以算出完美的速度場；真實系統用神經網路去學它。
import math, random

STEPS = 4      # 從雜訊走到資料要幾步（歐拉法）
PAIRING = "random"   # 雜訊點和資料點怎麼配對："random"（隨便配，路線會交叉）或 "sorted"（排序配對，路線不交叉，相當於 reflow 的理想結果）
N = 2000
rng = random.Random(0)
MIX = [(0.5, -2.0, 0.4), (0.5, 2.0, 0.4)]

from statistics import NormalDist
STD = NormalDist()
def data_cdf(x): return sum(w * NormalDist(mu, sd).cdf(x) for w, mu, sd in MIX)
def _inv_cdf(p):
    lo, hi = -10.0, 10.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if data_cdf(mid) < p else (lo, mid)
    return (lo + hi) / 2
ZS = [-5 + 0.01 * i for i in range(1001)]
TS = [_inv_cdf(STD.cdf(z)) for z in ZS]          # 排序配對：第 p 百分位的雜訊 → 第 p 百分位的資料

def transport(z):
    k = min(max(int((z + 5) / 0.01), 0), len(ZS) - 2)
    f = (z - ZS[k]) / 0.01
    return TS[k] + f * (TS[k + 1] - TS[k])

def velocity_sorted(x, t):
    lo, hi = -5.0, 5.0                 # 找出「哪個起點 z 的直線此刻經過 x」
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (1 - t) * mid + t * transport(mid) < x else (lo, mid)
    z = (lo + hi) / 2
    return transport(z) - z

def velocity(x, t):
    if PAIRING == "sorted":
        return velocity_sorted(x, t)
    ws, vs = [], []
    for w, mu, sd in MIX:
        V = t * t * sd * sd + (1 - t) ** 2
        ws.append(w * math.exp(-(x - t * mu) ** 2 / (2 * V)) / math.sqrt(V))
        e_x1 = mu + t * sd * sd * (x - t * mu) / V          # 猜終點
        e_z = (1 - t) * (x - t * mu) / V                     # 猜起點
        vs.append(e_x1 - e_z)
    return sum(w * v for w, v in zip(ws, vs)) / sum(ws)

def generate(steps, track=False):
    x, path = rng.gauss(0, 1), 0.0
    start = x
    for k in range(steps):
        t = k / steps
        dx = velocity(x, t) / steps
        x += dx
        path += abs(dx)
    return x, path, abs(x - start)

def shape_error(xs):   # 把兩座山疊起來，和理想的山比形狀
    from statistics import NormalDist
    q, ys = NormalDist(2.0, 0.4), sorted(abs(v) for v in xs)
    return sum(abs(y - q.inv_cdf((i + 0.5) / len(ys))) for i, y in enumerate(ys)) / len(ys)

print(f"{'步數':>4} | {'形狀誤差':>6} | {'彎路比（實際路長／起終點距離）':>8}")
for steps in [1, 2, 4, 8, 32]:
    res = [generate(steps) for _ in range(N)]
    xs = [r[0] for r in res]
    bend = sum(r[1] for r in res) / max(1e-9, sum(r[2] for r in res))
    mark = "  ← 目前設定" if steps == STEPS else ""
    print(f"{steps:>6} | {shape_error(xs):>8.3f} | {bend:>8.3f}{mark}")

xs = [generate(STEPS)[0] for _ in range(N)]
print(f"\nSTEPS={STEPS} 的結果：左山 {sum(v < 0 for v in xs) / N:.1%}，"
      f"山谷（|x|<1）{sum(abs(v) < 1 for v in xs) / N:.1%}，形狀誤差 {shape_error(xs):.3f}")
