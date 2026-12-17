# 生成模型四家族：同一份「兩座山」資料，四種生成方式各交一份作業
# ・VAE 傾向（最大概似）與 GAN 傾向（逆向 KL）：同樣只能生「一座山」，只差在「怎麼算像不像」，
#   用網格搜尋找出各自最好的那座山。這是兩種目標的數學本性，不是完整的 VAE 或 GAN 訓練。
# ・自迴歸：把一個數拆成「先選大格、再選小格」兩個 token，一個接一個生成。
# ・擴散：完美去噪器＋DDIM 50 步。
import math, random

SHOW = "diffusion"   # 畫出哪一家的直方圖："vae"、"gan"、"autoregressive"、"diffusion"
AR_BINS = 8          # 自迴歸每個 token 有幾種選擇（大格、小格各 AR_BINS 種）
N = 2000
rng = random.Random(0)
MIX = [(0.5, -2.0, 0.4), (0.5, 2.0, 0.4)]
def pdf(x, mu, sd): return math.exp(-(x - mu) ** 2 / (2 * sd * sd)) / (sd * math.sqrt(2 * math.pi))
def p_data(x): return sum(w * pdf(x, mu, sd) for w, mu, sd in MIX)
def draw_data():
    w, mu, sd = MIX[0] if rng.random() < MIX[0][0] else MIX[1]
    return rng.gauss(mu, sd)
GRID = [-6 + 0.05 * i for i in range(241)]

def best_gaussian(kind):
    best = None
    for mu in [x / 5 for x in range(-15, 16)]:
        for sd in [0.2 + x / 10 for x in range(30)]:
            kl = 0.0
            for x in GRID:
                p, q = p_data(x) + 1e-300, pdf(x, mu, sd) + 1e-300
                kl += (p * math.log(p / q) if kind == "forward" else q * math.log(q / p)) * 0.05
            if best is None or kl < best[0]:
                best = (kl, mu, sd)
    return best[1], best[2]

def gen_vae():
    mu, sd = best_gaussian("forward")
    return [rng.gauss(mu, sd) for _ in range(N)], 1, f"最好的一座山：中心 {mu:+.1f}、寬 {sd:.2f}"

def gen_gan():
    mu, sd = best_gaussian("reverse")
    return [rng.gauss(mu, sd) for _ in range(N)], 1, f"最好的一座山：中心 {mu:+.1f}、寬 {sd:.2f}"

def gen_ar():
    lo, hi = -4.0, 4.0
    big = (hi - lo) / AR_BINS
    small = big / AR_BINS
    cnt1, cnt2 = [0] * AR_BINS, [[0] * AR_BINS for _ in range(AR_BINS)]
    for _ in range(20000):                              # 從資料數次數學機率
        x = min(max(draw_data(), lo), hi - 1e-9)
        i = int((x - lo) / big); j = int((x - lo - i * big) / small)
        cnt1[i] += 1; cnt2[i][j] += 1
    out = []
    for _ in range(N):
        i = rng.choices(range(AR_BINS), weights=cnt1)[0]           # token 1：大格
        j = rng.choices(range(AR_BINS), weights=cnt2[i])[0]        # token 2：看了 token 1 才選小格
        out.append(lo + i * big + (j + rng.random()) * small)
    return out, 2, f"每個樣本依序生成 2 個 token，每個 token 有 {AR_BINS} 種選擇"

def gen_diffusion():
    T = 1000
    betas = [1e-4 + (0.02 - 1e-4) * i / (T - 1) for i in range(T)]
    abar, p = [], 1.0
    for b in betas:
        p *= 1 - b; abar.append(p)
    def eps_hat(x, ab):
        a, s = math.sqrt(ab), math.sqrt(1 - ab)
        ws, es = [], []
        for w, mu, sd in MIX:
            v = a * a * sd * sd + s * s
            ws.append(w * math.exp(-(x - a * mu) ** 2 / (2 * v)) / math.sqrt(v)); es.append(s * (x - a * mu) / v)
        return sum(w * e for w, e in zip(ws, es)) / sum(ws)
    ts = [round(i * (T - 1) / 49) for i in range(50)]
    out = []
    for _ in range(N):
        x = rng.gauss(0, 1)
        for k in range(49, -1, -1):
            ab, abp = abar[ts[k]], (abar[ts[k - 1]] if k else 1.0)
            e = eps_hat(x, ab)
            x = math.sqrt(abp) * (x - math.sqrt(1 - ab) * e) / math.sqrt(ab) + math.sqrt(1 - abp) * e
        out.append(x)
    return out, 50, "去噪器呼叫 50 次"

truth = sorted(draw_data() for _ in range(N))
def report(name, res):
    xs, steps, note = res
    w1 = sum(abs(a - b) for a, b in zip(sorted(xs), truth)) / N
    valley = sum(abs(v) < 1 for v in xs) / N
    left = sum(v < 0 for v in xs) / N
    print(f"{name}｜左山 {left:5.1%}｜山谷 {valley:5.1%}｜距離 W1 {w1:.2f}｜依序 {steps:>2} 步｜{note}")
    return xs

print("真實資料｜左山 50.0%｜山谷約 0.6%（|x|<1 的地方幾乎沒有資料）")
runs = {"vae": ("VAE 傾向", gen_vae), "gan": ("GAN 傾向", gen_gan), "autoregressive": ("自迴歸  ", gen_ar), "diffusion": ("擴散    ", gen_diffusion)}
keep = {}
for k, (name, f) in runs.items():
    keep[k] = report(name, f())
print("\n換成一張 256×256 的彩色圖：自迴歸逐像素要依序生成 196,608 個 token（先壓成 32×32 個影像 token 也要 1,024 步）；")
print("擴散不論圖多大，都是固定 20 到 50 步，但每一步都要處理整張圖。")
print(f"\n{runs[SHOW][0].strip()} 的直方圖：")
c = [0] * 16
for v in keep[SHOW]:
    i = int((v + 4) / 0.5)
    if 0 <= i < 16: c[i] += 1
for i in range(16):
    print(f"{-4 + i * 0.5:+5.1f} | {'█' * round(c[i] / max(c) * 40)}")
