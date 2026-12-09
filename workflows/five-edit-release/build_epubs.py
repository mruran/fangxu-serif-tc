"""Repackage the accepted, identical corpus with the actual v0.1.1 Regular TTF."""
from pathlib import Path
import hashlib
import io
import json
import sys
import uuid
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

def sha(b):return hashlib.sha256(b).hexdigest()
def build(templates,regular,out):
    out.mkdir(parents=True,exist_ok=True)
    with ZipFile(templates/'Fangxu-FiveEdits-horizontal-control.epub') as z:
        pages={p:z.read(p) for p in ['EPUB/book.xhtml','EPUB/proof.xhtml','EPUB/nav.xhtml']}
    assert sha(pages['EPUB/book.xhtml'])=='751be6414b64cef0290e2479bb7938ca249b7bdd6548391d306eaac8215d697b'
    chars=set(''.join(''.join(ET.fromstring(x).itertext()) for x in pages.values()))
    assert set('〥䛐乄亖盶')<=chars
    with TTFont(regular,recalcTimestamp=False) as f:
        assert f['name'].getDebugName(5)=='Version 0.1.1' and f['OS/2'].usWeightClass==400 and 'glyf' in f and 'fvar' not in f
        opts=subset.Options();opts.layout_features=['*'];opts.name_IDs=['*'];opts.name_languages=['*']
        sub=subset.Subsetter(options=opts);sub.populate(text=''.join(chars));sub.subset(f)
        buf=io.BytesIO();f.save(buf);blob=buf.getvalue()
    with TTFont(regular) as f, TTFont(io.BytesIO(blob)) as small:
        faces=[(x.getBestCmap(),x.getGlyphSet()) for x in (f,small)]
        for ch in chars:
            contours=[]
            for cmap,glyphs in faces:
                pen=RecordingPen();glyphs[cmap[ord(ch)]].draw(pen);contours.append(pen.value)
            assert contours[0]==contours[1],ch
        assert 'vert' in {r.FeatureTag for r in small['GSUB'].table.FeatureList.FeatureRecord}
    for flow in ['horizontal','vertical']:
        for mode in ['control','embedded']:
            suffix=f'{flow}-{mode}.epub'
            dest=out/('Fangxu-0.1.1-'+suffix)
            with ZipFile(templates/('Fangxu-FiveEdits-'+suffix)) as src:
                assets={n:src.read(n) for n in src.namelist()}
            assert all(assets[n]==b for n,b in pages.items())
            opf=assets['EPUB/book.opf'].decode().replace('方序宋體五字定稿','方序宋體 v0.1.1')
            opf=re.sub(r'urn:uuid:[\da-f-]+','urn:uuid:'+str(uuid.uuid5(uuid.NAMESPACE_URL,'Fangxu-0.1.1/'+suffix)),opf)
            if mode=='embedded':
                del assets['EPUB/fonts/Fangxu-Regular.otf'];assets['EPUB/fonts/Fangxu-Regular.ttf']=blob
                opf=opf.replace('Fangxu-Regular.otf','Fangxu-Regular.ttf').replace('font/otf','font/ttf')
                assets['EPUB/book.css']=assets['EPUB/book.css'].replace(b'Fangxu-Regular.otf',b'Fangxu-Regular.ttf').replace(b'opentype',b'truetype')
            assets['EPUB/book.opf']=opf.encode()
            with ZipFile(dest,'w') as z:
                for path,value in assets.items():
                    item=ZipInfo(path,(2026,12,9,0,0,0));item.compress_type=ZIP_STORED if path=='mimetype' else ZIP_DEFLATED;z.writestr(item,value)
            with ZipFile(dest) as z:
                assert z.testzip() is None and all(z.read(n)==b for n,b in pages.items())
                assert (b'@font-face' in z.read('EPUB/book.css'))==(mode=='embedded')
                fonts=[n for n in z.namelist() if n.endswith(('.ttf','.otf','.woff2'))]
                if mode=='control':assert not fonts
                else:assert len(fonts)==1 and fonts[0].endswith('.ttf') and z.read(fonts[0])==blob
    print(json.dumps({'regular_sha256':sha(regular.read_bytes()),'embedded_sha256':sha(blob),'subset_bytes':len(blob),'outline_verified_characters':len(chars)},indent=2))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
