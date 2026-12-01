"""Build EPUB reader fixtures using the pinned Fangxu Regular delivery."""
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from uuid import NAMESPACE_URL, uuid5
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build' / 'fangxu-epub-regular-1'
OUT.mkdir(parents=True, exist_ok=True)
BASE_FONT = ROOT / 'build' / 'fangxu' / 'full' / 'FangxuSerifTC-Regular.ttf'
SOURCE_SHA = 'ba8d04c90f66a6eb988718a6a54191cd8591846994755568d60c46d1e5e4eb4d'
assert sha256(BASE_FONT.read_bytes()).hexdigest() == SOURCE_SHA
BUILD_ID = 'FX-EP-R1-' + SOURCE_SHA[:8]
LICENSE = ROOT / 'upstream' / 'LICENSE.txt'
FAMILY = 'Fangxu Serif TC EPUB R1'
PS = 'FangxuSerifTCEPUBR1-Regular'
STAMP = (2026, 12, 1, 0, 0, 0)
STAMP_ISO = '2026-12-01T00:00:00Z'

for entry in (ROOT / 'upstream' / 'SHA256SUMS.txt').read_text().splitlines():
    digest, name = entry.split(maxsplit=1)
    assert sha256((ROOT / 'upstream' / name.strip()).read_bytes()).hexdigest() == digest, name

html = (ROOT / 'specimens' / 'index.html').read_text()
parts = re.findall(r'<p>(.*?)</p>', html.split('<template id="text">')[1].split('</template>')[0], re.S)
assert len(parts) == 4
assert '<ruby>' in parts[2] and 'class="pair half"' in parts[2]

