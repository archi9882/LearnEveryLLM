# 強化學習迴圈：Q-learning 走廊＋「會重生的金幣」
# 走廊有 7 格：0 是起點，6 是終點（+10，回合結束）。
# 第 2 格有金幣（+1）。金幣會重生時，代理人可能學會在金幣旁來回刷分、永遠不去終點。
import random

COIN_RESPAWN = True   # 金幣吃掉後會不會重生（改成 False 再跑一次）
EPISODES = 3000       # 訓練回合數
EPSILON = 0.1         # 探索機率：10% 隨機走
ALPHA, GAMMA = 0.5, 0.95
N, COIN, GOAL, MAX_T = 7, 2, 6, 40
random.seed(0)

Q = {(s, a, c): 0.0 for s in range(N) for a in (-1, 1) for c in (0, 1)}  # 狀態含「金幣在不在」

def step(s, a, coin):
    s2 = min(max(s + a, 0), N - 1)
    r, done = -0.1, False              # 每走一步小懲罰，鼓勵快點到終點
    if s2 == COIN and coin:
        r += 1
        coin = 1 if COIN_RESPAWN else 0
    if s2 == GOAL:
        r, done = r + 10, True
    return s2, r, coin, done

def act(s, coin, eps):
    if random.random() < eps:
        return random.choice((-1, 1))   # 探索
    qs = {a: Q[(s, a, coin)] for a in (-1, 1)}
    return max(qs, key=qs.get)          # 利用

for ep in range(EPISODES):              # ← 這就是「迴圈」：行動、觀察、更新、再行動
    s, coin = 0, 1
    for t in range(MAX_T):
        a = act(s, coin, EPSILON)
        s2, r, coin2, done = step(s, a, coin)
        best_next = 0 if done else max(Q[(s2, b, coin2)] for b in (-1, 1))
        Q[(s, a, coin)] += ALPHA * (r + GAMMA * best_next - Q[(s, a, coin)])
        s, coin = s2, coin2
        if done:
            break

# 用學到的策略（不探索）走一次，看看它做了什麼
s, coin, path, total = 0, 1, [0], 0.0
for t in range(MAX_T):
    s, r, coin, done = step(s, act(s, coin, 0), coin)
    path.append(s); total += r
    if done:
        break
print("金幣重生：", COIN_RESPAWN)
print("走過的格子：", path[:16], "..." if len(path) > 16 else "")
print("到達終點：", path[-1] == GOAL, "｜步數：", len(path) - 1, "｜總獎勵：", round(total, 1))
