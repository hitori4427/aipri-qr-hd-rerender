"""比對翻拍 QR 的模組圖案，找出原版編碼參數（版本／容錯等級／模式），
讓重畫版與原版印出來的格子完全一致。

做法：
1. OpenCV 找 QR 四角 → 透視校正 → 依 finder pattern 定出版本 → 逐格取樣得原始模組矩陣。
2. 用 qrcode 庫暴力組合（EC L/M/Q/H × alphanumeric/byte 模式 × 該版本）重畫，比對矩陣。
3. 印出最佳組合與吻合率，不印 payload 原文。
"""
import sys

sys.path.insert(0, "/tmp/zx")
sys.path.insert(0, "/tmp/qr")
sys.path.insert(0, "/tmp/ocv")

import numpy as np
import cv2
import zxingcpp
import qrcode
from PIL import Image

import sys
SRC = sys.argv[1] if len(sys.argv)>1 else "input.jpg"
OUT = sys.argv[2] if len(sys.argv)>2 else "rerender.png"

img = cv2.imread(SRC)
det = cv2.QRCodeDetector()
ok, pts = det.detect(img)
print("detect:", ok)
if not ok:
    raise SystemExit("QR corners not found")
pts = pts[0].astype(np.float32)
# 透視校正到正方形
size = 600
dst = np.array([[0, 0], [size - 1, 0], [size - 1, size - 1], [0, size - 1]], dtype=np.float32)
M = cv2.getPerspectiveTransform(pts, dst)
warp = cv2.warpPerspective(img, M, (size, size))
gray = cv2.cvtColor(warp, cv2.COLOR_BGR2GRAY)
_, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
bw = (bw < 128).astype(int)  # 1=黑


def finder_ok(mat, n):
    # 左上、右上、左下三個 7x7 finder pattern 是否符合
    pat = np.array([[1, 1, 1, 1, 1, 1, 1],
                    [1, 0, 0, 0, 0, 0, 1],
                    [1, 0, 1, 1, 1, 0, 1],
                    [1, 0, 1, 1, 1, 0, 1],
                    [1, 0, 1, 1, 1, 0, 1],
                    [1, 0, 0, 0, 0, 0, 1],
                    [1, 1, 1, 1, 1, 1, 1]])
    corners = [(0, 0), (n - 7, 0), (0, n - 7)]
    return all(np.array_equal(mat[y:y + 7, x:x + 7], pat) for x, y in corners)


def sample(n):
    step = size / n
    mat = np.zeros((n, n), dtype=int)
    for r in range(n):
        for c in range(n):
            y = int((r + 0.5) * step)
            x = int((c + 0.5) * step)
            mat[r, c] = bw[y, x]
    return mat


best = None
for v in range(1, 11):
    n = 21 + 4 * (v - 1)
    mat = sample(n)
    if finder_ok(mat, n):
        best = (v, n, mat)
        print(f"version detected: {v} ({n}x{n})")
        break
if best is None:
    raise SystemExit("no version matched finder patterns")
v, n, orig = best

# 取樣品質檢查：timing pattern（第 6 行／列）應為 101010… 交錯
tim_row = orig[6, 8:n - 8]
tim_col = orig[8:n - 8, 6]
exp = np.array([(i % 2 == 0) for i in range(len(tim_row))], dtype=int)
print(f"timing row ok: {(tim_row == exp).mean():.2f}, timing col ok: {(tim_col == exp).mean():.2f}")

# payload（內部使用，不印出）
payload = zxingcpp.read_barcodes(Image.open(SRC))[0].text
print("payload len:", len(payload))

ALNUM = set("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:")
can_alnum = all(ch in ALNUM for ch in payload)
print("alphanumeric possible:", can_alnum)

results = []
for ec_name, ec in [("L", qrcode.constants.ERROR_CORRECT_L),
                    ("M", qrcode.constants.ERROR_CORRECT_M)]:
    for mode in (["alnum", "byte"] if can_alnum else ["byte"]):
        for opt in [0, 1]:
            for mask in range(8):
                try:
                    qr = qrcode.QRCode(version=v, error_correction=ec, box_size=1,
                                       border=0, mask_pattern=mask)
                    if mode == "alnum":
                        qr.add_data(payload, optimize=opt)
                    else:
                        qr.add_data(payload.encode("utf-8"), optimize=opt)
                    qr.make(fit=False)
                    gen = np.array(qr.get_matrix(), dtype=int)
                    if gen.shape != (n, n):
                        continue
                    match = float((gen == orig).mean())
                    results.append((match, ec_name, mode, opt, mask))
                except Exception:
                    pass
results.sort(reverse=True)
for r in results[:5]:
    print(f"match={r[0]:.3f} EC={r[1]} mode={r[2]} optimize={r[3]} mask={r[4]}")
match, ec_name, mode, opt, mask = results[0]
print(f"BEST: EC={ec_name} mode={mode} optimize={opt} mask={mask} match={match:.3f}")
if match >= 0.97:
    qr = qrcode.QRCode(version=v, error_correction=getattr(qrcode.constants, f"ERROR_CORRECT_{ec_name}"),
                       box_size=12, border=2, mask_pattern=mask)
    if mode == "alnum":
        qr.add_data(payload, optimize=opt)
    else:
        qr.add_data(payload.encode("utf-8"), optimize=opt)
    qr.make(fit=False)
    qr.make_image(fill_color="black", back_color="white").convert("RGB").save(OUT)
    print("saved matched re-render:", OUT)
