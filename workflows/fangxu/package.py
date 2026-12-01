"""Create a self-contained offline preview, leaving full-font downloads separate."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

out=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[2]
intro="""方序宋體｜Fangxu Serif TC

解壓縮整個 ZIP，再用 Chrome 開啟 index.html。若瀏覽器限制本機字型，請在解壓縮目錄執行
python3 -m http.server 8765 --bind 127.0.0.1
開啟 http://127.0.0.1:8765/ 。結束時按 Ctrl+C。

左欄可變，右欄為獨立靜態。選擇同一字重後可試看 550，靜態欄保留已選固定字重。
部分輸入字超出網站子集時，頁面會列出缺字並暫停比較。按還原樣張可繼續。
網站 WOFF2 收錄 387 個 Unicode 碼位。完整 44,779 碼位 TTF 另存於原專案 build/fangxu/full。
七個靜態 TTF 分別由上游 VF 的具名座標實例化。
本機候選源自 Adobe Source Han Serif TC 2.003R；字型沿用 SIL OFL 1.1，詳見 OFL.txt。
"""
(out/"site/試讀說明.txt").write_text(intro)
(out/"full/說明.txt").write_text("方序宋體｜Fangxu Serif TC\n完整字集 TTF：VF 可變及七個獨立靜態字重。來源、命名、授權與字重說明見隨附文件。\n")
(out/"full/來源與命名.txt").write_text("Adobe Source Han Serif TC VF 2.003R\nCommit 7889f11bf31170b5d092a083b357c8c8130f89e0\nFangxu Serif TC 本機候選重新命名；靜態字重為 wght 250/300/400/500/600/700/900 固定實例。完整檔保留原碼位與 UVS。\n")
with ZipFile(out/"FangxuSerifTC-Offline-Web.zip","w",compression=ZIP_DEFLATED) as z:
    for path in sorted((out/"site").rglob("*")):
        if path.is_file():
            data=path.read_bytes()
            if path.name=="index.html":
                data=data.replace(b'<html lang=',b'<html data-offline lang=',1)
            z.writestr(str(path.relative_to(out/"site")),data)
with ZipFile(out/"FangxuSerifTC-Offline-Web.zip") as z:
    assert z.testzip() is None and sum(n.endswith(".woff2") for n in z.namelist())==8
    assert z.read("OFL.txt")==(root/"upstream/LICENSE.txt").read_bytes()
