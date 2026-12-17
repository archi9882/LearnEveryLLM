# Latent diffusion：先壓縮再擴散，省下的算力有多少？丟掉的又是什麼？
# 第一部分：算帳。第二部分：用「區塊平均」模擬壓縮，看大形狀和細節各損失多少。
# 註：真正的編碼器是訓練出來的神經網路，保留得比區塊平均好很多；這裡只示範取捨的方向。
RES = 512        # 影像邊長（像素）
FACTOR = 8       # 編碼器每邊縮小幾倍（Stable Diffusion 1.x 是 8）
LAT_CH = 4       # 潛在空間的通道數（Stable Diffusion 1.x 是 4）
BLOCK = 4        # 第二部分的壓縮倍率（每邊）：2 或 4

pix = RES * RES * 3
lat = (RES // FACTOR) ** 2 * LAT_CH
print(f"像素空間：{RES}×{RES}×3 = {pix:,} 個數字")
print(f"潛在空間：{RES // FACTOR}×{RES // FACTOR}×{LAT_CH} = {lat:,} 個數字（{pix / lat:.0f} 倍小）")
pos_p, pos_l = RES * RES, (RES // FACTOR) ** 2
print(f"若每個位置都要和其他位置做注意力：成本比約 {pos_p ** 2 / pos_l ** 2:,.0f} 比 1")
print(f"去噪 50 步 × 每步都要處理一次：省下的倍數每一步都在乘\n")

N = 16
img = [[0.0] * N for _ in range(N)]
for r in range(N):
    for c in range(N):
        if (r - 7.5) ** 2 + (c - 4.5) ** 2 < 16:    # 左邊：一個大圓（大形狀）
            img[r][c] = 1.0
        if 3 <= r < 13 and 10 <= c < 15:             # 右邊：細條紋（像文字、髮絲、手指）
            img[r][c] = float((r + c) % 2)

def compress(im, b):
    out = [[0.0] * N for _ in range(N)]
    for R in range(0, N, b):
        for C in range(0, N, b):
            m = sum(im[r][c] for r in range(R, R + b) for c in range(C, C + b)) / (b * b)
            for r in range(R, R + b):
                for c in range(C, C + b):
                    out[r][c] = m
    return out

rec = compress(img, BLOCK)
def err(c0, c1):
    cells = [(r, c) for r in range(N) for c in range(c0, c1)]
    return sum(abs(img[r][c] - rec[r][c]) for r, c in cells) / len(cells)
show = lambda v: " .:-=+*#%@"[min(9, int(v * 9.99))]
print(f"原圖{' ' * (N - 3)}   壓縮 {BLOCK}×{BLOCK} 再還原")
for r in range(N):
    print("".join(show(v) for v in img[r]) + "   " + "".join(show(v) for v in rec[r]))
print(f"\n大圓區域的平均誤差：{err(0, 9):.2f}")
print(f"細條紋區域的平均誤差：{err(9, 16):.2f}")
