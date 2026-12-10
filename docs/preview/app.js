'use strict';
const punctuationSample = '雨停了。街上的燈亮了。她說：「我們走吧。」\n第12頁，數字是 3.5%。';
const el = id => document.getElementById(id);
const entries = FONT_DATA.entries;
const staticFonts = entries.filter(e => e.weight);
const coverage = new Set(FONT_DATA.coverage);
const quickCoverage = new Set(FONT_DATA.quickCoverage);
const styles = document.createElement('style');
styles.textContent = entries.map(e => {
  const family = e.weight ? 'FangxuWebStatic' : 'FangxuWebVariable';
  const face = (name, file) => `@font-face{font-family:${name};src:url("preview/fonts/${file}") format("woff2");font-weight:${e.weight || '250 900'};font-display:swap}`;
  return face(family,e.web)+face(family+'Try',e.tryWeb);
}).join('\n');
document.head.append(styles);
let revision = 0;
for (const e of staticFonts) el('named').add(new Option(e.weight+' · '+e.style,e.weight));
el('named').value='400';
el('editor').value=FONT_DATA.sample;
function plain(parent, text) {
  for (const token of text.match(/[A-Za-z0-9]+|[ ]+|[^A-Za-z0-9 ]+/gu) || []) {
    if (!/^[A-Za-z0-9 ]/.test(token)) { parent.append(token); continue; }
    const span=document.createElement('span');
    span.className=/^\d{2}$/.test(token)?'half pair':'half';
    span.textContent=token;
    parent.append(span);
  }
}
function typeset(value) {
  const fragment=document.createDocumentFragment();
  for (const line of value.replace(/\r\n?/g,'\n').split('\n')) {
    const p=document.createElement('p');
    let from=0;
    for(const m of line.matchAll(/(\p{Script=Han})\{([ㄅ-ㄩ˙ˊˇˋ]{1,8})\}/gu)) {
      plain(p,line.slice(from,m.index));
      const ruby=document.createElement('ruby'),rt=document.createElement('rt');
      ruby.append(m[1]);rt.textContent=m[2];ruby.append(rt);p.append(ruby);
      from=m.index+m[0].length;
    }
    plain(p,line.slice(from));fragment.append(p);
  }
  return fragment;
}
async function render() {
  const token=++revision, v=Number(el('axis').value), s=Number(el('named').value);
  const px=Number(el('size').value);
  document.body.classList.toggle('vertical',el('direction').value==='vertical');
  document.body.style.setProperty('--px',px+'px');
  el('axisLabel').value=String(v);el('leftValue').textContent=v;el('rightValue').textContent=s;
  const value=el('editor').value;
  el('type-count').textContent=value.length+' / '+el('editor').maxLength;
  const contents=typeset(value);
  const missing=[...new Set(Array.from(contents.textContent).filter(c=>!coverage.has(c)))];
  const fallback=missing.length ? '未收錄字元可能使用系統字型：'+missing.slice(0,12).join(' ')+(missing.length>12?'…':'') : '';
  const custom = Array.from(contents.textContent).some(c => coverage.has(c) && !quickCoverage.has(c));
  const suffix = custom ? 'Try' : '';
  const panes=[[el('vf'),'FangxuWebVariable'+suffix,v],[el('st'),'FangxuWebStatic'+suffix,s]];
  for(const [p,family,w] of panes) {
    p.style.fontFamily=family+', serif';p.style.fontWeight=w;
    p.setAttribute('aria-busy','true');p.replaceChildren(contents.cloneNode(true));
  }
  const status=el('status');status.className='status';
  status.textContent='載入試字字型…';
  try {
    const loaded=await Promise.all(panes.map(([,family,w])=>document.fonts.load(w+' '+px+'px '+family,'方')));
    if(token!==revision)return;
    if(loaded.some(f=>!f.length || f.some(a=>a.status!=='loaded')))throw Error();
    panes.forEach(([p])=>p.setAttribute('aria-busy','false'));
    const comparison=v===s?'兩欄皆為 '+v:'可變 '+v+'，靜態 '+s;
    status.textContent=[value ? comparison : '輸入文字後即可試排', fallback].filter(Boolean).join('｜');
  } catch {
    if(token===revision){panes.forEach(([p])=>p.setAttribute('aria-busy','false'));status.classList.add('error');status.textContent='試字字型未載入，目前使用系統字型。'}
  }
}
for(const id of ['direction','size'])el(id).addEventListener('change',render);
el('named').addEventListener('change',()=>{el('axis').value=el('named').value;render();});
el('axis').addEventListener('input',()=>{
  if(staticFonts.some(e=>e.weight===Number(el('axis').value)))el('named').value=el('axis').value;
  render();
});
el('editor').addEventListener('input',render);
function useSample(text) {
  el('editor').value=text;render();el('editor').focus();
  document.querySelectorAll('.tray').forEach(tray=>{tray.scrollLeft=0;tray.scrollTop=0;});
}
el('punctuation').addEventListener('click',()=>useSample(punctuationSample));
el('reset').addEventListener('click',()=>useSample(FONT_DATA.sample));
el('demo550').addEventListener('click',()=>{el('axis').value='550';render();});
function link(path,bytes) {
  const a=document.createElement('a');a.href=path;a.download='';a.textContent=(bytes / 1_000_000).toFixed(2)+' MB';return a;
}
for(const e of entries) {
  const tr=el('files').insertRow();
  tr.insertCell().textContent=e.weight?e.weight+' '+e.style:'可變 250–900';
  tr.insertCell().append(link('preview/fonts/'+e.tryWeb,e.tryBytes));
  const cell=tr.insertCell();
  const a=document.createElement('a');
  a.href='https://github.com/mruran/fangxu-serif-tc/releases/download/v0.1.1/'+(!e.weight?'FangxuSerifTC-Variable-TTF.zip':e.weight===400?'FangxuSerifTC-Static-Regular-TTF.zip':'FangxuSerifTC-Static-7-Weights-TTF.zip');
  a.textContent=!e.weight?'可變版 ZIP（50.21 MB）':e.weight===400?'Regular ZIP（19.74 MB）':'七字重 ZIP（140.03 MB）';
  cell.append(a);
}
el('fullNote').textContent='七個靜態檔都由同一可變字型在對應字重產生。完整版請用 Release 下載。';
render();
