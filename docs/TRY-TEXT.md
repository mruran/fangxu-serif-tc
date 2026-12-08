# 網頁試字字集

- 樣張沿用輕量字型；輸入字元超出原樣張字集、但在擴充字集內時，才載入擴充版。超出擴充字集的字仍顯示，並提示可能使用系統字型。
- 擴充字集每款涵蓋 2,356 個 Unicode 碼位。以 Unicode CLDR 48 的 [繁體中文主字集](https://github.com/unicode-org/cldr/blob/release-48/common/main/zh_Hant.xml) 為基礎，加入原樣張字集、ASCII、注音、常用標點與試字範例。附 [Unicode 資料授權](CLDR-LICENSE.txt)。
- 擴充檔取自 [方序 RC1 的可變 TTF 與七款靜態 TTF](https://github.com/mruran/fangxu-serif-tc/releases/tag/v0.1.0-rc.1)，用 FontTools 4.69.1 與 Brotli 1.2.1 產生 WOFF2，保留 OpenType 排版功能。保留各字重、橫直排、注音與縱中橫；下載表顯示擴充子集的大小。
- 「。」使用 U+3002，小數點使用 U+002E。試排依繁體中文及橫／直排設定選用字型原有的標點，不改輪廓，不自動替換使用者輸入。
- 網頁試字檔不等於整套安裝字型。Release、完整下載、EPUB 檔與字型匯出流程不變。
