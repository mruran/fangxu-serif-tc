# 方序宋體｜Fangxu Serif TC

[線上試字](https://mruran.github.io/fangxu-serif-tc/) · [下載 v0.1.0-rc.1](https://github.com/mruran/fangxu-serif-tc/releases/tag/v0.1.0-rc.1) · [建置與二審](docs/fangxu-delivery.md) · [Kobo／讀墨試讀](docs/fangxu-reader-r1.md)

方序宋體由 Adobe 思源宋體 TC 2.003R 衍生。保留完整繁中字集，提供可變 TTF、七個固定字重，以及橫／直排離線對照。這是宋體的排版實驗，不是仿宋重製。字型沿用 [SIL OFL 1.1](OFL.txt)，保留 Adobe 的版權與保留名稱聲明。

- 只用正文：選靜態 Regular。需要多個字重或連續調整：選可變 TTF（250–900）。
- 離線網頁 ZIP：解壓後用瀏覽器打開 `index.html`；只含展示用 WOFF2 子集，不是完整網頁字型。
- EPUB3 試讀包：含橫／直排各一組靜態嵌字與無嵌字對照；已通過 EPUBCheck，Kobo／讀墨實機尚未驗收。

| 從這裡開始 | 內容 |
| --- | --- |
| [上游版本與授權](upstream/README.md) | 固定 Adobe 2.003R，確認授權、保留名稱和原檔大小 |
| [開發與驗收](docs/plan.md) | 先留原版證據，再小幅更改 |
| [等寬樣張驗收](docs/layout-baseline.md) | Chrome 12／16 px、橫排／直排、比例／半格對照 |
| [樣張語料](specimens/cases.md) | 同一段文字、標點、注音與數字橫排 |
| [200 個代表漢字](specimens/han-200.txt) | 第一輪核對清單，不含標點與測試控制字 |

**原版大小參考**（GitHub 顯示值，單檔未壓縮與 ZIP 分開看）：

| Adobe 思源宋體繁中 | 大小 |
| --- | ---: |
| [TC Regular 靜態 OTF，單一字重](https://github.com/adobe-fonts/source-han-serif/blob/release/OTF/TraditionalChinese/SourceHanSerifTC-Regular.otf) | 23.4 MB（實測 24,542,148 bytes） |
| [TC 可變 TTF，單檔](https://github.com/adobe-fonts/source-han-serif/blob/release/Variable/TTF/SourceHanSerifTC-VF.ttf) | 57.1 MB |
| [2.003R 全套臺灣繁中靜態 OTF ZIP](https://github.com/adobe-fonts/source-han-serif/releases/expanded_assets/2.003R) | 132 MB |
| [2.003R 臺灣地區子集靜態 OTF ZIP](https://github.com/adobe-fonts/source-han-serif/releases/expanded_assets/2.003R) | 45.1 MB |

第一輪只用 TC Regular 靜態 OTF。不拿縮小字集後的樣張檔去宣稱「同字集壓縮」。

**前期基準** 已完成原版核對與 Chrome 的英數、注音及連續標點 A/B。四本 EPUB 已通過 EPUBCheck，待 Kobo、讀墨實機試讀。[舊版試讀紀錄](docs/reader-check.md)

網站另有[靜態與 VF 的 Regular 對照](docs/web-regular.md)，共用上游原檔與同一組 CSS，以 12／16 px 分別驗收橫排、直排。該頁的圖片為本機建置產物，不提交至 Git。
