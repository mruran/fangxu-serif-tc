"""Convert the approved CFF2 interpolation to compatible quadratic TTF outlines."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import sys

import uharfbuzz as hb
from fontTools.pens.cu2quPen import Cu2QuMultiPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables._g_v_a_r import compileGlyph_

SOURCE_HASH='93097a94aaff070c4a343fba5258fdd02d612a1bd7012e4582c988937b4f8561'
KNOT=3441/16384
STYLES={250:'ExtraLight',300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold',900:'Heavy'}
VERSION='0.1.1'

def initialize(path):
    global masters, native, order
    font=TTFont(path);order=font.getGlyphOrder()
    native=[font.getGlyphSet(location={"wght":pos},normalized=True) for pos in (0,KNOT,1)]
    face=hb.Face(hb.Blob.from_file_path(str(path)))
    masters=[hb.Font(face) for _ in range(3)]
    for f,pos in zip(masters,[0,KNOT,1]):f.set_var_coords_normalized([pos])

def convert(chunk):
    result=[]
    for gid in chunk:
        draws=[]
        for master in masters:
            pen=RecordingPen();master.draw_glyph_with_pen(gid,pen);draws.append(pen.value)
        ops0=[op for op,_ in draws[0]]
        if any([op for op,_ in draw]!=ops0 for draw in draws[1:]):
            draws=[]
            for glyphs in native:
                pen=RecordingPen();glyphs[order[gid]].draw(pen);draws.append(pen.value)
        pens=[TTGlyphPen(None,outputImpliedClosingLine=True) for _ in masters]
        multi=Cu2QuMultiPen(pens,.6)
        for ops in zip(*draws,strict=True):
            op=ops[0][0]
            assert all(o==op for o,_ in ops),(gid,op)
            if op=='closePath':multi.closePath()
            else:getattr(multi,op)([p for _,p in ops])
        # Reverse winding by point indices. A collapsed closing segment at a
        # master must not change the number of points in that master.
        for p in pens:
            start=0
            for end in p.endPts:
                p.points[start+1:end+1]=p.points[start+1:end+1][::-1]
                p.types[start+1:end+1]=p.types[start+1:end+1][::-1]
                start=end+1
        glyphs=[p.glyph() for p in pens];base=glyphs[0]
        binary=base.compile(None)
        points=[list(g.coordinates) for g in glyphs]
        contours=base.numberOfContours
        bounds=(base.xMin,base.yMin,base.xMax,base.yMax) if contours else (0,0,0,0)
        for g,p,f in zip(glyphs,points,masters):
            assert g.endPtsOfContours==base.endPtsOfContours and g.flags==base.flags,gid
            vo=f.get_glyph_v_origin(gid)[1]
            p.extend([(0,0),(f.get_glyph_h_advance(gid),0),(0,vo),(0,vo+f.get_glyph_v_advance(gid))])
        variations=[]
        for pts,support in zip(points[1:],[(0,KNOT,1),(KNOT,1,1)]):
            delta=[(x-u,y-v) for (x,y),(u,v) in zip(pts,points[0])]
            if any(dx or dy for dx,dy in delta):variations.append(TupleVariation({'wght':support},delta))
        var=compileGlyph_(2,variations,len(points[0]),['wght'],{},optimizeSize=True)
        result.append((binary,var,len(points[0])-4,contours,bounds,points[0][-2][1]))
    return result

def raw(font,tag,data):
    table=DefaultTable(tag);table.data=data;font[tag]=table

def identity(font,weight):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fangxu'))
    from build import rename
    rename(font,weight,STYLES)
    for rec in font['name'].names:
        if rec.nameID==5:rec.string=('Version '+VERSION).encode(rec.getEncoding())
        if rec.nameID==3:rec.string=('Fangxu-'+VERSION+'-'+font['name'].getDebugName(6)).encode(rec.getEncoding())
    font['head'].fontRevision=.101

def main(source,out):
    assert sha256(source.read_bytes()).hexdigest()==SOURCE_HASH
    out.mkdir(exist_ok=True,parents=True)
    f=TTFont(source,recalcTimestamp=False,recalcBBoxes=False)
    store=f['CFF2'].cff.topDictIndex[0].VarStore.otVarStore
    assert [r.VarRegionAxis[0].PeakCoord for r in store.VarRegionList.Region]==[1,KNOT,1]
    order=f.getGlyphOrder();n=len(order)
    glyf=bytearray();variations=bytearray();loc=[0];vloc=[0];maxpoints=maxcontours=0
    bounds=[];extentH=[];extentV=[]
    with ProcessPoolExecutor(4,initializer=initialize,initargs=(source,)) as pool:
        for chunk in pool.map(convert,(range(i,min(i+256,n)) for i in range(0,n,256))):
            for data,var,points,contours,box,vo in chunk:
                name=order[len(loc)-1];glyf.extend(data);glyf.extend(bytes((-len(glyf))%2));loc.append(len(glyf))
                variations.extend(var);vloc.append(len(variations))
                x,y,X,Y=box;aw=f['hmtx'][name][0];ah=f['vmtx'][name][0]
                f['hmtx'][name]=(aw,x);f['vmtx'][name]=(ah,vo-Y)
                if contours:
                    bounds.append(box);extentH.append((x,aw-X,X));extentV.append((vo-Y,ah-vo+y,vo-y))
                maxpoints=max(maxpoints,points);maxcontours=max(maxcontours,contours)
            if (len(loc)-1)%8192==0:print('converted',len(loc)-1,flush=True)
    offsets=lambda values:struct.pack('>'+str(len(values))+'I',*values)
    start=20+4*(n+1)
    raw(f,'gvar',struct.pack('>HHHHIHHI',1,0,1,0,start,n,1,start)+offsets(vloc)+variations)
    raw(f,'glyf',bytes(glyf));raw(f,'loca',offsets(loc))
    del f['CFF2'];del f['VORG'];f.sfntVersion='\x00\x01\x00\x00'
    h=f['head'];h.indexToLocFormat=1;h.flags|=2
    h.xMin=min(b[0] for b in bounds);h.yMin=min(b[1] for b in bounds);h.xMax=max(b[2] for b in bounds);h.yMax=max(b[3] for b in bounds)
    for table,keys,values in [(f['hhea'],('minLeftSideBearing','minRightSideBearing','xMaxExtent'),extentH),(f['vhea'],('minTopSideBearing','minBottomSideBearing','yMaxExtent'),extentV)]:
        for key,col,func in zip(keys,zip(*values),(min,min,max)):setattr(table,key,func(col))
    raw(f,'maxp',struct.pack('>IH13H',0x10000,n,maxpoints,maxcontours,0,0,1,0,0,0,0,0,0,0,0))
    identity(f,None)
    vf=out/'FangxuSerifTC-VF.ttf';f.save(vf);f.close()
    for weight,style in STYLES.items():
        dest=out/('FangxuSerifTC-'+style+'.ttf');tmp=dest.with_suffix('.tmp')
        subprocess.run(['hb-subset',str(vf),'--keep-everything','--retain-gids',f'--variations=wght={weight}','-o',str(tmp)],check=True,timeout=600)
        with TTFont(tmp,recalcTimestamp=False,recalcBBoxes=False) as st:
            identity(st,weight);st.save(dest)
        tmp.unlink()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('source',type=Path);ap.add_argument('output',type=Path)
    args=ap.parse_args();main(args.source,args.output)
