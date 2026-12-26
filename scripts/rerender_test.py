"""轉譯條碼實驗：把照片裡的 QR 解碼後重畫成乾淨高對比的 QR，再驗證是否解回同一串資料。

用法：
  python3 rerender_test.py <照片路徑> [名字]
  產出：experiment/<名字>-rerender.png（重畫的乾淨 QR）
  驗證：重畫版用 ZXing（＋有裝的話 OpenCV）再解一次，比對 payload 雜湊是否與原圖一致。

規則：
- 只印雜湊（sha256 前 16 字元）與比對結果，絕對不印 QR payload 原文、存檔碼 ID。
- 重畫版只放 experiment/，絕對不寫進相簿 Space、不進 scan-registry.json。
- 機台實刷驗證前，重畫版只是「手機上好掃」的備援，不是正式卡。
"""
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, "/tmp/zx")
sys.path.insert(0, "/tmp/qr")


def ensure(mod, pip_name, target):
    try:
        __import__(mod)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                        "--target", target, pip_name], check=False)
        sys.path.insert(0, target)


ensure("zxingcpp", "zxing-cpp", "/tmp/zx")
ensure("qrcode", "qrcode", "/tmp/qr")

import zxingcpp
import qrcode
from PIL import Image


def decode(path):
    res = zxingcpp.read_barcodes(Image.open(path))
    return res[0].text if res else None


def h(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def main():
    src = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(os.path.basename(src))[0]
    out_dir = os.path.dirname(os.path.abspath(__file__))
    payload = decode(src)
    if payload is None:
        print(f"{name}: 原圖解碼失敗")
        return 1
    print(f"{name}: 原圖解出 payload，len={len(payload)}，hash={h(payload)}")
    # 重畫：整段走 byte mode（不分段），避免自動 segmentation 造成機台／解碼器挑食
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=12, border=2)
    qr.add_data(payload.encode("utf-8"), optimize=0)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    out_path = os.path.join(out_dir, f"{name}-rerender.png")
    img.save(out_path)
    # 驗證重畫版解回來是否同一串
    back = decode(out_path)
    ok = back is not None and h(back) == h(payload)
    print(f"{name}: 重畫版 {'解回一致' if ok else '解回不一致／解不出'}，hash={h(back) if back else '-'}，存於 {out_path}")
    try:
        import cv2
        cv = cv2.QRCodeDetector()
        data, _, _ = cv.detectAndDecode(cv2.imread(out_path))
        print(f"{name}: OpenCV 重畫版 {'解回一致' if data and h(data) == h(payload) else '解不出／不一致'}")
    except Exception as e:
        print(f"{name}: OpenCV 未裝或失敗（{e}），略過")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
