"""Audit the final binaries including all Unicode and variation-selector mappings."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from fontTools.ttLib import TTFont

root=Path(__file__).resolve().parents[2]
out=Path(sys.argv[1]).resolve()
up=root/"upstream"
manifest=json.loads((out/"manifest.json").read_text())
coverage=set(map(ord,manifest["coverage"]))
def mappings(f):
    def gid(name):
        return None if name is None else f.getGlyphID(name)
    cmap={u:gid(n) for u,n in f.getBestCmap().items()}
    uv={(vs,u):gid(n) for t in f["cmap"].tables if t.format==14 for vs,items in t.uvsDict.items() for u,n in items}
    return cmap,uv

def legal(f):
    return {r.nameID:r.toUnicode() for r in f["name"].names if r.langID==1033 and r.nameID in (0,7,8,9,13,14)}

with TTFont(up/"SourceHanSerifTC-VF.ttf") as src:
    reference,uv=mappings(src)
    legal_ref=legal(src)
    total=src["maxp"].numGlyphs
audit=[]
for e in manifest["entries"]:
    for kind,path in [("full",out/"full"/e["full"]),("web",out/"site/fonts"/e["web"])]:
        with TTFont(path) as f:
            cmap,variations=mappings(f)
            assert legal(f)==legal_ref
            if kind=="full":
                assert cmap==reference and variations==uv and f["maxp"].numGlyphs==total
            else:
                assert set(cmap)==coverage
                expected={key for key in uv if key[0] in coverage and key[1] in coverage}
                assert set(variations)==expected
            for r in f["name"].names:
                if r.nameID in {1,3,4,6,16,25} or r.nameID>255:
                    assert "Source" not in r.toUnicode()
            assert f["name"].getDebugName(16)=="Fangxu Serif TC"
            assert f["name"].getName(16,3,1,0x404).toUnicode()=="方序宋體"
            if e["weight"]:
                assert not {"fvar","gvar","HVAR","avar"} & set(f.keys())
                assert f["OS/2"].usWeightClass==e["weight"]
            else:
                a,=f["fvar"].axes
                assert (a.axisTag,a.minValue,a.defaultValue,a.maxValue)==("wght",250,250,900)
                assert [i.coordinates["wght"] for i in f["fvar"].instances]==[250,300,400,500,600,700,900]
            assert {"hwid","vert","vrt2"} <= {r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}
            audit.append(dict(file=str(path.relative_to(out)),sha256=sha256(path.read_bytes()).hexdigest(),
                              bytes=path.stat().st_size,glyphs=f["maxp"].numGlyphs,cmap=len(cmap),uvs=len(variations)))
for p in [out/"full/OFL.txt",out/"site/OFL.txt"]:
    assert p.read_bytes()==(up/"LICENSE.txt").read_bytes()
(out/"fonts-audit.json").write_text(json.dumps(audit,indent=2)+"\n")
