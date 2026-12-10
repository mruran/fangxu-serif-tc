const byId = id => document.getElementById(id);
const page = byId('page');
const dialog = document.querySelector('dialog');
const glyphs = byId('glyphs');
const modes = {
  static: ['Reference', 'Static', '思源宋體 TC', '方序宋體 靜態版'],
  variable: ['ReferenceVF', 'Variable', '思源宋體 TC 可變版', '方序宋體 可變版'],
  formats: ['Variable', 'Static', '方序宋體 可變版', '方序宋體 靜態版']
};
const controls = {mode: byId('flow'), size: byId('size'), weight: byId('weight'), compare: byId('compare')};
const url = new URL(location.href);
for (const [key, control] of Object.entries(controls)) {
  const value = url.searchParams.get(key);
  if ([...control.options].some(option => option.value === value)) control.value = value;
}

let sequence = 0;
async function render() {
  const run = ++sequence;
  const [left, right, ...labels] = modes[controls.compare.value];
  page.className = controls.mode.value;
  page.style.setProperty('--px', controls.size.value + 'px');
  page.style.setProperty('--w', controls.weight.value);
  page.style.setProperty('--left', left);
  page.style.setProperty('--right', right);
  document.querySelectorAll('.head strong').forEach((node, i) => node.textContent = labels[i]);
  byId('status').textContent = '載入字型中…';
  try {
    const loaded = await Promise.all([left, right].map(face =>
      document.fonts.load(controls.weight.value + ' 16px ' + face, '天地')));
    if (run === sequence) byId('status').textContent = loaded.every(list => list.length) ? '' : '字型載入失敗';
  } catch {
    if (run === sequence) byId('status').textContent = '字型載入失敗';
  }
}
document.querySelector('nav').onchange = () => {
  for (const [key, control] of Object.entries(controls)) url.searchParams.set(key, control.value);
  history.replaceState(null, '', url);
  render();
};

function updateDetail() {
  const overlay = byId('view').value === 'overlay';
  glyphs.classList.toggle('overlay', overlay);
  const [, , left, right] = modes[dialog.dataset.compare];
  byId('legend').textContent = overlay ? '藍色為' + left + '，紅色為' + right + '，重合處呈深色。' : '左為' + left + '，右為' + right + '。';
}
byId('view').onchange = updateDetail;
for (const paragraph of document.querySelectorAll('.cell p')) {
  const letters = [...paragraph.textContent].map((char, i) => {
    const node = document.createElement('span');
    node.textContent = char;
    node.tabIndex = i === 0 ? 0 : -1;
    node.setAttribute('role', 'button');
    node.setAttribute('aria-haspopup', 'dialog');
    return node;
  });
  paragraph.replaceChildren(...letters);
}
const corpus = byId('text');
page.addEventListener('click', event => {
  const node = event.target.closest('#five-edits button, .cell span');
  if (!node) return;
  const mode = node.closest('#five-edits') && controls.compare.value === 'formats' ? 'static' : controls.compare.value;
  const [left, right] = modes[mode];
  dialog.dataset.compare = mode;
  dialog.style.setProperty('--left', left);
  dialog.style.setProperty('--right', right);
  node.focus({preventScroll:true});
  byId('detail-title').textContent = node.textContent + ' · 字重 ' + controls.weight.value;
  for (const span of glyphs.children) span.textContent = node.textContent;
  updateDetail();
  dialog.showModal();
});
corpus.onkeydown = event => {
  const node = event.target.closest('.cell span');
  if (!node) return;
  if (['Enter', ' '].includes(event.key)) {
    event.preventDefault();
    node.click();
  } else if (event.key.startsWith('Arrow')) {
    event.preventDefault();
    const next = ['ArrowRight','ArrowDown'].includes(event.key) ? node.nextElementSibling : node.previousElementSibling;
    if (next) {
      node.parentNode.querySelector('[tabindex="0"]').tabIndex = -1;
      next.tabIndex = 0;
      next.focus();
    }
  }
};
render();
