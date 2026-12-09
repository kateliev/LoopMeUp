// The panel of print.html: chooses the pages, puts them in order and measures them.
// DATA comes from tool/preflight.py: cards, strands, documents, problems, made, t (the words of the panel in the language).
// Every text of the panel is T(…) with the Bulgarian text in quotes: tool/i18n.py finds them for the catalog. {0} {1} are filled in.
const T = (s, ...a) => (DATA.t[s] || s).replace(/\{(\d)\}/g, (m, k) => a[k]);
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const doc = $('#doc'), all = [...doc.children];
const pagesOf = (of, kind) => all.filter(p => p.dataset.of === of && p.dataset.kind === kind);
const box = (name, value, text, on = true, type = 'checkbox') =>
  `<label><input type="${type}" name="${name}" value="${value}"${on ? ' checked' : ''}>${text}</label>`;
const strands = [...new Set(DATA.cards.map(i => i.slice(0, 2)))];

$('#panel').innerHTML = `
  <div><h1>${T('За печат')}</h1><p>${T('Събрано на {0}. Промениш ли карта, пусни инструмента пак.', DATA.made)}</p></div>
  <div><h2>${T('Какво')}</h2><div class="row">
    ${DATA.documents.map(([f, t]) => box('document', f, t)).join('')}
    ${box('kind', 'card', T('Карти'))}${box('kind', 'guide', T('Гидове'))}${box('kind', 'story', T('Истории'))}</div></div>
  <div><h2>${T('Кои карти')}</h2>
    ${strands.map(s => `<div class="strand">${box('strand', s, DATA.strands[s] || s)}
      <div class="row">${DATA.cards.filter(i => i.slice(0, 2) === s).map(i => box('card', i, i)).join('')}</div></div>`).join('')}</div>
  <div><h2>${T('Подредба')}</h2><div class="row">
    ${box('order', 'card', T('Историята е след своята карта'), true, 'radio')}
    ${box('order', 'book', T('Историите са накрая, като книжка'), false, 'radio')}</div></div>
  <div><h2>${T('Хартия')}</h2><div class="row">
    ${box('sides', '2', T('Двустранно'), true, 'radio')}${box('sides', '1', T('Едностранно'), false, 'radio')}</div></div>
  <div><h2>${T('Проверка')}</h2><ul id="report"></ul></div>
  <div class="go"><button type="submit">${T('Печат')}</button><div><p id="count"></p>
    <p>${T('В прозореца за печат: A4, мащаб 100&nbsp;%, полета „По подразбиране“ или „Без“')}<span id="flip">${T(', обръщане по дългата страна')}</span>.</p></div></div>`;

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
      blank.dataset.note = T('празна страница: следващата започва на нов лист');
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
  $('#count').textContent = out.length ? T('Страници: {0} · листове: {1}', out.length, leaves) : T('Нищо не е избрано.');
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
    const name = { card: T('картата'), guide: T('гидът'), story: T('историята'), document: T('страницата') }[p.dataset.kind], r = p.getBoundingClientRect();
    if (!name) continue;
    const over = r.height / mm - 297;
    if (over > .5) bad.push([p.dataset.of, T('{0} е с {1} mm по-дълга от листа', name, Math.ceil(over))]);
    const wide = [...p.querySelectorAll('*')].some(e => !e.closest('svg') && e.getBoundingClientRect().right > r.right - 9 * mm);
    if (wide) bad.push([p.dataset.of, T('{0} излиза вдясно от полето', name)]);
  }
  return bad;
}

async function fonts() {
  const need = ['1000 20px "Sofia Sans"', '500 20px "Sofia Sans"', '800 20px "JetBrains Mono"', '20px "LoopMeUp Circuit"'];
  const got = await Promise.all(need.map(f => document.fonts.load(f, 'Жa─').catch(() => [])));
  return need.filter((f, i) => !got[i].length).map(f => ['', T('шрифтът {0} не се зареди. Провери интернета и отвори пак', f.match(/"(.*)"/)[1])]);
}

let fontProblems = null;
function report(pages) {
  if (!fontProblems) { $('#report').innerHTML = `<li>${T('Зареждам шрифтовете…')}</li>`; return; }
  const shown = new Set(pages.map(p => p.dataset.of));
  const bad = [...fontProblems, ...measure(pages), ...DATA.problems.filter(([of]) => shown.has(of) || !all.some(p => p.dataset.of === of))];
  $('#report').replaceChildren(...(bad.length ? bad : [['', T('Всичко е наред.')]]).map(([of, text]) => {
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
