# 方序宋體（暫名）網站 Regular 對照

[八張樣卡同頁圖](../build/web-regular/run-03/regular.png) · [逐卡量測與 VF 軸測試](../build/web-regular/run-03/metrics.json) · [本機決策紀錄](decisions.jsonl)

| 工作 | 實作與一審 | 獨立唯讀二審 |
| --- | --- | --- |
| 固定輸入 | 取得 TC 2.003R 的 VF TTF，沿用已核對的靜態 OTF。兩檔使用相同 tag 的 Adobe OFL。 | 從官方 Git refs、tree、兩檔 name/fvar/cmap 與原始語料重查。VF 預設 250、Regular 為 400。268 個不同測試碼位在兩檔均有非零 GID。[來源與雜湊](../upstream/README.md) |
| 製作四格 | `/specimens/?regular` 同頁展示靜態／VF 的橫排、直排，每格再分 12／16 px。兩欄只切換上游原始字型，VF 明訂 400。 | 以獨立 Chrome 測量字格、縱中橫位置、注音、逐段折行與 390 px 溢出。詳見下方。 |
| 保留 EPUB | 對四本試讀檔逐一核對工作開始前的 SHA-256，全數吻合；既有三張瀏覽器 PNG 另行重跑，比對逐位元組相同。 | 獨立解包確認四本 CRC、雜湊、章節正文、翻頁方向與嵌字模式；兩本嵌字均為靜態 OTF、隨書授權與上游一致。[四本與真機待驗清單](reader-check.md) |

## 樣張與反例

兩個方向均使用原版 hwid、全格標點及 65% 注音。Chrome 158.0.8127.37 實際使用靜態 SourceHanSerifTC-Regular 與可變 SourceHanSerifTCVF-Regular，樣張漢字及標點各 12／16 px，英數 6／8 px，直排兩位數同占 12／16 px。相同 VF 文字位置改測 250、400、900，三次 PNG 皆不同，留在同一輸出目錄。畫面細節與換行仍受引擎及裝置影響。

首輪驗證假設注音與正文的 DOM 邊界框必須完全分離，12 px 橫排的框實測重疊 4 px。邊界框包含字型度量空間，不能從它直接判斷墨跡碰撞；改以位置中心驗證方位，保留 boxGap 原值供複查。另一次原先用 VF 預設 PostScript 名稱比對，Chrome 在 400 實際回報 Regular，已改成檢查實際 named instance。12 px 輕聲與複筆字的電子紙辨讀仍待真機。

二審以獨立 Playwright 程式直接開啟樣張。1280 與 390 px 視窗均為八卡；兩檔在第一、二段折行文字一致。第一段在 1280 px 橫排三行（25、24、10 字），直排四欄（17、17、17、8 字）；390 px 的 16 px 橫排為 20、20、19 字。五個注音在直排都居右，橫排都居上。兩種字級的縱中橫到下一字「頁」的起點恰隔一格。

## 複驗與下一步

在專案根目錄以有 Playwright 的 Python 執行 `python tools/verify-web-regular.py build/web-regular/new-run`，需系統 Chrome。輸出目錄必須是全新目錄；驗證器會自行啟動 loopback HTTP 並關閉。用 `rg '"format": "VF"' docs/decisions.jsonl` 查同格式，再以方向、字級、環境縮小範圍；若新證據衝突，附新 ID 與舊 ID、原因，不修改舊列。

網站本輪採用兩個未改動的上游字型配合 CSS；名稱待定。Kobo、讀墨的實際靜態嵌字、回退與電子紙可讀性尚待試讀，各估 20–30 分鐘。其他網站引擎尚未驗收。

### 二審同座標像素比較

獨立審查將每卡正文移至相同整數座標，排除標題，固定寬 549 CSS px、DPR 1，在 Chrome Canvas 比對兩張 PNG 的紅色通道。12 px 橫排／直排各有 5,711／5,775 個像素不同，16 px 各有 9,247／9,249 個不同；四組靜態自比對均為零。此為二審現場量測，原始比較影像未另存。原因及哪一版較易辨讀尚未判定。

先前在隔離輸出目錄重跑三張基準 PNG，均與原件逐位元組相同。舊版 layout-check.json 少了現行驗證程式輸出的 rubySize 欄位；既有 JSON 保留原貌。

依二審補強驗證器後另存第四次輸出。[四組同座標原圖](../build/web-regular/run-04/)與[機器量測](../build/web-regular/run-04/metrics.json)完整重現上述四筆差值及靜態自比零差異。八卡全頁 PNG 與第三次輸出逐位元組相同。
