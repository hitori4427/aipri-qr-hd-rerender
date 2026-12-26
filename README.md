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
