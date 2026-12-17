# 迴圈工程最小模型：做事者（doer）＋驗證者（verifier）＋停止條件
# 模擬一個寫程式的代理人：任務有 5 個測試，每一輪它會嘗試修一個錯，
# 但也可能把原本好的改壞；它還常常「自稱完成」。
import random

USE_VERIFIER = True   # 停止條件：True＝跑測試確認，False＝相信代理人說「完成了」
MAX_ITERS = 12        # 預算：最多跑幾輪
P_FIX = 0.6           # 每輪修好一個錯的機率
P_BREAK = 0.15        # 每輪把一個好的改壞的機率（回歸錯誤）
P_CLAIM = 0.35        # 代理人每輪自稱「完成」的機率

def run_loop(seed, verbose=False):
    rng = random.Random(seed)
    tests = [False] * 5                      # 5 個測試，一開始全部失敗
    for it in range(1, MAX_ITERS + 1):
        bad = [i for i, ok in enumerate(tests) if not ok]
        good = [i for i, ok in enumerate(tests) if ok]
        if bad and rng.random() < P_FIX:     # 做事：修一個
            tests[rng.choice(bad)] = True
        if good and rng.random() < P_BREAK:  # 副作用：改壞一個
            tests[rng.choice(good)] = False
        claim = rng.random() < P_CLAIM       # 代理人的說法
        passed = sum(tests)
        if verbose:
            print(f"第{it:2d}輪 通過 {passed}/5 ｜代理人說完成了嗎？{'是' if claim else '否'}")
        done = (passed == 5) if USE_VERIFIER else claim
        if done:
            return it, passed == 5
    return MAX_ITERS, sum(tests) == 5        # 預算用完

print("— 單次執行（seed=3）—")
iters, ok = run_loop(3, verbose=True)
print(f"停在第 {iters} 輪，真的全部通過：{ok}\n")

N = 1000
results = [run_loop(s) for s in range(N)]
succ = sum(ok for _, ok in results) / N
avg = sum(i for i, _ in results) / N
print(f"— 重複 {N} 次 —  USE_VERIFIER={USE_VERIFIER}")
print(f"真正完成率：{succ:.1%} ｜平均跑了 {avg:.1f} 輪")
