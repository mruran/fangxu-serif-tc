'use strict';
const el = id => document.getElementById(id);
const entries = FONT_DATA.entries;
const staticFonts = entries.filter(e => e.weight);
const coverage = new Set(FONT_DATA.coverage);
const styles = document.createElement('style');
styles.textContent = entries.map(e => {
  const family = e.weight ? 'FangxuWebStatic' : 'FangxuWebVariable';
  return `@font-face{font-family:${family};src:url("preview/fonts/${e.web}") format("woff2");font-weight:${e.weight || '250 900'};font-display:block}`;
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
  const contents=typeset(el('editor').value);
  const missing=[...new Set(Array.from(contents.textContent).filter(c=>!coverage.has(c)))];
  const panes=[[el('vf'),'FangxuWebVariable',v],[el('st'),'FangxuWebStatic',s]];
  for(const [p,family,w] of panes) {
    p.style.fontFamily=family;p.style.fontWeight=w;
    p.setAttribute('aria-busy','true');p.replaceChildren(contents.cloneNode(true));
  }
  const status=el('status');status.className='status';
  if(missing.length) {
    status.classList.add('error');
    status.textContent='網站子集缺少 '+missing.slice(0,12).join(' ')+'。請換字或還原樣張；目前暫停兩欄比較。';
    return;
  }
  status.textContent='載入候選字型…';
  try {
    const loaded=await Promise.all(panes.map(([,family,w])=>document.fonts.load(w+' '+px+'px '+family,'方')));
    if(token!==revision)return;
    if(loaded.some(f=>!f.length || f.some(a=>a.status!=='loaded')))throw Error();
    panes.forEach(([p])=>p.setAttribute('aria-busy','false'));
    status.textContent=v===s?'兩欄同為 '+v+'；網站子集已載入。':'可變 '+v+'，靜態保持 '+s+'；此組字重不同。';
    if(WEB_RESULTS && v===s) {
      const row=WEB_RESULTS.rows.find(r=>r.weight===v && r.size===px && r.flow===el('direction').value);
      if(row && el('editor').value===FONT_DATA.sample)status.textContent+=' 原樣張同座標截圖有 '+row.pixelDelta.toLocaleString()+' 個像素不同。';
    }
  } catch {
    if(token===revision){status.classList.add('error');status.textContent='字型載入失敗，請重新整理，或下載離線試字頁。';}
  }
}
for(const id of ['direction','size'])el(id).addEventListener('change',render);
el('named').addEventListener('change',()=>{el('axis').value=el('named').value;render();});
el('axis').addEventListener('input',()=>{
  if(staticFonts.some(e=>e.weight===Number(el('axis').value)))el('named').value=el('axis').value;
  render();
});
el('editor').addEventListener('input',render);
el('reset').addEventListener('click',async()=>{
  el('editor').value=FONT_DATA.sample;await render();
  document.querySelectorAll('.tray').forEach(tray=>{tray.scrollLeft=0;tray.scrollTop=0;});
});
el('demo550').addEventListener('click',()=>{el('axis').value='550';render();});
function link(path,bytes) {
  const a=document.createElement('a');a.href=path;a.download='';a.textContent=bytes.toLocaleString()+' B';return a;
}
for(const e of entries) {
  const tr=el('files').insertRow();
  tr.insertCell().textContent=e.weight?e.weight+' '+e.style:'可變 250–900';
  tr.insertCell().append(link('preview/fonts/'+e.web,e.webBytes));
  const cell=tr.insertCell();
  const a=document.createElement('a');
  a.href='https://github.com/mruran/fangxu-serif-tc/releases/download/v0.1.0-rc.1/'+(!e.weight?'FangxuSerifTC-Variable-TTF.zip':e.weight===400?'FangxuSerifTC-Static-Regular-TTF.zip':'FangxuSerifTC-Static-7-Weights-TTF.zip');
  a.textContent=!e.weight?'可變版 ZIP':e.weight===400?'Regular ZIP':'七字重 ZIP';
  cell.append(a);
}
el('fullNote').textContent='七個靜態檔都由同一可變字型在對應字重產生。完整版請用 Release 下載。';
render();

if (WEB_RESULTS) {
  const box=el('comparison');
  const sizes=names=>names.reduce((total,n)=>total+entries.find(e=>e.web===n).webBytes,0);
  const requests=(names,vf)=>names.filter(n=>(n===entries[0].web)===vf);
  const scenarios=[['只看 Regular',WEB_RESULTS.regularRequests],['依次切換七種字重',WEB_RESULTS.allRequests]];
  const title=document.createElement('h3');title.textContent='瀏覽器實測';box.append(title);
  for(const [label,names] of scenarios){
    const groups=[true,false].map(vf=>{const n=requests(names,vf);return (vf?'可變':'靜態')+' '+n.length+' 次／'+sizes(n).toLocaleString()+' B'});
    const p=document.createElement('p');p.textContent=label+'：'+groups.join('；')+'。';box.append(p);
  }
  const p=document.createElement('p'), rows=WEB_RESULTS.rows;
  p.textContent='Chrome '+WEB_RESULTS.browser+' 冷快取字型請求，容量為檔案本體。'+rows.length+' 組同字重對照中，'+rows.filter(r=>r.geometryEqual).length+' 組文字位置、字寬與折行完全相同，'+rows.filter(r=>r.rubyEqual).length+' 組注音字級與方位相同，'+rows.filter(r=>r.pixelDelta>0).length+' 組有像素差異。電子紙真機仍待驗。';box.append(p);
}
