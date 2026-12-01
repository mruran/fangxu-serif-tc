# 原始輸入

- 上游：[Adobe Source Han Serif](https://github.com/adobe-fonts/source-han-serif)
- 基準：[2.003R](https://github.com/adobe-fonts/source-han-serif/releases/tag/2.003R)，發行 commit：`7889f11bf31170b5d092a083b357c8c8130f89e0`。
- 首選輸入：臺灣繁中 Language Specific OTF 套件中的 `SourceHanSerifTC-Regular.otf`。TC 不是 HC；臺灣地區子集 TW 也不是完整的 TC。
- [該標籤授權原文](https://github.com/adobe-fonts/source-han-serif/blob/2.003R/LICENSE.txt)：SIL OFL 1.1，保留字型名稱 `Source`。發行改版時用新的家族名，沿用 OFL 並保留上游版權及授權原文。
- 不匯入 cwTeX 來源的字形：[來源爭議與上游警告](https://github.com/l10n-tw/cwtex-q-fonts#版權爭議)。

2026-11-30 已從此標籤取回 Regular 與授權原文，兩檔均與 GitHub API 回報的 Git blob ID 相符。SHA-256 見同層清單（在本目錄執行 `shasum -a 256 -c SHA256SUMS.txt`）。原檔不覆寫、不直接編輯。上游專案的 Masters、build 和 COMMANDS.txt 可用於後續需要重建的工作；不可把另一個分支的建置來源誤記成已與 2.003R 二進位逐檔對上。

## 2.003R 驗證值

以下是 GitHub API 回報的原檔資訊。Git blob ID 可用 `git hash-object 檔名` 核對，與 SHA-256 是不同的值。

| 原檔 | bytes | Git blob ID |
| --- | ---: | --- |
| `LICENSE.txt` | 4,463 | `07235a78b936958799812313565ba0d03e7cd7dd` |
| `SourceHanSerifTC-Regular.otf` | 24,542,148 | `e55348907888683de505295c5d10403e572f463a` |

## TC 可變 TTF 與靜態 Regular 對照

兩個原檔共用同一 commit 的 LICENSE.txt。VF 固定取自 [Variable/TTF/SourceHanSerifTC-VF.ttf](https://github.com/adobe-fonts/source-han-serif/blob/7889f11bf31170b5d092a083b357c8c8130f89e0/Variable/TTF/SourceHanSerifTC-VF.ttf)，59,898,316 bytes，Git blob 為 `0fa7b2d9a688a8607df228d50e1cb2990f22abac`，SHA-256 已併入同層清單。VF 的 wght 範圍是 250–900，預設 250；本樣張指定 Regular named instance 的 400。靜態檔 OS/2 字重為 400。

獨立核對官方 tag、tree、兩個原檔與授權 blob 均相符。兩檔 name ID 0 保留 Adobe 2017–2024 及保留名稱 Source；官方獨立授權檔文首為 2017–2022，兩份原文均保留。兩檔 best cmap 均為 44,779 碼位，200 個代表字與四段正文聯集 268 碼位皆對應非零 GID。