def xhtml(title, content, body_class='sample'):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="zh-Hant-TW" xml:lang="zh-Hant-TW">
<head><title>{escape(title)}</title><link rel="stylesheet" href="style.css"/></head>
<body class="{body_class}">{content}</body></html>'''

contents = [('正文與標點', ''.join(f'<p>{p}</p>' for p in parts[:2])),
            ('注音、數字與小字', ''.join(f'<p>{p}</p>' for p in parts[2:]))]
books = {}
all_text = set()
for direction, label in [('horizontal', '橫排'), ('vertical', '直排')]:
    for mode, mode_label in [('embedded', '嵌字'), ('control', '不嵌字')]:
        name = f'Fangxu-R1-{direction}-{mode}.epub'
        book_title = f'方序宋體 R1：{label}／{mode_label}'
        markup = {'nav.xhtml': xhtml('目錄', '<nav epub:type="toc" id="toc"><h1>目錄</h1><ol>' + ''.join(
                  f'<li><a href="chapter{i}.xhtml">{t}</a></li>' for i, (t, _) in enumerate(contents,1))
                  + '</ol></nav>', 'nav')}
        for i, (title, text) in enumerate(contents,1):
            markup[f'chapter{i}.xhtml'] = xhtml(title, f'<main><h1>{title}</h1>{text}<p class="build-id">{BUILD_ID}</p></main>')
        if mode == 'embedded':
            for value in markup.values():
                all_text.update(c for c in ''.join(ET.fromstring(value).itertext()) if c not in '\r\n\t')
        books[name] = (direction, mode, book_title, markup)

with TemporaryDirectory() as tmp:
    font = TTFont(BASE_FONT, recalcTimestamp=False)
    orig = font.getBestCmap()
    assert not (need := set(map(ord, all_text)) - orig.keys()), sorted(need)
    options = subset.Options()
    options.layout_features = ['*']
    options.name_IDs = ['*']
    options.name_languages = ['*']
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=set(map(ord, all_text)))
    sub.subset(font)
    mapping = {1:FAMILY, 2:'Regular', 3:PS+';EPUB trial 1', 4:FAMILY+' Regular',6:PS,16:FAMILY,17:'Regular',18:FAMILY+' Regular',20:PS,21:FAMILY,22:'Regular',25:PS}
    for n in font['name'].names:
        if n.nameID in mapping:
            n.string = mapping[n.nameID].encode(n.getEncoding(), errors='strict')
    assert 'glyf' in font and 'CFF ' not in font
    assert not set(map(ord, all_text)) - font.getBestCmap().keys()
    assert not any(k in font for k in ['fvar','gvar','CFF2'])
    assert {'hwid','vert'} <= {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}
    path = Path(tmp) / 'trial.ttf'
    font.save(path)
    blob = path.read_bytes()

def zip_entry(z, name, data, stored=False):
    info = ZipInfo(name, STAMP)
    info.compress_type = ZIP_STORED if stored else ZIP_DEFLATED
    z.writestr(info, data)

CONTAINER = '''<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''
MAIN_CSS = '''
body { margin: 5%; }
.sample { line-height: 2; line-break: strict; text-spacing-trim: space-all; overflow-wrap: normal; }
.sample h1 { font-size: 1.25em; }
.sample p { margin: 0 0 0.6em; }
ruby { white-space: nowrap; }
rt { font-size: 65%; }
.half { font-feature-settings: "hwid"; font-kerning: none; font-variant-ligatures: none; }
'''
VERT_CSS = '''
.sample { writing-mode: vertical-rl; -epub-writing-mode: vertical-rl; text-orientation: mixed; }
.sample ruby { ruby-position: inter-character; }
.pair { text-combine-upright: all; -epub-text-combine: horizontal; }
.latin-token { white-space: nowrap; }
'''
for name, (direction, mode, book_title, markup) in books.items():
    embed = mode == 'embedded'
    css = MAIN_CSS + (VERT_CSS if direction == 'vertical' else '')
    font_items = ''
    if embed:
        css = f'@font-face {{font-family: "{FAMILY}"; src: url("fonts/trial.ttf") format("truetype");}}\n'+css+f'\n.sample, .nav {{font-family: "{FAMILY}", serif;}}'
        font_items = '<item id="font" href="fonts/trial.ttf" media-type="font/ttf"/><item id="license" href="fonts/OFL.txt" media-type="text/plain"/>'
    else:
        css += '\n.sample, .nav {font-family: serif;}'
    uid = str(uuid5(NAMESPACE_URL, 'urn:fangxu-epub-regular-v1:'+name))
    spine = 'rtl' if direction == 'vertical' else 'ltr'
    opf = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="id" version="3.0" xml:lang="zh-Hant-TW">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:uuid:{uid}</dc:identifier><dc:title>{escape(book_title)}</dc:title><dc:language>zh-Hant-TW</dc:language><meta property="dcterms:modified">{STAMP_ISO}</meta></metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="style" href="style.css" media-type="text/css"/>
<item id="chapter1" href="chapter1.xhtml" media-type="application/xhtml+xml"/>
<item id="chapter2" href="chapter2.xhtml" media-type="application/xhtml+xml"/>{font_items}</manifest>
<spine page-progression-direction="{spine}"><itemref idref="chapter1"/><itemref idref="chapter2"/></spine></package>'''
    with ZipFile(OUT / name, 'w') as z:
        zip_entry(z,'mimetype','application/epub+zip',True)
        zip_entry(z,'META-INF/container.xml',CONTAINER)
        zip_entry(z,'EPUB/package.opf',opf)
        zip_entry(z,'EPUB/style.css',css)
        for local, value in markup.items():
            zip_entry(z,'EPUB/'+local,value)
        if embed:
            zip_entry(z,'EPUB/fonts/trial.ttf',blob)
            zip_entry(z,'EPUB/fonts/OFL.txt',LICENSE.read_bytes())
    print(f'{name}: {(OUT / name).stat().st_size:,} bytes')

(OUT / 'FONT-PROVENANCE.txt').write_text(f'{BUILD_ID}\n{BASE_FONT.name}: {SOURCE_SHA}\nEmbedded fonts/trial.ttf: {sha256(blob).hexdigest()}\nSize: {len(blob)} bytes\nDistinct text codepoints: {len(all_text)}\n', encoding='utf-8')
