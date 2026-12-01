"""Capture the local Regular A/B in a fresh output directory. Requires Playwright and Chrome."""
import argparse
from base64 import b64encode
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path, help="New evidence directory under the project")
out = parser.parse_args().output.resolve()
if not out.is_relative_to(ROOT):
    parser.error("output must be inside the project")
out.mkdir(parents=True, exist_ok=False)

# Measure advances along the writing direction and ruby positions on the actual text.
measure = """el => {
  const css = getComputedStyle(el), size = parseFloat(css.fontSize);
  const vertical = css.writingMode === 'vertical-rl';
  const rects = node => Array.from(node.data, (_, i) => {
    const r = new Range(); r.setStart(node,i); r.setEnd(node,i+1);
    return r.getBoundingClientRect();
  });
  const advance = b => vertical ? b.height : b.width;
  const cjk = rects(el.children[1].firstChild).map(advance);
  const latin = [...el.querySelectorAll('.latin-token')].flatMap(s => rects(s.firstChild).map(advance));
  const pair = advance(el.querySelector('.pair').getBoundingClientRect());
  const ruby = [...el.querySelectorAll('ruby')].map(r => {
    const rt = r.querySelector('rt'), a = rt.getBoundingClientRect(), b = rects(r.firstChild)[0];
    return {text:rt.textContent,size:parseFloat(getComputedStyle(rt).fontSize),
      onExpectedSide:vertical ? a.x+a.width/2>b.x+b.width/2 : a.y+a.height/2<b.y+b.height/2,
      boxGap:vertical ? a.left-b.right : b.top-a.bottom};
  });
  return {size,vertical,cjk,latin,pair,ruby,axis:css.fontVariationSettings,
    weight:css.fontWeight,text:el.textContent};
}"""

handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width":1120,"height":1200}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{server.server_port}/specimens/?regular")
        page.evaluate("document.fonts.ready")
        cdp = page.context.new_cdp_session(page)
        cdp.send("DOM.enable")
        cdp.send("CSS.enable")
        doc = cdp.send("DOM.getDocument")["root"]["nodeId"]
        result = {"browser":browser.version, "cards":[], "viewport":[1120,1200], "dpr":1}
        for i, card in enumerate(page.locator(".card").all()):
            reading = card.locator(".reading")
            data = reading.evaluate(measure)
            vf = "regular-vf" in reading.get_attribute("class").split()
            data["format"] = "VF" if vf else "static"
            size = data["size"]
            assert data["weight"] == "400" and data["axis"] == ('"wght" 400' if vf else "normal")
            assert all(abs(w-size)<.1 for w in data["cjk"])
            assert all(abs(w-size/2)<.1 for w in data["latin"]), data
            assert abs(data["pair"]-size)<.1
            assert len(data["ruby"]) == 5
            assert all(abs(r["size"]-.65*size)<.1 and r["onExpectedSide"] for r in data["ruby"]), data
            # Include nested Latin and ruby nodes; paragraph-only CDP counts omit descendants.
            handle = reading.evaluate("(e,id)=>{e.id=id;return e.id}", f"proof-{i}")
            nodes = cdp.send("DOM.querySelectorAll", {"nodeId":doc,"selector":f"#{handle} p, #{handle} p *"})["nodeIds"]
            fonts = set()
            for node in nodes:
                for f in cdp.send("CSS.getPlatformFontsForNode", {"nodeId":node})["fonts"]:
                    assert f["isCustomFont"]
                    fonts.add(f["postScriptName"])
            assert fonts == ({"SourceHanSerifTCVF-Regular"} if vf else {"SourceHanSerifTC-Regular"}), fonts
            data["painted"] = sorted(fonts)
            result["cards"].append(data)
        assert len(result["cards"]) == 8
        assert len({c["text"] for c in result["cards"]}) == 1
        page.screenshot(path=out/"regular.png", full_page=True)
        assert {(c["format"],c["vertical"],c["size"]) for c in result["cards"]} == {
            (fmt,v,px) for fmt in ["static","VF"] for v in [False,True] for px in [12,16]
        }
        # Rasterize both readings at one origin so subpixel position and headings cannot bias the comparison.
        result["sameOrigin"] = []
        for i in range(0,8,2):
            samples = []
            for j in [i,i+1,i]:
                reading = page.locator(".card .reading").nth(j)
                reading.evaluate("""el => {
                  const card = el.closest('.card').cloneNode(true);
                  card.removeAttribute('id');
                  card.querySelector('h2').remove();
                  card.classList.add('comparison');
                  card.style.cssText = 'position:fixed;left:0;top:0;width:549px;z-index:99';
                  card.style.setProperty('--size', getComputedStyle(el).fontSize);
                  document.body.append(card);
                }""")
                overlay = page.locator(".comparison")
                png = overlay.screenshot()
                overlay.evaluate("el=>el.remove()")
                if len(samples) < 2:
                    data = result["cards"][j]
                    flow = "vertical" if data["vertical"] else "horizontal"
                    (out/f'{flow}-{data["size"]}-{data["format"]}.png').write_bytes(png)
                samples.append(b64encode(png).decode("ascii"))
            changed = page.evaluate("""async images => {
              const pixels = await Promise.all(images.map(async src => {
                const img = new Image(); img.src = 'data:image/png;base64,'+src; await img.decode();
                const canvas = document.createElement('canvas');
                canvas.width = img.width; canvas.height = img.height;
                const ctx = canvas.getContext('2d'); ctx.drawImage(img,0,0);
                return ctx.getImageData(0,0,img.width,img.height).data;
              }));
              return pixels.slice(1).map(p => {
                if(p.length !== pixels[0].length) throw Error('unequal crop dimensions');
                let changed=0;
                for(let n=0;n<p.length;n+=4) if(p[n] !== pixels[0][n]) changed++;
                return changed;
              });
            }""", samples)
            assert changed[1] == 0
            result["sameOrigin"].append({"direction":flow,"size":data["size"],"redChannelDifferences":changed})
        # A cropped run at identical screen coordinates isolates axis response from reflow.
        probe = page.locator(".regular-vf").last.locator("p").last
        axis_hashes = {}
        for wght in [250,400,900]:
            probe.evaluate("(e,w)=>e.style.fontVariationSettings='\u0022wght\u0022 '+w", wght)
            axis_hashes[wght] = sha256(probe.screenshot(path=out/f"axis-{wght}.png")).hexdigest()
        assert len(set(axis_hashes.values())) == 3
        result["axisProbe"] = axis_hashes
        probe.evaluate("e=>e.style.removeProperty('font-variation-settings')")
        page.set_viewport_size({"width":390,"height":844})
        result["narrow"] = page.evaluate("""() => [document.documentElement,...document.querySelectorAll('.card')]
          .map(el => [el.clientWidth,el.scrollWidth])""")
        assert all(a == b for a,b in result["narrow"])
        (out/"metrics.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
        browser.close()
    finally:
        server.shutdown()
