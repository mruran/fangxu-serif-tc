"""Render and verify the local specimen in a fresh Chrome session."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

trial = len(sys.argv) > 1 and sys.argv[1] == "ruby"
punct = sys.argv[1:] == ["punct"]
stem = "punctuation-trial" if punct else "ruby-trial" if trial else "specimen"
root = Path(__file__).resolve().parent.parent
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1120, "height": 1200})
    page.goto("http://127.0.0.1:18456/specimens/" + ("?punct" if punct else "?ruby" if trial else ""))
    page.evaluate("document.fonts.ready")
    data = page.evaluate("""() => {
      const box=e=>{const b=e.getBoundingClientRect();return [b.width,b.height,b.x,b.y];};
      return {
        font:[...document.fonts].filter(f=>f.family==="ProofSerif").map(f=>f.status),
        metrics:[...document.querySelector('.metrics').children].map(e=>({size:parseInt(getComputedStyle(e).fontSize),mode:e.classList[1],glyphs:Object.fromEntries([...e.children].map(a=>[a.textContent,box(a)[0]]))})),
        cards:[...document.querySelectorAll('.card')].map(e=>{
          const a=e.querySelector('.reading');
          const size=parseInt(getComputedStyle(a).fontSize);
          const writingMode=getComputedStyle(a).writingMode;
          const pair=box(a.querySelector('.pair'));
          const ruby=a.querySelector('ruby'), rt=ruby.querySelector('rt');
          const range=document.createRange();range.selectNode(ruby.firstChild);
          const rb=range.getBoundingClientRect(), ar=rt.getBoundingClientRect();
          return {size,writingMode,mode:a.classList[1],pair,rubySide:writingMode==='vertical-rl'?(ar.x+ar.width/2>rb.x+rb.width/2?'right':'other'):(ar.y+ar.height/2<rb.y+rb.height/2?'above':'other'),rubySize:parseFloat(getComputedStyle(rt).fontSize),rubyPosition:getComputedStyle(ruby).rubyPosition};
        }),
      };
    }""")
    assert data["font"] == ["loaded"], data
    assert len(data["cards"]) == 8
    cdp = page.context.new_cdp_session(page)
    cdp.send("DOM.enable")
    cdp.send("CSS.enable")
    node = cdp.send("DOM.getDocument")["root"]["nodeId"]
    nodes = cdp.send("DOM.querySelectorAll", {"nodeId": node, "selector": ".reading p"})["nodeIds"]
    assert len(nodes) == 32
    fonts = {}
    for n in nodes:
        painted = cdp.send("CSS.getPlatformFontsForNode", {"nodeId": n})["fonts"]
        assert painted
        for f in painted:
            key = f["postScriptName"]
            fonts[key] = fonts.get(key, 0) + f["glyphCount"]
            assert f["isCustomFont"] and key == "SourceHanSerifTC-Regular", f
    for m in data["metrics"]:
        for c in "雨口讀，。":
            assert abs(m["glyphs"][c] - m["size"]) < .1, m
        if m["mode"] == "gridfit":
            for c in "12AIM":
                assert abs(m["glyphs"][c] - m["size"] / 2) < .1, m
    for card in data["cards"]:
        assert card["rubySide"] == ("right" if card["writingMode"] == "vertical-rl" else "above"), card
        if card["writingMode"] == "vertical-rl":
            assert abs(card["pair"][1] - card["size"]) < .1, card
    if trial:
        for card in data["cards"]:
            assert abs(card["rubySize"] - card["size"] * (.65 if card["mode"] == "ruby-large" else .55)) < .1, card
    if punct:
        data["punctuation"] = page.locator(".card .reading").evaluate_all("""cards => cards.map(card => {
          const node = card.querySelectorAll('p')[1].firstChild;
          const vertical = getComputedStyle(card).writingMode === 'vertical-rl';
          const marks = Array.from(node.data, (ch, i) => {
            const range = new Range();
            range.setStart(node, i);
            range.setEnd(node, i + 1);
            const box = range.getBoundingClientRect();
            return [ch, vertical ? box.height : box.width];
          });
          return marks.filter(([ch]) => '「：『？』」（）《》〈〉。，；！、…'.includes(ch));
        })""")
        for card, marks in zip(data["cards"], data["punctuation"]):
            widths = [width for _, width in marks]
            if card["mode"] == "punct-full":
                assert all(abs(w - card["size"]) < .1 for w in widths), marks
            else:
                assert min(widths) < card["size"], marks
    (root / ("build/punctuation-check.json" if punct else "build/ruby-check.json" if trial else "build/layout-check.json")).write_text(
        json.dumps(dict(browser=browser.version, fonts=fonts, **data), ensure_ascii=False, indent=2) + "\n"
    )
    page.screenshot(path=root / "build" / (stem + ".png"), full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    mobile = page.evaluate("({page:document.documentElement.scrollWidth, viewport:innerWidth, cards:[...document.querySelectorAll('.vertical')].map(e=>[e.clientWidth,e.scrollWidth])})")
    assert mobile["page"] == mobile["viewport"], mobile
    print(json.dumps(mobile))
    browser.close()
