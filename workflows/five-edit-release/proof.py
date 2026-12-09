"""Write a self-contained proof for the approved five glyphs."""
import io,base64,json,sys,html
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.svgPathPen import SVGPathPen
chars='〥䛐乄亖盶'
paths={};css=[]
for tag,path in zip(('Before','Approved','Release'),map(Path,sys.argv[1:4])):
    font=TTFont(path);o=subset.Options();o.name_IDs=['*'];sub=subset.Subsetter(options=o);sub.populate(text=chars);sub.subset(font)
    paths[tag]={}
    for w in (250,300,400,500,600,700,900):
        glyphs=font.getGlyphSet(location={'wght':w})
        paths[tag][w]={}
        for c in chars:
            pen=SVGPathPen(glyphs,ntos=lambda v:format(v,'.2f').rstrip('0').rstrip('.') if v else '0')
            glyphs[font.getBestCmap()[ord(c)]].draw(pen);paths[tag][w][c]=pen.getCommands()
    font.flavor='woff2';buf=io.BytesIO();font.save(buf)
    css.append('@font-face{font-family:'+tag+';font-weight:250 900;src:url(data:font/woff2;base64,'+base64.b64encode(buf.getvalue()).decode()+')}')
template=Path(__file__).with_name('proof-template.html').read_text()
license=(Path(sys.argv[3]).parent/'OFL.txt').read_text()
template=template.replace('</main>','<details><summary>Adobe 歸屬與 SIL OFL 1.1</summary><pre style="white-space:pre-wrap">'+html.escape(license)+'</pre></details></main>')
Path(sys.argv[4]).write_text(template.replace('/*fontfaces*/',''.join(css)).replace('/*paths*/{}',json.dumps(paths,ensure_ascii=False,separators=(',',':'))))
