# v0.1.1 五字定稿轉檔

輸入為核准的 Fangxu shape-09 CFF2 VF，建置程式會核對 SHA-256。以相同的三個輪廓主點轉成相容的二次曲線，保留 wght 軸映射，再用 HarfBuzz 產生七個靜態檔。發行字型的 name ID 5 是 Version 0.1.1，head.fontRevision 的數值編碼為 0.101。

需求為 Python 3、fontTools、uharfbuzz、HarfBuzz CLI，以及五字定稿的 CFF2 來源檔。建置指令為 `python build_ttf.py FangxuSerifTC-VF.otf output`。將專案 OFL.txt 放入 output，再以 `python build_epubs.py TEMPLATE_EPUB_DIR output/FangxuSerifTC-Regular.ttf epub` 產生四本 EPUB。範本沿用同一千字正文與五字核對章。check_raster.cpp 使用 FreeType 比對來源和發行字形。
