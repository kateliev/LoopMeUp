// The panel of print.html: chooses the pages, puts them in order and measures them.
// DATA comes from tool/preflight.py: cards, strands, documents, problems, made.
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const doc = $('#doc'), all = [...doc.children];
const pagesOf = (of, kind) => all.filter(p => p.dataset.of === of && p.dataset.kind === kind);
const box = (name, value, text, on = true, type = 'checkbox') =>
  `<label><input type="${type}" name="${name}" value="${value}"${on ? ' checked' : ''}>${text}</label>`;
const strands = [...new Set(DATA.cards.map(i => i.slice(0, 2)))];

$('#panel').innerHTML = `
  <div><h1>За печат</h1><p>Събрано на ${DATA.made}. Промениш ли карта, пусни инструмента пак.</p></div>
  <div><h2>Какво</h2><div class="row">
    ${DATA.documents.map(([f, t]) => box('document', f, t)).join('')}
    ${box('kind', 'card', 'Карти')}${box('kind', 'guide', 'Гидове')}${box('kind', 'story', 'Истории')}</div></div>
  <div><h2>Кои карти</h2>
    ${strands.map(s => `<div class="strand">${box('strand', s, `${s} · ${DATA.strands[s] || ''}`)}
      <div class="row">${DATA.cards.filter(i => i.slice(0, 2) === s).map(i => box('card', i, i)).join('')}</div></div>`).join('')}</div>
  <div><h2>Подредба</h2><div class="row">
    ${box('order', 'card', 'Историята е след своята карта', true, 'radio')}
    ${box('order', 'book', 'Историите са накрая, като книжка', false, 'radio')}</div></div>
  <div><h2>Хартия</h2><div class="row">
    ${box('sides', '2', 'Двустранно', true, 'radio')}${box('sides', '1', 'Едностранно', false, 'radio')}</div></div>
  <div><h2>Проверка</h2><ul id="report"></ul></div>
  <div class="go"><button type="submit">Печат</button><div><p id="count"></p>
    <p>В прозореца за печат: A4, мащаб 100&nbsp;%, полета „По подразбиране“ или „Без“<span id="flip">, обръщане по дългата страна</span>.</p></div></div>`;

const values = name => $$(`#panel [name=${name}]:checked`).map(e => e.value);

// Units are groups of pages that belong together. On two-sided paper a unit of more pages starts on a new leaf.
function arrange() {
  const kinds = values('kind'), cards = values('card'), book = values('order')[0] === 'book', two = values('sides')[0] === '2';
  const get = (i, k) => kinds.includes(k) ? pagesOf(i, k) : [];
  const units = values('document').map(f => pagesOf(f, 'document'));
  for (const i of cards) {
    units.push(get(i, 'card'), get(i, 'guide'));
    if (!book) units.push(get(i, 'story'));
  }
  if (book) units.push(cards.flatMap(i => get(i, 'story')));
  const out = [];
  for (const unit of units) {
    if (two && unit.length > 1 && out.length % 2) {
      const blank = document.createElement('article');
      blank.className = 'sheet blank';
      out.push(blank);
    }
    out.push(...unit);
  }
  doc.replaceChildren(...out);
  const seen = new Set();
  for (const p of out) {          // links in the contents go to #EL1
    p.removeAttribute('id');
    if (p.dataset.of && !seen.has(p.dataset.of)) { seen.add(p.dataset.of); p.id = p.dataset.of; }
  }
  const leaves = two ? Math.ceil(out.length / 2) : out.length;
  $('#count').textContent = out.length ? `Страници: ${out.length} · листове: ${leaves}` : 'Нищо не е избрано.';
  $('#flip').hidden = !two;
  $('#panel button').disabled = !out.length;
  for (const s of strands) {
    const of = $$('#panel [name=card]').filter(e => e.value.startsWith(s));
    $(`#panel [name=strand][value=${s}]`).checked = of.every(e => e.checked);
  }
  report(out);
}

function measure(pages) {
  const ruler = document.createElement('div');
  ruler.style.cssText = 'position:absolute;width:100mm;height:100mm';
  document.body.append(ruler);
  const mm = ruler.getBoundingClientRect().height / 100;
  ruler.remove();
  const bad = [];
  for (const p of pages) {
    const name = { card: 'картата', guide: 'гидът', story: 'историята', document: 'страницата' }[p.dataset.kind], r = p.getBoundingClientRect();
    if (!name) continue;
    const over = r.height / mm - 297;
    if (over > .5) bad.push([p.dataset.of, `${name} е с ${Math.ceil(over)} mm по-дълга от листа`]);
    const wide = [...p.querySelectorAll('*')].some(e => !e.closest('svg') && e.getBoundingClientRect().right > r.right - 9 * mm);
    if (wide) bad.push([p.dataset.of, `${name} излиза вдясно от полето`]);
  }
  return bad;
}

async function fonts() {
  const need = ['1000 20px "Sofia Sans"', '500 20px "Sofia Sans"', '800 20px "JetBrains Mono"', '20px "LoopMeUp Circuit"'];
  const got = await Promise.all(need.map(f => document.fonts.load(f, 'Жa─').catch(() => [])));
  return need.filter((f, i) => !got[i].length).map(f => ['', `шрифтът ${f.match(/"(.*)"/)[1]} не се зареди. Провери интернета и отвори пак`]);
}

let fontProblems = null;
function report(pages) {
  if (!fontProblems) { $('#report').innerHTML = '<li>Зареждам шрифтовете…</li>'; return; }
  const shown = new Set(pages.map(p => p.dataset.of));
  const bad = [...fontProblems, ...measure(pages), ...DATA.problems.filter(([of]) => shown.has(of) || !all.some(p => p.dataset.of === of))];
  $('#report').replaceChildren(...(bad.length ? bad : [['', 'Всичко е наред.']]).map(([of, text]) => {
    const li = document.createElement('li');
    if (of) {
      const a = document.createElement(shown.has(of) ? 'a' : 'b');
      if (shown.has(of)) a.href = '#' + of;
      a.textContent = of;
      li.append(a, ': ');
    }
    li.append(text);
    return li;
  }));
}

$('#panel').addEventListener('change', e => {
  if (e.target.name === 'strand')
    $$('#panel [name=card]').filter(c => c.value.startsWith(e.target.value)).forEach(c => { c.checked = e.target.checked; });
  arrange();
});
$('#panel').addEventListener('submit', e => { e.preventDefault(); print(); });
$('#panel').reset();
arrange();
fonts().then(bad => document.fonts.ready.then(() => { fontProblems = bad; report([...doc.children]); }));
