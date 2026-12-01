"""Build full Fangxu TTF downloads and dataset-limited WOFF2 web specimens."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
UP = ROOT / "upstream"
SRC = UP / "SourceHanSerifTC-VF.ttf"
FAMILY = "Fangxu Serif TC"
PS = "FangxuSerifTC"


def rename(f, weight, styles):
    n = f["name"]
    vf = weight is None
    style = styles[250 if vf else weight]
    family_ps = PS + ("VF" if vf else "")
    ps = family_ps + "-" + style
    identities = {1,2,3,4,6,16,17,18,20,21,22,25}
    n.names = [r for r in n.names if r.nameID not in identities and (vf or r.nameID < 256)]
    for lang, fam in [(0x409,FAMILY),(0x404,"方序宋體")]:
        # Name IDs 1/2 use conventional regular/bold style linking.
        legacy = fam if weight in (400,700) else fam+" "+("VF" if vf else style)
        values = {1:legacy,2:"Bold" if weight==700 else "Regular",3:"Fangxu-1.0-"+ps,
                  4:fam+" "+("VF " if vf else "")+style,6:ps,16:fam,17:style}
        if vf:
            values[25] = family_ps
        for idx, value in values.items():
            n.setName(value,idx,3,1,lang)
    if vf:
        for inst in f["fvar"].instances:
            for r in n.names:
                if r.nameID == inst.postscriptNameID:
                    r.string=(family_ps+"-"+styles[int(inst.coordinates["wght"])]).encode(r.getEncoding())
    else:
        if "STAT" in f:
            del f["STAT"]
        f["OS/2"].usWeightClass = weight
        f["OS/2"].fsSelection &= ~((1<<5)|(1<<6))
        if weight in (400,700):
            f["OS/2"].fsSelection |= 1 << (5 if weight==700 else 6)
        f["head"].macStyle = (f["head"].macStyle & ~1) | int(weight==700)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("output",type=Path)
    out=ap.parse_args().output.resolve()
    if not out.is_relative_to(ROOT) or out==ROOT:
        ap.error("Select an output directory inside the project")
    if any(out.rglob("*.ttf")) or any(out.rglob("*.woff2")):
        ap.error("Choose a new directory to preserve existing fonts")
    for line in (UP/"SHA256SUMS.txt").read_text().splitlines():
        digest,name=line.split()
        assert sha256((UP/name).read_bytes()).hexdigest()==digest
    full=out/"full"
    web=out/"site"
    full.mkdir(parents=True,exist_ok=True)
    (web/"fonts").mkdir(parents=True,exist_ok=True)
    f=TTFont(SRC,recalcTimestamp=False)
    styles={int(i.coordinates["wght"]):f["name"].getDebugName(i.subfamilyNameID) for i in f["fvar"].instances}
    assert list(styles)==[250,300,400,500,600,700,900]
    sample=(ROOT/"specimens/index.html").read_text().split('<template id="text">')[1].split('</template>')[0]
    paragraphs=ET.fromstring("<r>"+sample+"</r>")
    corpus="\n".join("".join(p.itertext()) for p in paragraphs)
    # Editable ruby syntax uses base{reading}; markup is rendered as DOM text.
    for r in paragraphs.iter("rt"):
        r.text="{"+r.text+"}"
    editable="\n".join("".join(p.itertext()) for p in paragraphs)
    chars=set("方序宋體"+corpus+(ROOT/"specimens/han-200.txt").read_text()) | set(map(chr,range(32,127))) | set(map(chr,range(0x3105,0x312a)))
    chars=(chars-set("\r\n")) & set(map(chr,f.getBestCmap()))
    rename(f,None,styles)
    vf=full/(PS+"-VF.ttf")
    f.save(vf)
    f.close()
    entries=[]
    with TemporaryDirectory(dir=out) as tmp:
        for w in [None,*styles]:
            path=vf
            if w is not None:
                path=full/(PS+"-"+styles[w]+".ttf")
                raw=Path(tmp)/"instance.ttf"
                subprocess.run(["hb-subset",str(SRC),"--keep-everything","--retain-gids",
                                f"--variations=wght={w}","-o",str(raw)],check=True,timeout=600)
                with TTFont(raw,recalcTimestamp=False) as st:
                    rename(st,w,styles)
                    st.save(path)
            with TTFont(path,recalcTimestamp=False) as sf:
                opts=subset.Options()
                opts.name_IDs=["*"]
                opts.name_languages=["*"]
                opts.layout_features=["*"]
                sub=subset.Subsetter(options=opts)
                sub.populate(text="".join(sorted(chars)))
                sub.subset(sf)
                sf.flavor="woff2"
                dest=web/"fonts"/(path.stem+".woff2")
                sf.save(dest)
            entries.append(dict(weight=w,style=styles[w] if w else "VF",full=path.name,
                                fullBytes=path.stat().st_size,web=dest.name,webBytes=dest.stat().st_size))
            print(path.name,entries[-1],flush=True)
    for dest in [web,full]:
        shutil.copyfile(UP/"LICENSE.txt",dest/"OFL.txt")
    config=dict(entries=entries,coverage="".join(sorted(chars)),sample=editable)
    (web/"fonts.js").write_text("const FONT_DATA = "+json.dumps(config,ensure_ascii=False)+";\n")
    (out/"manifest.json").write_text(json.dumps(config,ensure_ascii=False,indent=2)+"\n")
    shutil.copytree(Path(__file__).parent/"site",web,dirs_exist_ok=True)


if __name__=="__main__":
    main()
