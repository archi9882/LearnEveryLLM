# 采樣器與步數：同一個去噪器，換一種走法，1000 步可以縮成 20 步
# DDPM：每一步都隨機，步數一少就走歪。
# DDIM（Song, Meng & Ermon 2020）：先猜出乾淨的 x0，再「確定地」跳到下一個時間點。
import math, random
from statistics import NormalDist

ETA = 0.0      # DDIM 的隨機程度：0＝完全確定；1＝和 DDPM 一樣隨機
N = 400        # 每種設定生成幾個樣本
SEED = 2
T = 1000
MIX = [(0.5, -2.0, 0.4), (0.5, 2.0, 0.4)]
betas = [1e-4 + (0.02 - 1e-4) * i / (T - 1) for i in range(T)]
abar, p = [], 1.0
for b in betas:
    p *= 1 - b
    abar.append(p)

def eps_hat(x, ab):
    a, s = math.sqrt(ab), math.sqrt(1 - ab)
    ws, es = [], []
    for w, mu, sd in MIX:
        v = a * a * sd * sd + s * s
        ws.append(w * math.exp(-(x - a * mu) ** 2 / (2 * v)) / math.sqrt(v))
        es.append(s * (x - a * mu) / v)
    return sum(w * e for w, e in zip(ws, es)) / sum(ws)

def run(steps, eta, rng):
    ts = [round(i * (T - 1) / (steps - 1)) for i in range(steps)]   # 平均挑出 steps 個時間點
    x = rng.gauss(0, 1)
    for k in range(len(ts) - 1, -1, -1):
        ab = abar[ts[k]]
        ab_prev = abar[ts[k - 1]] if k > 0 else 1.0
        e = eps_hat(x, ab)
        x0 = (x - math.sqrt(1 - ab) * e) / math.sqrt(ab)          # 先猜乾淨的答案
        sig = eta * math.sqrt((1 - ab_prev) / (1 - ab) * (1 - ab / ab_prev))
        x = math.sqrt(ab_prev) * x0 + math.sqrt(max(0.0, 1 - ab_prev - sig * sig)) * e + sig * rng.gauss(0, 1)
    return x

def w1(xs):
    """把兩座山疊在一起（取絕對值），和理想的一座山 N(2, 0.4²) 比形狀，不受左右比例的抽樣誤差影響。"""
    q = NormalDist(2.0, 0.4)
    ys = sorted(abs(v) for v in xs)
    return sum(abs(y - q.inv_cdf((i + 0.5) / len(ys))) for i, y in enumerate(ys)) / len(ys)
def width(xs):
    m = sum(abs(v) for v in xs) / len(xs)
    return math.sqrt(sum((abs(v) - m) ** 2 for v in xs) / len(xs))

print(f"{'步數':>6} | {'DDPM 的距離':>10} {'山寬':>5} | {'DDIM(η=' + str(ETA) + ') 的距離':>14} {'山寬':>5}")
for steps in [1000, 200, 50, 20, 10, 5, 2]:
    a = [run(steps, 1.0, random.Random(SEED * 7919 + i)) for i in range(N)]
    b = [run(steps, ETA, random.Random(SEED * 7919 + i)) for i in range(N)]
    print(f"{steps:>6} | {w1(a):>10.3f} {width(a):>5.2f} | {w1(b):>14.3f} {width(b):>5.2f}")
print("（距離越小，山的形狀越像真的；真實的山寬是 0.40）")
