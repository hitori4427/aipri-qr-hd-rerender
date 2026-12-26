# Aipri QR HD Rerender

Decode a photographed Aipri QR code (save / friend / outfit card) and redraw it as a clean high-contrast QR for easier scanning. Compatibility depends on the card and machine; verify on the actual machine before treating the output as usable.

## Usage scope
Use only QR codes you own or are authorized to reproduce. The repository contains no original card data or QR images.

## Privacy rule
Never print or log the QR payload or save-code ID. Only length and sha256 prefix.

## Usage
```bash
pip install zxing-cpp qrcode opencv-python Pillow numpy
python scripts/rerender_test.py photo.jpg name
python scripts/match_qr_params.py photo.jpg rerender.png
```

Match script brute-forces EC level, mode, optimize and mask pattern per card; mask must be measured per card, never reused.

Display size: minimum 1.4 cm square.

MIT License.

---

# 繁體中文版｜Aipri 條碼高清重畫

將拍攝的 Aipri QR 條碼（存檔碼／友卡／服裝卡）解碼，再重畫為乾淨、高對比的 QR 條碼，方便掃描。實際相容性因卡片與機台而異，請在機台實刷驗證後再正式使用。

## 使用範圍
僅使用自己擁有或已獲授權重製的 QR 條碼。本專案不包含任何原始卡片資料或 QR 條碼圖片。

## 隱私原則
絕不輸出或記錄 QR 條碼的原始內容及存檔碼 ID，僅顯示資料長度與 SHA-256 雜湊前綴。

## 安裝與使用
```bash
pip install zxing-cpp qrcode opencv-python Pillow numpy
python scripts/rerender_test.py photo.jpg name
python scripts/match_qr_params.py photo.jpg rerender.png
```

- `rerender_test.py`：解碼原圖、重畫高清條碼，並驗證解碼結果是否一致。
- `match_qr_params.py`：逐張比對容錯等級（EC）、編碼模式、最佳化參數（optimize）及遮罩（mask pattern），找出最符合原版的編碼組合。遮罩必須逐張量測，不可直接套用其他卡片的設定。

建議顯示尺寸：至少 1.4 × 1.4 公分。

授權：MIT License。
