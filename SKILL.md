---
name: aipri-qr-hd-rerender
description: 將自己有權使用的 Aipri QR 照片解碼並高清重畫，逐張比對編碼參數和驗證解碼結果。
---

# Aipri 條碼高清重畫

把照片裡的 Aipri QR（存檔／友卡／服裝卡）解碼後重畫成乾淨高對比版，機台實刷通過（2026-12-13 台版存檔兩張實證）。

## 鐵則
- 絕對不印、不記錄 QR payload 原文與存檔碼 ID；只印長度與 sha256 前 16 字元雜湊。
- 原碼裁切與重畫版兩邊都存；重畫版先進實驗區，機台實刷通過才拉回正式區。
- 顯示規格：最小長寬 1.4 公分方形最標準（官方印太小，2026-12-13 實測）。

## 流程
1. 解碼原圖（ZXing，`zxingcpp.read_barcodes`）。
2. 量原版編碼參數（`scripts/match_qr_params.py`，路徑寫死要改 SRC/OUT）：
   - OpenCV 找四角 → 透視校正 600×600 → Otsu 二值化
   - 依 finder pattern 定版本（台版存檔 v3，29×29）
   - 暴力組合 EC（L/M）× 模式（alnum/byte）× optimize（0/1）× mask（0–7）重畫比對模組矩陣，取吻合率最高
   - **mask 逐張實測，不可套用別張的**（不同卡片的 mask 可能不同）
3. 用最佳參數重畫：`qrcode.QRCode(version, EC, box_size=12, border=2, mask_pattern)`，byte mode 整段 `add_data(payload.encode(), optimize=0)` 避免自動 segmentation 讓機台挑食。
4. 雙驗證：ZXing＋OpenCV 各解一次重畫版，雜湊與原圖一致才算過。吻合率門檻 ≥97%（實績：存檔 98.5–98.7%、服裝四件 100%）。
5. 簡單版（不量參數）：`scripts/rerender_test.py <照片> [名字]`，EC M byte mode 直接重畫＋雙驗；紋路可能與原版不同，正式卡優先走量參數版。

## 依賴
zxing-cpp、qrcode、opencv-python、Pillow、numpy（腳本會 pip install 到 /tmp/zx、/tmp/qr、/tmp/ocv）。

## 實績（2026-12-13）
- 兩張台版存檔：v3、EC M、byte、逐張 mask，機台實刷通過，已拉回條碼相簿正式區（原碼保留）。
- サマーメイドブラックベリー四件（頭／衣／裙／鞋）：100% 吻合、雙解碼一致，待機台實刷。
- 將自己的原始裁切與重畫檔分開儲存。
