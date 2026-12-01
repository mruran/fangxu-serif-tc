# 方序宋體 R1 試讀

用最終 Fangxu Serif TC 靜態 Regular TTF 建立子集，而不是沿用先前 TCSerif 樣書的思源靜態 OTF。新舊樣書都保留，驗收證據不得混用。輸出在 `build/fangxu-epub-regular-1/`，每章可見版本 ID `FX-EP-R1-ba8d04c9`。

橫排、直排各有嵌字和無字型控制。相同方向兩本的 XHTML 逐位元組相同；直排 spine 為 RTL。內嵌子集 106,268 bytes，覆蓋 133 個樣本文字碼位；上游 OFL 原文逐位元組相符。原始字型、子集、四本的 SHA-256 及 EPUBCheck 5.4.0 的零錯誤、零警告紀錄均在輸出目錄。這是資料與格式驗證，非 Kobo／讀墨實機。

重建用具備 FontTools 的 Python 執行 `tools/build-fangxu-epub-regular.py`；腳本會拒絕不符基準 SHA-256 的 Regular 輸入。試讀先開兩本直排版，按輸出目錄 `DEVICE-CARD.txt` 對照。瀏覽器後續若補 Firefox／Safari，不單靠 `document.fonts.check()`：對實際 FontFace 等待載入，查網路與渲染證據，並做可區別的無字型對照。

## Kobo 實機紀錄

1. 先用現有韌體。在「更多 → 設定 → 裝置資訊」記下型號和完整版本，不必為試讀更新或降版。只記型號／版本，不需序號。
2. 解壓 ZIP，將兩本直排 `.epub` 放到 `KOBOeReader` 磁碟最外層，不放進隱藏的 `.kobo`；退出磁碟並等匯入。先以原副檔名、同一書內字型設定和同一段落對照。
3. 若要加測 `.kepub.epub`，另做一輪、只變更副檔名，記錄實際使用哪一份；以 `FX-EP-R1-ba8d04c9` 檢查樣本。分別記載匯入、首開／重開、注音或 Ruby 標註、標點／數字、裁切、換行與翻頁方向。
4. Kobo 指出 `6.0.279225` 有新渲染器，可能改變分頁；該版本上的副檔名只視為測試條件，不據此認定舊指南所述渲染器名稱。相同畫面也不單獨證明已套用嵌字。

[USB 匯入](https://help.kobo.com/hc/en-us/articles/360024775093-Add-non-protected-PDF-and-ePub-files-to-your-Kobo-eReader-using-your-computer) · [6.0 渲染與匯入說明](https://help.kobo.com/hc/en-us/articles/43753873356055-Missing-books-reading-stats-or-notes-after-Kobo-software-update) · [6.0+ Beta 說明](https://help.kobo.com/hc/en-us/articles/44033559633175-Learn-more-about-the-Kobo-eReader-beta-software-6-0) · [Kobo 出版方試讀指南](https://github.com/kobolabs/epub-spec#sideloading-for-testing-purposes)
