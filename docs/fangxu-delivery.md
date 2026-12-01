# 方序宋體｜Fangxu Serif TC

[GitHub Release](https://github.com/mruran/fangxu-serif-tc/releases/tag/v0.1.0-rc.1) · 以下 `build/` 引用皆為本機建置產物，不提交至 Git。

| 工作 | 實作、驗收與證據 |
| --- | --- |
| 建置 | 固定 2.003R VF，製作方序完整版 VF TTF、七個由同一軸實例化的獨立靜態 TTF，另為八個檔產生 WOFF2 子集。七個字重全部來自原始 fvar 具名座標。[檔名與逐檔 bytes](../build/fangxu/manifest.json) |
| 命名、授權及字集 | 所有檔案的中／英家族名為方序宋體／Fangxu Serif TC，VF 與靜態的 PS 名有區別。作者、商標與授權記錄保留上游原文。完整 TTF 各 65,535 glyph、44,779 個 Unicode 碼位、18 筆 UVS；網頁子集各 1,055 glyph、387 個碼位、0 筆 UVS。[雜湊與二進位驗證](../build/fangxu/fonts-audit.json) |
| 網頁測量 | 7 個字重 × 2 個方向 × 12／16 px。初始編輯器重用既有四段語料。28 組 VF／靜態在全段逐字幾何、換行、注音字級及方向均一致；單獨英數半格、裸漢字與標點一格、「12」縱中橫一格。ruby 組合可能為較寬注音留白，12 px 的「雨」基字範圍曾量到 12.46875 px。CSS 規則限頁面。[28 筆結果](../build/fangxu/evidence/web.json) |
| 獨立唯讀二審 | 字型審查直接讀二進位，以另一套 fontTools 插值比對 387 個字的輪廓。七組靜態路徑指令均一致，座標最大差 0.4991/1000 em，落在整數取整範圍。八個完整檔的 cmap／UVS GID 逐筆一致。VF 子集另測 wght=777。 |
| 介面與離線複驗 | 二審另用 Chrome 操作 550、缺字與檔案載入失敗，檢查 16 個下載入口。390 px 直排起初裁掉首字右側；改為最右起讀且保留向左捲動，獨立重測 300 字的首尾均可見。還原樣張會將捲位歸零。ZIP 讀者可見網站子集範圍與完整版位置。 |
| EPUB | 早期思源宋體試讀本另存；公開 R1 試讀包內嵌方序靜態 Regular 子集，另附無嵌字控制本。Kobo／讀墨尚未實機驗收。[R1 試讀清單](fangxu-reader-r1.md) |

### 下載與測量條件

只需一般正文或只支援靜態字型時，可單獨下載 Regular。需要 550 或跨多個字重連續調整時，可選 VF。英數半格採既有 OpenType hwid；樣張注音為 65%。試看 550 保留右欄當前固定字重，兩側會顯示各自數值。編輯器遇到網站子集以外的字會列出缺字並暫停比較。

Chrome 158.0.8127.37 本機冷快取，僅統計 WOFF2 本體。首次顯示 Regular，左 VF 1 次／285,008 B、右靜態 1 次／151,276 B；依次讀遍七字重，左仍為 1 次／285,008 B、右累計 7 次／1,051,632 B。本頁同時載入兩種格式，首屏兩者合計 436,284 B，全部切換累計 1,336,640 B。

同一個整數螢幕座標、510 CSS px 裁框、DPR 1 下，250 的四組截圖相同，其他六個字重的 24 組有像素差異。這批比較兩側都來自相同上游 VF。先前 2.003R 實驗中的左欄用官方靜態 OTF，證據另存。像素差異的來源與主觀閱讀偏好未定。name ID 5 沿用上游字型版本 2.003；方序本機候選身分記在家族、完整名稱、PS 名、唯一 ID 及檔案雜湊。

### 重跑 workflow

本機使用 HarfBuzz hb-subset 15.2.0、Python 3.12、fontTools 4.69.1、Brotli、Playwright 與系統 Chrome。在專案根目錄執行：

```sh
FONT_PYTHON=python3 \
  workflows/fangxu/run.sh build/fangxu-next
```

腳本使用該 Python 的套件與系統 hb-subset；所有字型輸入僅來自本專案 upstream。輸出新目錄可保留舊成品。workflow 依序建置、審查字型、測量網站、打包離線 ZIP 及核對 EPUB SHA。另一個唯讀上下文執行的二審記錄在上表；重跑腳本只重現自動驗證。手動重開預覽可在專案根目錄執行 `python3 -m http.server 18746 --bind 127.0.0.1 --directory build/fangxu`，再開啟 `http://127.0.0.1:18746/site/`。

其餘環境包括 Safari、Firefox、實體手機與電子紙閱讀器待驗。若接續真機試讀，Kobo 與讀墨各估 20–30 分鐘，不含匯入等待。

最終離線包為 1,349,127 B，SHA-256 為 `95c48d243e9df4a6fd057e503c0a2c4f9aaeff45376af8b5dc375a9fb1d7cba7`。獨立二審確認 15 個項目 CRC 完整、8 個網站字型連結與獨立的完整版取檔提示。另以一般 Chrome 直接開啟解壓縮的 file:// 頁面，實測 550／400、長文切換及還原後兩欄捲位皆為 0。
