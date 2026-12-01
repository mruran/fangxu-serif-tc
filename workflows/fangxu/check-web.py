"""Exercise the shipped demo, capture identical-origin renders and cold font requests."""
from base64 import b64encode
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread
from playwright.sync_api import sync_playwright

out=Path(sys.argv[1]).resolve()
ev=out/"evidence";ev.mkdir(exist_ok=True)
manifest=json.loads((out/"manifest.json").read_text())
weights=[e["weight"] for e in manifest["entries"] if e["weight"]]
measure="""el=>{
 const base=el.getBoundingClientRect(),vert=getComputedStyle(el).writingMode==='vertical-rl';
 const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT), positions=[];
 for(let n=walker.nextNode();n;n=walker.nextNode())for(let i=0;i<n.length;i++){
   const r=new Range();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();
   positions.push([n.data[i],b.x-base.x,b.y-base.y,b.width,b.height]);
 }
 const n=el.children[1].firstChild,dims=Array.from(n.data,(_,i)=>{
   const r=new Range();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();return vert?b.height:b.width;
 });
 const run=el.querySelector('.pair'),r=run.getBoundingClientRect();
 const ruby=[...el.querySelectorAll('rt')].map(rt=>{
  const a=rt.getBoundingClientRect();const range=new Range();range.selectNodeContents(rt.parentNode.firstChild);
  const b=range.getBoundingClientRect();return [parseFloat(getComputedStyle(rt).fontSize),vert?a.x+a.width/2>b.x+b.width/2:a.y+a.height/2<b.y+b.height/2];
 });
 return {positions, cjk:dims, latin:[...el.querySelectorAll('.half:not(.pair)')].filter(x=>/^\\w+$/.test(x.textContent)).map(x=>{const b=x.getBoundingClientRect();return (vert?b.height:b.width)/x.textContent.length}), pair:vert?r.height:r.width,ruby};
}"""
diff="""async ([aa,bb])=>{
 const decode=async s=>{const im=new Image();im.src='data:image/png;base64,'+s;await im.decode();
 const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const ctx=c.getContext('2d');ctx.drawImage(im,0,0);return [c.width,c.height,ctx.getImageData(0,0,c.width,c.height).data]};
 const [a,b]=await Promise.all([decode(aa),decode(bb)]);
 if(a[0]!==b[0]||a[1]!==b[1])throw Error('unequal crop dimensions');
 let d=0;for(let i=0;i<a[2].length;i+=4)if(a[2][i]!==b[2][i]||a[2][i+1]!==b[2][i+1]||a[2][i+2]!==b[2][i+2])d++;
 return d;
}"""
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

with ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(out))) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(channel="chrome")
    p=browser.new_page(viewport={"width":1200,"height":900},device_scale_factor=1)
    requests=[]
    p.on("response",lambda r:requests.append(r.url.split("/")[-1]) if r.url.endswith(".woff2") and r.ok else None)
    url=f"http://127.0.0.1:{server.server_port}/site/"
    p.goto(url)
    def ready():
        p.wait_for_selector('#vf[aria-busy="false"]')
    ready()
    regular=requests.copy()
    cdp=p.context.new_cdp_session(p);cdp.send("DOM.enable");cdp.send("CSS.enable")
    doc=cdp.send("DOM.getDocument")["root"]["nodeId"]
    def painted(id):
        nodes=cdp.send("DOM.querySelectorAll",{"nodeId":doc,"selector":f"#{id} p, #{id} p *"})["nodeIds"]
        faces=set()
        for node in nodes:
            for f in cdp.send("CSS.getPlatformFontsForNode",{"nodeId":node})["fonts"]:
                assert f["isCustomFont"], f
                faces.add(f["postScriptName"])
        assert len(faces)==1 and next(iter(faces)).startswith("FangxuSerifTC"),faces
        return faces.pop()
    rows=[]
    for w in weights:
        p.select_option('#named',str(w));ready()
        faces=[painted(k) for k in ["vf","st"]]
        for flow in ["horizontal","vertical"]:
            p.select_option("#direction",flow)
            for size in [12,16]:
                p.select_option("#size",str(size));ready()
                data=[p.locator("#"+k).evaluate(measure) for k in ["vf","st"]]
                for g in data:
                    assert max(abs(x-size) for x in g["cjk"])<.1
                    assert g["latin"] and max(abs(x-size/2) for x in g["latin"])<.1
                    assert abs(g["pair"]-size)<.1 and len(g["ruby"])==5
                    assert all(abs(r[0]-size*.65)<.1 and r[1] for r in g["ruby"])
                crops=[]
                for k in ["vf","st"]:
                    p.locator("#"+k).evaluate("""el=>{const t=el.parentNode.cloneNode(true);t.id='crop';
                    t.style.cssText='position:fixed;top:0;left:0;width:510px;background:#fffdf7;z-index:99';document.body.append(t)}""")
                    crops.append(b64encode(p.locator('#crop').screenshot()).decode())
                    p.locator('#crop').evaluate("e=>e.remove()")
                eq=data[0]["positions"]==data[1]["positions"]
                rows.append(dict(weight=w,flow=flow,size=size,faces=faces,geometryEqual=eq,
                                 rubyEqual=data[0]["ruby"]==data[1]["ruby"],pixelDelta=p.evaluate(diff,crops)))
    all_requests=requests.copy()
    assert sorted(regular)==sorted([e["web"] for e in manifest["entries"] if e["weight"] in (400,None)])
    assert sorted(all_requests)==sorted(e["web"] for e in manifest["entries"])
    p.select_option('#named','400');p.select_option('#direction','horizontal');ready()
    p.screenshot(path=ev/'desktop.png',full_page=True)
    p.locator('#axis').fill('550');ready()
    assert p.locator('#rightValue').inner_text()=='400' and p.locator('#leftValue').inner_text()=='550'
    p.set_viewport_size({"width":390,"height":844});p.select_option('#direction','vertical');ready()
    assert p.evaluate('document.documentElement.scrollWidth===innerWidth')
    for pane in ["vf","st"]:
        assert p.locator("#"+pane).evaluate("""el=>{
          const range=new Range();range.setStart(el.firstChild.firstChild,0);range.setEnd(el.firstChild.firstChild,1);
          const b=range.getBoundingClientRect(), tray=el.parentNode.getBoundingClientRect();
          return b.left>=tray.left && b.right<=tray.right;
        }""")
    p.screenshot(path=ev/'mobile.png',full_page=True)
    p.fill('#editor','雨'*300);ready()
    p.locator('.tray').evaluate_all("trays=>trays.forEach(t=>t.scrollLeft=-10000)")
    p.click('#reset');ready()
    assert p.locator('.tray').evaluate_all("trays=>trays.every(t=>t.scrollLeft===0)")
    p.fill('#editor','雨{ㄩˇ}，第12頁。');ready()
    assert p.locator('#vf ruby').count()==1 and p.locator('#st .pair').inner_text()=='12'
    p.fill('#editor','🧪');p.wait_for_selector('#status.error')
    assert not p.locator('#vf').is_visible()
    p.click('#reset');ready()
    bad=browser.new_page()
    bad.route('**/*Regular.woff2',lambda route:route.abort())
    bad.goto(url);bad.wait_for_selector('#status.error')
    assert not bad.locator('#st').is_visible()
    audit=dict(browser=browser.version,regularRequests=regular,allRequests=all_requests,rows=rows,missingInputBlocked=True,fontFailureBlocked=True)
    (ev/"web.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n")
    (out/"site/results.js").write_text("const WEB_RESULTS = "+json.dumps(audit,ensure_ascii=False)+";\n")
    # Refresh the final captures with the evidence panel populated on a clean build.
    p.set_viewport_size({"width":1200,"height":900});p.reload();ready()
    p.screenshot(path=ev/"desktop.png",full_page=True)
    p.set_viewport_size({"width":390,"height":844});p.select_option("#direction","vertical")
    p.click("#demo550");ready();p.screenshot(path=ev/"mobile.png",full_page=True)
    browser.close();server.shutdown()
