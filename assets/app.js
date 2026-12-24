/* AI 잘 쓰는 법: 만들기(카드), 원칙, 프롬프트, 도구·스킬, 매뉴얼 세 권
   2026-12-24 「AI 사용설명서」와 옛 「AI 잘 쓰는 법」을 하나로 합쳤다(석스님 결정).
   데이터: data/catalog.json, data/tools.json, data/prompts.json, data/manuals/<id>.json, guide/guide.json, guide/<책>/<장>.html
   (선택) 구글 시트 연동: assets/config.js 의 SHEET_API (Apps Script 웹앱 주소) */
(() => {
  'use strict';
  const CFG = window.AIM_CONFIG || {};
  const app = document.getElementById('app');
  const S = { catalog: null, tools: null, manuals: {}, extra: [], prompts: null, ch: {} };
  let G = null; // 원칙·체크리스트·공식 자료·매뉴얼 차례(guide/guide.json)

  // ---------- 작은 도구 ----------
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const store = {
    get(k, d) { try { const v = localStorage.getItem('aim:' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('aim:' + k, JSON.stringify(v)); } catch (e) { /* 저장 못 해도 화면은 동작 */ } },
  };
  // 본문 안의 간단한 표시: **굵게**, `코드`, [[버튼이름]], <kbd> 는 그대로 허용
  function rich(s) {
    let t = esc(s).replace(/&lt;(\/?)(b|code|br|i|u)&gt;/g, '<$1$2>');
    t = t.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
      .replace(/`([^`]+?)`/g, '<code>$1</code>')
      .replace(/\[\[(.+?)\]\]/g, '<span class="ui">$1</span>')
      .replace(/\{\{kbd:(.+?)\}\}/g, '<kbd>$1</kbd>')
      .replace(/\[([^\]]+?)\]\((https?:\/\/[^)\s]+|#[^)\s]*|media\/[\w.\/-]+)\)/g, (m, a, u) => `<a href="${u}"${u[0] === '#' ? '' : u.startsWith('media/') ? ' download' : ' target="_blank" rel="noopener"'}>${a}</a>`);
    return t;
  }
  function toast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg; t.hidden = false;
    clearTimeout(toast.tm); toast.tm = setTimeout(() => { t.hidden = true; }, 2200);
  }
  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); toast('복사했어요. 붙여 넣기(Ctrl+V) 하세요.'); return; } catch (e) { /* 아래 방법 */ }
    const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); toast('복사했어요. 붙여 넣기(Ctrl+V) 하세요.'); } catch (e) { toast('복사가 막혀 있어요. 직접 드래그해 복사하세요.'); }
    ta.remove();
  }
  async function getJSON(url) {
    const r = await fetch(url, { cache: 'no-cache' });
    if (!r.ok) throw new Error(url + ' ' + r.status);
    return r.json();
  }
  const plain = (t) => String(t || '').replace(/\*\*|\[\[|\]\]|\{\{kbd:|\}\}/g, '').replace(/[`]/g, '');
  const levelName = (n) => ['', '입문', '보통', '심화'][n] || '';
  const courseOf = (id) => S.catalog.courses.find((c) => c.id === id) || {};
  const cardOf = (id) => S.catalog.cards.find((c) => c.id === id);
  const toolOf = (id) => S.tools.find((t) => t.id === id);
  const doneSteps = (id) => store.get('done:' + id, []);
  const isCardDone = (c) => { const m = store.get('total:' + c.id, 0); return m > 0 && doneSteps(c.id).length >= m; };
  function usedIn(toolId) {
    return S.catalog.cards.filter((c) => (c.uses || []).includes(toolId) && c.status === 'ready');
  }

  // ---------- 네 탭이 함께 쓰는 틀: 왼쪽 갈래, 가운데 목록, 오른쪽 내용. 세로 길이는 모두 화면에 맞춘다 ----------
  const TABS = [['make', '만들기', '#/'], ['rules', '원칙', '#/rules'], ['prompts', '프롬프트', '#/prompts'], ['lib', '도구·스킬', '#/lib']];
  const DOCK = [['check', '체크리스트', '#/check'], ['safe', '안전하게 쓰는 법', '#/safe'], ['usage', 'AI 사용 매뉴얼', '#/usage'], ['sources', '공식 자료', '#/sources']];
  const wide = () => matchMedia('(min-width: 900px)').matches;
  const dev = () => { try { return localStorage.getItem('aiguide-dev') !== '0'; } catch (e) { return true; } };
  const devSet = (v) => { try { localStorage.setItem('aiguide-dev', v ? '1' : '0'); } catch (e) { /* 저장 못 해도 화면은 동작 */ } };
  function mark(tab) {
    document.querySelectorAll('.top-nav a').forEach((a) => { if (a.dataset.tab === tab) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  }
  const dock = (on) => `<nav class="dock" aria-label="바로 가기">${DOCK.map(([id, n, u]) => `<a href="${u}"${on === id ? ' aria-current="page"' : ''}>${n}</a>`).join('')}</nav>`;
  const rail = (rows, on, label) => `<nav class="rail" aria-label="${label}" style="--n:${rows.length}">${rows.map((r) => `<a href="${r.u}"${r.id === on ? ' aria-current="page"' : ''}><span>${esc(r.n)}</span>${r.c == null ? '' : `<b>${r.c}</b>`}</a>`).join('')}</nav>`;
  const title = (t) => { document.title = t ? `${t} | AI 잘 쓰는 법` : 'AI 잘 쓰는 법'; };
  function deck(tab, cls, html, on) {
    mark(tab); document.documentElement.classList.add('is-deck');
    app.innerHTML = `<main id="main" class="deck ${cls}">${html}</main>${dock(on)}`;
    window.scrollTo(0, 0);
  }

  // ---------- 만들기 ----------
  const PER = 8;
  function cardsOf(co) {
    const all = S.catalog.cards.filter((c) => c.course === co);
    const f = S.catalog.front || [];
    const rank = (c) => { const i = f.indexOf(c.id); return i < 0 ? 99 : i; };
    return all.map((c, i) => [c, i]).sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]).map((x) => x[0]);
  }
  function pick(c) {
    const tip = courseOf(c.course).tip || {};
    const cost = c.cost || '무료';
    return `<h2>${esc(c.title)}</h2><p class="sub">${esc([c.time, cost, c.tool].filter(Boolean).join(', '))}</p>
      <ol class="todo">${(c.steps || []).map((s, i) => `<li${doneSteps(c.id).includes(i) ? ' class="ok"' : ''}><i>${doneSteps(c.id).includes(i) ? '✓' : i + 1}</i><span>${rich(s)}</span></li>`).join('')}</ol>
      ${tip.t ? `<a class="note" href="#/${esc(tip.to)}"><b>${esc(tip.h)}</b>${esc(tip.t)}</a>` : ''}
      <a class="go" href="#/c/${esc(c.id)}">${doneSteps(c.id).length && !isCardDone(c) ? '이어서 하기' : '따라 하기'}</a>`;
  }
  function home(goto) {
    const courses = S.catalog.courses;
    let t = goto || store.get('tab', courses[0].id);
    if (!courses.find((c) => c.id === t)) t = courses[0].id;
    store.set('tab', t);
    const cards = cardsOf(t);
    // 아홉 장까지는 한 화면에. 그보다 많으면 여덟 장씩 넘긴다
    const per = cards.length <= 9 ? 9 : PER;
    const pages = Math.ceil(cards.length / per);
    const pg = Math.min(store.get('page:' + t, 0), pages - 1);
    const show = wide() ? cards.slice(pg * per, pg * per + per) : cards;
    let sel = show.find((c) => c.id === store.get('sel:' + t, '')) || show[0];
    title('');
    const rows = Math.ceil(show.length / 2);
    const cnt = pages > 1 && wide() ? `<span class="cnt">${cards.length}장 가운데 ${show.length}장</span><button class="link" data-page>${pg < pages - 1 ? '다음' : '처음'}</button>` : `<span class="cnt">${cards.length}장</span>`;
    deck('make', 'make', `${rail(courses.map((c) => ({ id: c.id, n: c.tab, c: S.catalog.cards.filter((x) => x.course === c.id).length, u: '#/k/' + c.id })), t, '갈래')}
      <section class="mid"><header class="mhead"><h1>오늘 무엇을 만들까요?</h1>${cnt}</header>
        <div class="tiles r${rows}${show.length % 2 ? ' odd' : ''}" style="--rows:${rows}">${show.map((c) => `<a class="tile${c === sel ? ' on' : ''}" href="#/c/${esc(c.id)}" data-id="${esc(c.id)}">${window.AIM_PIC(c.id)}
          <span class="tx"><b>${esc(c.name)}</b><span class="ln">${esc(c.line)}</span><i>${esc(c.time)}${c.videos ? `<em>녹화 ${c.videos}편</em>` : ''}${isCardDone(c) ? '<em class="ok">✓ 끝냄</em>' : ''}</i></span></a>`).join('')}</div></section>
      <aside class="side card-side" aria-live="polite">${pick(sel)}</aside>`);
    // 넓은 화면: 한 번 누르면 오른쪽에 순서가 나오고, 고른 카드를 다시 누르면 열린다. 좁은 화면은 바로 연다
    app.querySelectorAll('.tile').forEach((a) => a.addEventListener('click', (e) => {
      if (!wide() || a.classList.contains('on') || e.metaKey || e.ctrlKey) return;
      e.preventDefault(); sel = cardOf(a.dataset.id); store.set('sel:' + t, sel.id);
      app.querySelectorAll('.tile').forEach((x) => x.classList.toggle('on', x === a));
      app.querySelector('.card-side').innerHTML = pick(sel);
    }));
    const nx = app.querySelector('[data-page]');
    if (nx) nx.addEventListener('click', () => { store.set('page:' + t, pg < pages - 1 ? pg + 1 : 0); home(t); });
  }

  // 목록을 누르면 오른쪽 글이 그 자리로 가고, 글을 읽어 내려가면 목록 표시가 따라온다
  function follow(start) {
    const pane = app.querySelector('.read'); const list = app.querySelector('.list');
    if (!pane || !list) return;
    const rows = [...list.querySelectorAll('[data-k]')];
    const arts = rows.map((r) => pane.querySelector(`[data-art="${CSS.escape(r.dataset.k)}"]`));
    const on = (k, keep) => rows.forEach((r) => { const y = r.dataset.k === String(k); r.classList.toggle('on', y); if (y && keep) { const a = r.offsetTop - list.offsetTop; if (a < list.scrollTop || a + r.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = a - 60; } });
    let hold = 0;
    const jump = (k, smooth) => {
      const el = pane.querySelector(`[data-art="${CSS.escape(String(k))}"]`); if (!el) return;
      hold = Date.now() + (smooth ? 700 : 120); on(k, true);
      if (wide()) pane.scrollTo({ top: el.offsetTop - pane.offsetTop - 26, behavior: smooth ? 'smooth' : 'auto' });
      else el.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' });
    };
    rows.forEach((r) => r.addEventListener('click', (e) => { e.preventDefault(); history.replaceState(null, '', r.getAttribute('href')); jump(r.dataset.k, true); }));
    pane.addEventListener('scroll', () => {
      if (Date.now() < hold) return;
      const y = pane.scrollTop + pane.offsetTop + 90; let cur = 0;
      arts.forEach((a, i) => { if (a && a.offsetTop <= y) cur = i; });
      if (pane.scrollTop + pane.clientHeight >= pane.scrollHeight - 4) cur = rows.length - 1;
      if (rows[cur]) on(rows[cur].dataset.k, true);
    }, { passive: true });
    if (start != null && start !== '' && rows.length) {
      jump(start, false);
      settle(pane, () => jump(start, false));
    } else if (rows[0]) on(rows[0].dataset.k);
  }
  // 글자 맞춤과 글꼴이 늦게 들어와 자리가 밀리므로, 읽는 사람이 손대기 전까지 잠깐 자리를 다시 맞춘다
  function settle(root, fn) {
    let n = 0; const stop = () => { clearInterval(tm); ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach((e) => removeEventListener(e, stop, true)); };
    const tm = setInterval(() => { if (++n > 14 || !app.contains(root)) return stop(); fn(); }, 180);
    ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach((e) => addEventListener(e, stop, { capture: true, passive: true }));
  }
  const row = (u, k, t, s) => `<a class="row" href="${u}" data-k="${esc(k)}"><b>${t}</b>${s ? `<span>${s}</span>` : ''}</a>`;

  // ---------- 원칙 ----------
  const TODAY = ['Claude에서 채팅 프로젝트를 하나 만든다. 이름은 "2학년 생명과학 문항 제작"처럼 하는 일로 짓는다.',
    '고정 지침을 한 쪽만 쓴다. <a href="#/work/0">고정 지침 뼈대</a>를 붙여 넣고 괄호 안만 바꾼다.',
    '설정에서 개인정보 항목(모델 개선)을 직접 열어 본다. 켜져 있든 꺼져 있든 학생 자료는 넣지 않는다. 학교와 교육청의 생성형 AI 지침도 찾아 둔다.'];
  const secRail = () => [{ id: 'rules', n: '핵심 원칙', c: G.principles.reduce((a, g) => a + g.list.length, 0), u: '#/rules' }]
    .concat(G.sections.map((s) => ({ id: s.id, n: s.nav.replace('(개발자용)', ''), c: s.items.filter((i) => dev() || !i.dev).length, u: '#/' + s.id })));
  function rules() {
    title('핵심 원칙'); let n = 0;
    const box = (g, cls) => `<section class="rule ${cls}"><h2>${g.when}</h2><ol>${g.list.map((x) => `<li><i>${++n}</i><span>${x}</span></li>`).join('')}</ol></section>`;
    const p = G.principles;
    deck('rules', 'two', `${rail(secRail(), 'rules', '원칙 갈래')}
      <section class="full"><header class="mhead"><h1>AI는 우리가 준 것만 가지고 일한다</h1></header>
        <p class="lead">재료와 기준을 갖춰 주문하고, 매번 하는 설명은 한 번만 써서 고정하고, 결과는 AI 밖에서 확인한다.</p>
        <div class="rules">${box(p[0], 'a')}${box(p[1], 'b')}${box(p[2], 'c')}${box(p[3], 'd')}
          <section class="rule e"><h2>오늘 30분 안에 할 일</h2><ol>${TODAY.map((x, i) => `<li><i>${i + 1}</i><span>${x}</span></li>`).join('')}</ol></section></div></section>`);
  }
  function section(s, at) {
    title(s.title);
    const items = s.items.map((it, i) => ({ it, i })).filter((x) => dev() || !x.it.dev);
    const hasDev = s.items.some((i) => i.dev);
    deck('rules', 'three', `${rail(secRail(), s.id, '원칙 갈래')}
      <nav class="list" aria-label="${esc(s.nav)} 항목">${items.map(({ it, i }) => row(`#/${s.id}/${i}`, i, it.t, it.s)).join('')}
        ${hasDev ? `<label class="devt"><input type="checkbox" data-dev${dev() ? ' checked' : ''}> 개발자용 내용도 보기</label>` : ''}</nav>
      <article class="read guide"><h1>${s.title}</h1><p class="lead">${s.lead}</p>
        ${items.map(({ it, i }) => `<section data-art="${i}"><h2>${it.t}</h2><p class="ssum">${it.s}</p>${it.b}${it.p ? promptBlock(it.pl || '프롬프트', it.p) : ''}</section>`).join('')}</article>`, s.id === 'safe' ? 'safe' : '');
    guideBind(app); follow(at);
  }
  const promptBlock = (name, text) => `<div class="prompt"><div class="ph"><span>${esc(name)}</span><button class="copybtn" type="button" data-cp>복사</button></div><pre>${esc(text)}</pre></div>`;
  function guideBind(root) {
    root.querySelectorAll('.guide table').forEach((t) => { if (!t.parentElement.classList.contains('tw')) { const w = document.createElement('div'); w.className = 'tw'; t.replaceWith(w); w.appendChild(t); } });
    root.querySelectorAll('.guide a[href^="http"]').forEach((a) => { a.target = '_blank'; a.rel = 'noopener'; });
    // 글자 맞춤이 줄을 나눠도 원래 글 그대로 복사되도록 미리 담아 둔다
    root.querySelectorAll('[data-cp]').forEach((b) => { const x = b.closest('.prompt').querySelector('pre').textContent.replace(/\n$/, ''); b.addEventListener('click', () => copyText(x)); });
    root.querySelectorAll('[data-dev]').forEach((c) => c.addEventListener('change', () => { devSet(c.checked); route(); }));
  }

  // ---------- 프롬프트 ----------
  async function prompts(gid, at) {
    title('프롬프트');
    if (!S.prompts) { try { S.prompts = await getJSON('data/prompts.json'); } catch (e) { return fail(); } }
    const g = S.prompts.find((x) => x.id === gid) || S.prompts[0];
    const why = (i) => esc(i.w.replace(/^쓰는 때:\s*/, '').split(' · ')[0]);
    deck('prompts', 'three', `${rail(S.prompts.map((x) => ({ id: x.id, n: x.name, c: x.items.length, u: '#/prompts/' + x.id })), g.id, '프롬프트 갈래')}
      <nav class="list" aria-label="${esc(g.name)} 프롬프트">${g.items.map((i, k) => row(`#/prompts/${g.id}/${k}`, k, esc(i.t), why(i))).join('')}</nav>
      <article class="read guide"><h1>${esc(g.name)} 프롬프트</h1><p class="lead">빈칸(___)과 괄호 안만 바꿔 쓴다. 학생 이름과 성적은 넣지 않는다.</p>
        ${g.items.map((i, k) => `<section data-art="${k}"><h2>${esc(i.t)}</h2><p class="ssum">${esc(i.w)}${i.to ? ` <a href="#/${i.to}">설명 보기</a>` : ''}</p>${i.p.map((x, n) => promptBlock(i.no ? i.no + (i.p.length > 1 ? ` (${n + 1}/${i.p.length})` : '') : '프롬프트', x)).join('')}</section>`).join('')}</article>`);
    guideBind(app); follow(at);
  }

  // ---------- 체크리스트와 공식 자료 ----------
  function checks() {
    title('체크리스트');
    const get = (k) => { try { return localStorage.getItem(k) === '1'; } catch (e) { return false; } };
    const put = (k, v) => { try { localStorage.setItem(k, v ? '1' : '0'); } catch (e) { /* 저장 못 해도 화면은 동작 */ } };
    const total = G.checks.reduce((a, g) => a + g.items.length, 0);
    deck('', 'one', `<section class="full"><header class="mhead"><h1>체크리스트</h1><span class="cnt" id="ck"></span><button class="link" id="ckreset">모두 지우기</button></header>
      <p class="lead">혼자 쓰는 초안은 앞의 두 장이면 충분하다. 밖으로 나가거나 기록에 남는 일은 세 장을 모두 본다.</p>
      <div class="checks">${G.checks.map((g) => `<section class="rule"><h2>${g.title}</h2><div class="ck">${g.items.map((x, i) => `<label><input type="checkbox" data-ck="aiguide-${g.id}-${i}"${get(`aiguide-${g.id}-${i}`) ? ' checked' : ''}><span>${x}</span></label>`).join('')}</div></section>`).join('')}
        <section class="rule dont"><h2>하지 않을 일</h2><ol>${G.donts.map((x, i) => `<li><i>${i + 1}</i><span>${x}</span></li>`).join('')}</ol></section></div></section>`, 'check');
    const box = [...app.querySelectorAll('[data-ck]')];
    const n = () => { document.getElementById('ck').textContent = `${total}개 가운데 ${box.filter((b) => b.checked).length}개 확인`; };
    box.forEach((b) => b.addEventListener('change', () => { put(b.dataset.ck, b.checked); n(); })); n();
    document.getElementById('ckreset').onclick = () => { box.forEach((b) => { b.checked = false; put(b.dataset.ck, false); }); n(); };
  }
  function sources() {
    title('공식 자료');
    const li = (r) => `<li><a href="${esc(r[2])}" target="_blank" rel="noopener"><b>${esc(r[1])}</b></a><span>${esc(r[0])} · ${r[3]}</span></li>`;
    const o = G.official;
    deck('', 'one', `<section class="full"><header class="mhead"><h1>공식 자료</h1></header>
      <p class="lead">두 회사의 자료는 대부분 정식 논문이 아니라 공식 엔지니어링 글로 나와 있다. 날짜순으로 정리했다.</p>
      <div class="srcs"><section class="rule"><h2>Anthropic</h2><ul>${o.anthropic.map(li).join('')}</ul></section>
        <section class="rule"><h2>OpenAI</h2><ul>${o.openai.map(li).join('')}</ul></section>
        <section class="rule"><h2>논문과 이 앱의 근거</h2><ul>${o.papers.map(li).join('')}
          <li><a href="#/guide"><b>지침서 전문</b></a><span>글 8편과 연수 자료 1편을 사실 확인한 결과. 각 장 끝에 근거 주소가 있다.</span></li>
          <li><a href="#/usage/b"><b>AI 사용 매뉴얼의 사실 확인표</b></a><span>매뉴얼에 쓴 사실과 출처를 장별로 모았다.</span></li>
          <li><a href="#/manual/d"><b>오케스트레이션 매뉴얼의 사실 확인표</b></a><span>수치, 날짜, 요금제를 장 순서로 모았다.</span></li>
          <li><a href="#/about"><b>이 앱 쓰는 법과 출처</b></a><span>카드와 영상의 출처, 기록 지우기.</span></li></ul></section></div></section>`, 'sources');
  }

  // ---------- 매뉴얼 세 권 ----------
  const bookOf = (id) => G.books.find((b) => b.id === id);
  async function chap(b, k) {
    const key = b.id + '/' + k;
    if (!S.ch[key]) { const r = await fetch(`guide/${b.dir || b.id}/${k}.html`, { cache: 'no-cache' }); if (!r.ok) throw new Error(key); S.ch[key] = await r.text(); }
    return S.ch[key];
  }
  // '1. 질문하는 법 — 주문서 한 장을 일곱 단계로'를 이름과 설명으로 나눈다
  const name = (t) => t.split(' — ');
  function book(b) {
    title(name(b.title)[0]);
    const n = b.ch.length;
    deck('', 'three books', `${rail(G.books.map((x) => ({ id: x.id, n: x.nav, c: x.ch.length, u: '#/' + x.id })).concat({ id: 'about', n: '이 앱 쓰는 법', u: '#/about' }), b.id, '매뉴얼')}
      <section class="mid"><div class="tiles plain r8${n % 2 ? ' odd' : ''}" style="--rows:${Math.ceil(n / 2)}">${b.ch.map((c) => `<a class="tile" href="#/${b.id}/${c.k}"><span class="tx"><b>${esc(name(c.t)[0])}</b><span class="ln">${esc(name(c.t)[1] || c.s)}</span></span></a>`).join('')}</div></section>
      <aside class="side"><h2>${esc(name(b.title)[0])}</h2><div class="txt"><p>${b.lead}</p>${b.note ? `<p class="small">${b.note}</p>` : ''}</div>
        <a class="go" href="#/${b.id}/${b.ch[0].k}">처음부터 읽기</a></aside>`, 'usage');
  }
  const isDevHead = (t) => t.trim().startsWith('개발자용 심화') || t.trim().startsWith('Claude Code·개발자용 심화');
  async function chapter(b, k, at) {
    const i = b.ch.findIndex((c) => c.k === k); if (i < 0) return book(b);
    const c = b.ch[i]; let src;
    try { src = await chap(b, k); } catch (e) { return fail(); }
    const box = document.createElement('div'); box.innerHTML = src;
    const H = b.id === 'guide' ? 'H3' : 'H2';
    const heads = [...box.children].filter((e) => e.tagName === H);
    heads.forEach((h, j) => { h.id = 'm' + j; });
    const hasDev = heads.some((h) => isDevHead(h.textContent));
    if (!dev()) heads.forEach((h) => { if (!isDevHead(h.textContent)) return; let x = h.nextElementSibling; while (x && x.tagName !== H) { const y = x.nextElementSibling; x.remove(); x = y; } h.remove(); });
    box.querySelectorAll('pre').forEach((pre) => { const w = document.createElement('div'); w.innerHTML = promptBlock('복사해서 쓰기', pre.textContent); pre.replaceWith(w.firstChild); });
    const toc = [...box.children].filter((e) => e.tagName === H);
    const prev = b.ch[i - 1]; const next = b.ch[i + 1];
    mark(''); document.documentElement.classList.remove('is-deck'); title(name(c.t)[0]);
    app.innerHTML = `<main id="main" class="wrap manual book"><div class="mlayout"><aside class="toc" aria-label="이 장의 차례"><div class="toc-in">
      <a class="up" href="#/${b.id}">‹ ${esc(b.nav)}</a><div class="toc-steps">${toc.map((h) => `<a href="#/${b.id}/${k}/${h.id}" data-jump="${h.id}"><span>${esc(h.textContent)}</span></a>`).join('')}</div>
      ${hasDev ? `<label class="devt"><input type="checkbox" data-dev${dev() ? ' checked' : ''}> 개발자용 내용도 보기</label>` : ''}</div></aside>
      <div class="mcontent"><nav class="crumb"><a href="#/${b.id}">${esc(b.nav)}</a>›<span>${esc(name(c.t)[0])}</span></nav><h1 class="bt1">${esc(name(c.t)[0])}</h1>${name(c.t)[1] ? `<p class="lead">${esc(name(c.t)[1])}</p>` : ''}
        <div class="guide sheet">${box.innerHTML}</div>
        <div class="navrow">${prev ? `<a href="#/${b.id}/${prev.k}"><small>‹ 앞 장</small>${esc(name(prev.t)[0])}</a>` : ''}${next ? `<a class="nx" href="#/${b.id}/${next.k}"><small>다음 장 ›</small>${esc(name(next.t)[0])}</a>` : `<a class="nx" href="#/${b.id}"><small>끝 ›</small>차례로 돌아가기</a>`}</div>
      </div></div></main>${dock('usage')}`;
    guideBind(app); jumps();
    const el = at && document.getElementById(at); if (el) { const f = () => el.scrollIntoView({ behavior: 'auto', block: 'start' }); f(); settle(el, f); } else window.scrollTo(0, 0);
  }
  function jumps() {
    const links = [...app.querySelectorAll('.toc-steps a')];
    app.querySelectorAll('[data-jump]').forEach((a) => a.addEventListener('click', (e) => {
      e.preventDefault(); const el = document.getElementById(a.dataset.jump);
      if (el) { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); history.replaceState(null, '', a.getAttribute('href')); }
    }));
    if (!('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver((ents) => ents.forEach((en) => {
      if (en.isIntersecting) links.forEach((l) => { const y = l.dataset.jump === en.target.id; l.classList.toggle('cur', y); if (y) { const b = l.closest('.toc-in'); if (b && (l.offsetTop < b.scrollTop || l.offsetTop + 40 > b.scrollTop + b.clientHeight)) b.scrollTop = l.offsetTop - 80; } });
    }), { rootMargin: '-20% 0px -70% 0px' });
    links.forEach((l) => { const el = document.getElementById(l.dataset.jump); if (el) io.observe(el); });
  }
  const fail = () => { document.documentElement.classList.remove('is-deck'); app.innerHTML = '<main class="wrap"><p class="empty">불러오지 못했어요. 인터넷 연결을 보고 새로고침해 보세요.</p></main>'; };

  // ---------- 찾기 ----------
  const strip = (h) => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent.replace(/\s+/g, ' ').trim(); };
  let idx = null;
  async function buildIndex() {
    if (idx) return idx;
    if (!S.prompts) S.prompts = await getJSON('data/prompts.json');
    const a = [];
    S.catalog.cards.forEach((c) => a.push({ g: 'make', u: '#/c/' + c.id, w: courseOf(c.course).tab, t: c.title, s: c.result, x: [c.name, c.line, (c.tags || []).join(' '), (c.steps || []).join(' ')].join(' ') }));
    G.sections.forEach((s) => s.items.forEach((it, i) => a.push({ g: 'rules', u: `#/${s.id}/${i}`, w: s.nav, t: strip(it.t), s: strip(it.s), x: strip(it.b), dev: it.dev })));
    S.prompts.forEach((g) => g.items.forEach((it, i) => a.push({ g: 'prompts', u: `#/prompts/${g.id}/${i}`, w: g.name, t: it.t, s: it.p[0].replace(/\s+/g, ' ').slice(0, 160), x: (it.no || '') + ' ' + it.w + ' ' + it.p.join(' ') })));
    S.tools.concat(S.extra).forEach((t) => a.push({ g: 'lib', u: '#/lib/' + t.id, w: t.kind, t: t.name, s: plain(t.desc), x: [t.repo, t.make].join(' ') }));
    await Promise.all(G.books.flatMap((b) => b.ch.filter((c) => !(b.id === 'usage' && c.k === 'a')).map(async (c) => {
      const box = document.createElement('div'); box.innerHTML = await chap(b, c.k);
      const H = b.id === 'guide' ? 'H3' : 'H2'; let cur = { t: c.t, x: '', j: -1 }; const parts = [cur];
      [...box.children].forEach((n) => { if (n.tagName === H) parts.push(cur = { t: n.textContent, x: '', j: parts.length - 1 }); else cur.x += ' ' + n.textContent.replace(/\s+/g, ' '); });
      parts.forEach((p) => { if (p.x.trim() || p.j >= 0) a.push({ g: 'books', u: `#/${b.id}/${c.k}${p.j >= 0 ? '/m' + p.j : ''}`, w: `${b.nav} · ${name(c.t)[0]}`, t: p.t, s: '', x: p.x, dev: isDevHead(p.t) }); });
    })));
    idx = a; return a;
  }
  const KIND = [['all', '전체'], ['make', '만들기'], ['rules', '원칙'], ['prompts', '프롬프트'], ['lib', '도구·스킬'], ['books', '매뉴얼']];
  async function find(q, kind) {
    q = q.trim(); title('찾기'); kind = kind || 'all';
    if (!idx) deck('', 'two', '<section class="full"><p class="empty">찾는 중이에요…</p></section>');
    let all; try { all = await buildIndex(); } catch (e) { return fail(); }
    if (decodeURIComponent(location.hash.split('/')[2] || '') !== q) return;
    const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = all.filter((h) => (dev() || !h.dev) && terms.every((w) => (h.t + ' ' + h.s + ' ' + h.x).toLowerCase().includes(w)));
    const score = (h) => terms.filter((w) => h.t.toLowerCase().includes(w)).length * 2 + terms.filter((w) => h.s.toLowerCase().includes(w)).length;
    const mk = (s) => terms.reduce((r, w) => r.replace(new RegExp(esc(w).replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![^<]*>)', 'gi'), (m) => `<mark>${m}</mark>`), esc(s));
    const show = hits.filter((h) => kind === 'all' || h.g === kind).map((h, i) => [h, score(h), i]).sort((a, b) => b[1] - a[1] || a[2] - b[2]).map((x) => x[0]);
    const snip = (h) => { const w = terms.find((x) => h.x.toLowerCase().includes(x)); if (h.s && (!w || terms.some((x) => h.s.toLowerCase().includes(x)))) return h.s.slice(0, 120); const at = Math.max(0, h.x.toLowerCase().indexOf(w) - 36); return (at ? '… ' : '') + h.x.slice(at, at + 120).trim() + ' …'; };
    const enc = encodeURIComponent(q);
    deck('', 'two', `${rail(KIND.map(([id, n]) => ({ id, n, c: id === 'all' ? hits.length : hits.filter((h) => h.g === id).length, u: `#/find/${enc}/${id}` })), kind, '찾은 곳')}
      <section class="full"><header class="mhead"><h1>“${esc(q)}” 찾기</h1><span class="cnt">${show.length}개${show.length > 80 ? ' 가운데 80개' : ''}</span></header>
      ${show.length ? `<div class="hits">${show.slice(0, 80).map((h) => `<a href="${h.u}"><small>${esc(h.w)}</small><b>${mk(h.t)}</b><span>${mk(snip(h))}</span></a>`).join('')}</div>` : '<p class="empty">맞는 항목이 없어요. 낱말을 줄이거나 다른 말로 찾아보세요. 예: 기준, 예시, 가명</p>'}</section>`);
  }

  function footer() {
    return `<footer class="foot">${rich(S.catalog.footer || '')}<br>데이터 갱신 ${esc(S.catalog.updated || '')}</footer>`;
  }

  // ---------- 복사 블록 (빈칸 채우기) ----------
  // 본문 안의 {{이름|기본값}} 은 위쪽 입력칸으로 바뀌고, 복사할 때 입력값이 들어간다.
  function copyBlock(c, key) {
    const fields = [];
    const re = /\{\{([^|}]+)\|([^}]*)\}\}/g; let m;
    while ((m = re.exec(c.text))) if (!fields.find((f) => f.name === m[1])) fields.push({ name: m[1], def: m[2] });
    const id = 'cp-' + key;
    return `<div class="copy ${c.code ? 'code' : ''}" id="${id}">
      <div class="copy-head"><span class="cl">${esc(c.label || '요청문')}</span>${c.note ? `<span class="cn">${esc(c.note)}</span>` : ''}
        <button class="copybtn" data-copy="${id}">복사</button></div>
      ${fields.length ? `<div class="fills">${fields.map((f) => `<label>${esc(f.name)} <input data-field="${esc(f.name)}" value="${esc(store.get('fill:' + f.name, f.def))}"></label>`).join('')}</div>` : ''}
      <pre data-src="${esc(c.text)}"></pre></div>`;
  }
  function fillPre(box) {
    const pre = box.querySelector('pre');
    const src = pre.dataset.src;
    const vals = {};
    box.querySelectorAll('input[data-field]').forEach((i) => { vals[i.dataset.field] = i.value; });
    pre.innerHTML = esc(src).replace(/\{\{([^|}]+)\|([^}]*)\}\}/g, (mm, n, d) => `<mark>${esc(vals[n] != null ? vals[n] : d)}</mark>`);
    box._text = src.replace(/\{\{([^|}]+)\|([^}]*)\}\}/g, (mm, n, d) => (vals[n] != null ? vals[n] : d));
  }
  function wireCopies(root) {
    root.querySelectorAll('.copy').forEach((box) => {
      fillPre(box);
      box.querySelectorAll('input[data-field]').forEach((i) => i.addEventListener('input', () => {
        store.set('fill:' + i.dataset.field, i.value);
        root.querySelectorAll(`input[data-field="${CSS.escape(i.dataset.field)}"]`).forEach((o) => { if (o !== i) o.value = i.value; });
        root.querySelectorAll('.copy').forEach(fillPre);
      }));
    });
    root.querySelectorAll('[data-copy]').forEach((b) => b.addEventListener('click', () => {
      const box = document.getElementById(b.dataset.copy); copyText(box._text || '');
    }));
  }

  // ---------- 그림·영상 ----------
  function mediaHTML(md) {
    if (!md) return '';
    if (md.type === 'video') {
      return `<figure class="media"><video src="${esc(md.src)}" poster="${esc(md.src.replace(/\.mp4$/, '.jpg'))}" controls muted playsinline preload="none" loop></video>
        <figcaption><span class="rec">▶ 화면 녹화</span>${rich(md.caption || '')}</figcaption></figure>`;
    }
    return `<figure class="media fig"><img src="${esc(md.src)}" alt="${esc(md.alt || md.caption || '')}" loading="lazy">${md.caption ? `<figcaption>${rich(md.caption)}</figcaption>` : ''}</figure>`;
  }

  // ---------- 매뉴얼 ----------
  function stepHTML(s, i, cid, done, total) {
    const on = done.includes(i);
    const parts = [];
    if (s.why) parts.push(`<p class="why"><span class="why-lab">왜?</span>${rich(s.why)}</p>`);
    if (s.do && s.do.length) parts.push(`<div class="part"><div class="part-lab">할 일</div><ol class="do">${s.do.map((d) => `<li>${rich(d)}</li>`).join('')}</ol></div>`);
    if (s.copy && s.copy.length) parts.push(`<div class="part"><div class="part-lab">AI에게 붙여넣기</div>${s.copy.map((c, k) => copyBlock(c, `${cid}-${i}-${k}`)).join('')}</div>`);
    if (s.media) parts.push(`<div class="part">${mediaHTML(s.media)}</div>`);
    if (s.tip) parts.push(`<div class="tip ${esc(s.tip.kind || 'info')}">${rich(s.tip.text)}</div>`);
    if (s.see) parts.push(`<p class="see">${rich(s.see)}</p>`);
    return `<article class="step ${on ? 'done' : ''}" id="s${i + 1}" data-i="${i}">
      <header class="step-head"><span class="num">${on ? '✓' : i + 1}</span>
        <div class="step-ttl"><span class="step-of">단계 ${i + 1}${total ? ' / ' + total : ''}</span><h3>${rich(s.title)}</h3></div></header>
      <div class="step-body">${parts.join('')}</div>
      <footer class="step-foot"><button class="donebtn" data-step="${i}">${on ? '✓ 했어요' : '이 단계 했어요'}</button></footer>
    </article>`;
  }

  async function manual(id) {
    mark('make'); document.documentElement.classList.remove('is-deck');
    const c = cardOf(id);
    if (!c) { app.innerHTML = '<main class="wrap"><p class="empty">없는 카드예요. <a href="#/">처음으로</a></p></main>'; return; }
    let m = S.manuals[id];
    if (!m) {
      app.innerHTML = '<main class="wrap"><p class="empty">불러오는 중…</p></main>';
      try { m = S.manuals[id] = await getJSON(`data/manuals/${id}.json`); } catch (e) { app.innerHTML = '<main class="wrap"><p class="empty">매뉴얼을 불러오지 못했어요. 새로고침해 보세요.</p></main>'; return; }
    }
    title(c.title);
    const co = courseOf(c.course);
    const siblings = cardsOf(c.course).filter((x) => x.status === 'ready');
    const idx = siblings.findIndex((x) => x.id === id);
    const prev = siblings[idx - 1]; const next = siblings[idx + 1];
    const done = doneSteps(id);
    store.set('total:' + id, m.steps.length);
    const prepItems = (m.prep || []);
    const prepDone = store.get('prep:' + id, []);
    const toc = `<aside class="toc" aria-label="이 카드의 차례"><div class="toc-in">
      <a class="up" href="#/k/${esc(co.id)}">‹ ${esc(co.tab)}</a>
      <a href="#/c/${esc(id)}/top" data-jump="top">이걸 하면</a>
      ${prepItems.length ? `<a href="#/c/${esc(id)}/prep" data-jump="prep">준비물</a>` : ''}
      <div class="toc-steps">${m.steps.map((st, k) => `<a href="#/c/${esc(id)}/s${k + 1}" data-jump="s${k + 1}" class="${done.includes(k) ? 'ok' : ''}"><b>${done.includes(k) ? '✓' : k + 1}</b><span>${esc(plain(st.title))}</span></a>`).join('')}</div>
      ${m.better && m.better.length ? `<a href="#/c/${esc(id)}/better" data-jump="better">더 잘하기</a>` : ''}
      ${m.trouble && m.trouble.length ? `<a href="#/c/${esc(id)}/trouble" data-jump="trouble">막혔을 때</a>` : ''}
      <button class="navbtn toc-focus" data-focus>한 단계씩 보기</button></div></aside>`;
    app.innerHTML = `<main id="main" class="wrap manual"><div class="mlayout">${toc}<div class="mcontent" id="top">
      <nav class="crumb" aria-label="위치"><a href="#/">만들기</a>›<a href="#/k/${esc(co.id)}">${esc(co.tab)}</a>›<span>${esc(c.name)}</span></nav>
      <div class="page-head">
        <span class="no">${esc(co.title)} · ${esc(c.no || '')}</span>
        <h1>${esc(c.title)}</h1>
        <div class="meta"><span class="pill">⏱ ${esc(c.time)}</span><span class="pill">${levelName(c.level)}</span>
          <span class="pill ${c.cost && c.cost !== '무료' ? 'pay' : ''}">${esc(c.cost || '무료')}</span>
          ${c.tool ? `<span class="pill">${esc(c.tool)}</span>` : ''}
          ${c.checked ? `<span class="pill">확인 ${esc(c.checked)}</span>` : ''}</div>
      </div>
      <section class="result" aria-label="이걸 하면 얻는 것">
        <div class="rtext"><div class="lab">이걸 하면</div><p class="big">${rich(m.result.big)}</p>${m.result.sub ? `<p class="sub">${rich(m.result.sub)}</p>` : ''}</div>
        ${m.result.media ? `<div class="rmedia">${mediaHTML(m.result.media)}</div>` : ''}
      </section>
      ${m.intro ? `<div class="tip info">${rich(m.intro)}</div>` : ''}
      ${prepItems.length ? `<section class="block" id="prep"><h2>준비물 <span class="cnt">미리 체크하세요</span></h2><ul class="prep">
        ${prepItems.map((p, k) => { const t = p.tool ? toolOf(p.tool) : null; return `<li><input type="checkbox" data-prep="${k}" ${prepDone.includes(k) ? 'checked' : ''} aria-label="준비됨">
          <div><div class="pt">${rich(p.t)}${t ? `<span class="kind">${esc(t.kind)}</span>` : ''}</div>${p.d ? `<div class="pd">${rich(p.d)}${t ? ` · <a href="#/lib/${esc(t.id)}">도구 설명 보기</a>` : ''}</div>` : (t ? `<div class="pd"><a href="#/lib/${esc(t.id)}">도구 설명 보기</a></div>` : '')}</div></li>`; }).join('')}</ul></section>` : ''}
      <section class="block"><h2>따라하기 <span class="cnt">${m.steps.length}단계</span><button class="navbtn stepmode-btn" id="focusbtn">한 단계씩 보기</button></h2>
        <div class="steps">${m.steps.map((s, i) => stepHTML(s, i, id, done, m.steps.length)).join('')}</div></section>
      ${m.better && m.better.length ? `<section class="block" id="better"><h2>더 잘하기 <span class="cnt">보고 → 말하고 → 다시 확인</span></h2><div class="better">
        ${m.better.map((b, k) => `<div class="bt"><div class="sym">${rich(b.sym)}</div>${copyBlock({ label: '이렇게 요청', text: b.ask }, `${id}-b${k}`)}${b.chg ? `<p class="chg">${rich(b.chg)}</p>` : ''}</div>`).join('')}</div></section>` : ''}
      ${m.trouble && m.trouble.length ? `<section class="block" id="trouble"><h2>막혔을 때</h2>${m.trouble.map((t) => `<details class="faq"><summary>${rich(t.q)}</summary><div>${rich(t.a)}</div></details>`).join('')}</section>` : ''}
      ${m.caution && m.caution.length ? `<section class="block"><h2>주의</h2>${m.caution.map((t) => `<div class="tip warn">${rich(t)}</div>`).join('')}</section>` : ''}
      ${m.next ? `<div class="tip ok"><b>다음 한 걸음</b> ${rich(m.next)}</div>` : ''}
      ${m.source ? `<p class="src">출처·참고: ${rich(m.source)}</p>` : ''}
      ${CFG.SHEET_API ? `<div class="feedback" id="fb">이 카드 어땠어요? <button data-fb="good">따라 했어요</button><button data-fb="stuck">막혔어요</button></div>` : ''}
      <div class="navrow">${prev ? `<a href="#/c/${esc(prev.id)}"><small>‹ 이전 카드</small>${esc(prev.title)}</a>` : ''}${next ? `<a class="nx" href="#/c/${esc(next.id)}"><small>다음 카드 ›</small>${esc(next.title)}</a>` : `<a class="nx" href="#/"><small>갈래 끝 ›</small>카드 고르러 가기</a>`}</div>
      ${footer()}
    </div></div></main>`;
    wireCopies(app);
    app.querySelectorAll('[data-focus]').forEach((b) => b.addEventListener('click', () => openFocus(id, m, 0)));
    jumps();
    app.querySelectorAll('.donebtn').forEach((b) => b.addEventListener('click', () => toggleStep(id, +b.dataset.step)));
    app.querySelectorAll('[data-prep]').forEach((b) => b.addEventListener('change', () => {
      const cur = new Set(store.get('prep:' + id, [])); b.checked ? cur.add(+b.dataset.prep) : cur.delete(+b.dataset.prep); store.set('prep:' + id, [...cur]);
    }));
    document.getElementById('focusbtn').addEventListener('click', () => openFocus(id, m, 0));
    const fb = document.getElementById('fb');
    if (fb) fb.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => sendFeedback(id, b.dataset.fb, fb)));
    const jump = location.hash.split('/')[3]; if (jump && jump !== 'top') { const el = document.getElementById(jump); if (el) el.scrollIntoView(); } else window.scrollTo(0, 0);
  }

  function toggleStep(id, i) {
    const cur = new Set(doneSteps(id)); cur.has(i) ? cur.delete(i) : cur.add(i); store.set('done:' + id, [...cur]);
    const el = app.querySelector(`.step[data-i="${i}"]`);
    if (el) {
      const on = cur.has(i); el.classList.toggle('done', on);
      el.querySelector('.num').textContent = on ? '✓' : i + 1;
      el.querySelector('.donebtn').textContent = on ? '✓ 했어요' : '이 단계 했어요';
      const t = app.querySelector(`.toc-steps a[data-jump="s${i + 1}"]`);
      if (t) { t.classList.toggle('ok', on); t.querySelector('b').textContent = on ? '✓' : i + 1; }
    }
    const m = S.manuals[id];
    if (m && cur.size === m.steps.length) toast('이 카드를 끝냈어요! 다음 카드로 가 볼까요?');
  }

  // 한 단계씩 보기: 휴대폰에 띄워 놓고 PC로 작업할 때
  function openFocus(id, m, i) {
    let box = document.getElementById('focus');
    if (!box) { box = document.createElement('div'); box.id = 'focus'; box.className = 'focus'; document.body.appendChild(box); }
    const done = doneSteps(id);
    box.innerHTML = `<div class="focus-in">
      <div class="focus-bar"><span class="t">${esc(cardOf(id).title)} · ${i + 1}/${m.steps.length}</span>
        <span class="focus-dots">${m.steps.map((_, k) => `<i class="${k <= i ? 'on' : ''}"></i>`).join('')}</span>
        <button class="navbtn" id="fclose">닫기 ✕</button></div>
      <div class="steps">${stepHTML(m.steps[i], i, id, done, m.steps.length)}</div></div>
      <div class="focus-nav"><button id="fprev" ${i === 0 ? 'disabled' : ''}>‹ 이전</button><button class="pri" id="fnext">${i === m.steps.length - 1 ? '끝 ✓' : '다 했어요, 다음 ›'}</button></div>`;
    document.body.style.overflow = 'hidden';
    wireCopies(box);
    box.scrollTop = 0;
    const close = () => { box.remove(); document.body.style.overflow = ''; manual(id); };
    box.querySelector('#fclose').onclick = close;
    box.querySelector('.donebtn').onclick = () => { toggleStep(id, i); openFocus(id, m, i); };
    box.querySelector('#fprev').onclick = () => openFocus(id, m, Math.max(0, i - 1));
    box.querySelector('#fnext').onclick = () => {
      const cur = new Set(doneSteps(id)); cur.add(i); store.set('done:' + id, [...cur]);
      if (i === m.steps.length - 1) { close(); toast('끝까지 따라 했어요!'); } else openFocus(id, m, i + 1);
    };
    document.onkeydown = (e) => { if (!document.getElementById('focus')) { document.onkeydown = null; return; } if (e.key === 'Escape') close(); };
  }

  async function sendFeedback(id, kind, el) {
    let note = '';
    if (kind === 'stuck') note = prompt('어느 단계에서 막혔나요? (예: 3단계, 설치 오류)') || '';
    try {
      await fetch(CFG.SHEET_API, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'feedback', card: id, kind, note, at: new Date().toISOString() }) });
      el.innerHTML = '고마워요! 의견이 기록됐어요.';
    } catch (e) { toast('보내지 못했어요. 잠시 뒤 다시 눌러 주세요.'); }
  }

  // ---------- 도구·스킬 ----------
  const LIB = [['start', '기본 앱·일하는 법', ['basic', 'work']], ['doc', '문서·한글', ['office', 'hangul']], ['design', '디자인', ['design']], ['video', '영상·음성', ['video']],
    ['github', 'GitHub·하네스', ['github', 'harness']], ['guide', '논문·자료', ['research', 'guide', 'etc']]];
  function library(focusId) {
    title('도구·스킬');
    const all = S.tools.concat(S.extra);
    const hit = all.find((t) => t.id === focusId);
    let g = LIB.find((x) => x[0] === focusId) || (hit && LIB.find((x) => x[2].includes(hit.area))) || LIB.find((x) => x[0] === store.get('lib', '')) || LIB[0];
    store.set('lib', g[0]);
    const inG = (x) => all.filter((t) => x[2].includes(t.area));
    const list = inG(g);
    deck('lib', 'three', `${rail(LIB.map((x) => ({ id: x[0], n: x[1], c: inG(x).length, u: '#/lib/' + x[0] })), g[0], '도구 갈래')}
      <nav class="list" aria-label="${esc(g[1])} 도구">${list.map((t) => row('#/lib/' + esc(t.id), t.id, esc(t.name), esc([t.kind, t.cost, t.stars ? '★ ' + t.stars : ''].filter(Boolean).join(' · ')))).join('')}</nav>
      <article class="read guide"><h1>${esc(g[1])}</h1><p class="lead">카드에서 쓴 도구와 함께 볼 자료를 모았어요. 별 수는 ${esc(S.catalog.starsAt || '')} 기준이에요.</p>${list.map(itemHTML).join('')}</article>`);
    wireCopies(app); follow(hit ? hit.id : '');
  }
  function itemHTML(t) {
    const used = usedIn(t.id);
    return `<section class="item" data-art="${esc(t.id)}"><h2>${esc(t.name)}</h2>
      <p class="ssum">${esc([t.kind, t.cost, t.stars ? '★ ' + t.stars : '', t.repo].filter(Boolean).join(' · '))}</p>
      <p>${rich(t.desc)}</p>
      ${t.make ? `<p><b>만들 수 있는 것</b> ${rich(t.make)}</p>` : ''}
      ${used.length ? `<p><b>쓴 카드</b> ${used.map((c) => `<a href="#/c/${esc(c.id)}">${esc(c.name)}</a>`).join(', ')}</p>` : ''}
      ${t.install ? copyBlock({ label: '설치 요청문', note: 'AI에게 붙여넣기', text: t.install }, 'lib-' + t.id) : ''}
      <div class="acts">${t.url ? `<a class="pri" href="${esc(t.url)}" target="_blank" rel="noopener">${t.url.includes('github.com') ? 'GitHub에서 보기' : '사이트 열기'} ↗</a>` : ''}
        ${(t.links || []).map((l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)} ↗</a>`).join('')}</div>
    </section>`;
  }

  // ---------- 안내 ----------
  function about() {
    const a = S.catalog.about; mark(''); title(a.title); document.documentElement.classList.remove('is-deck');
    app.innerHTML = `<main id="main" class="wrap about"><h1>${esc(a.title)}</h1><p class="lead">${esc(a.sub)}</p>
      <div class="prose">${a.sections.map((s) => `<section><h2>${esc(s.h)}</h2>${s.p ? s.p.map((p) => `<p>${rich(p)}</p>`).join('') : ''}${s.li ? `<ul>${s.li.map((l) => `<li>${rich(l)}</li>`).join('')}</ul>` : ''}</section>`).join('')}
      <section><h2>내 기록 지우기</h2><p>체크 표시와 빈칸 입력값은 이 기기 브라우저에만 저장돼요(서버로 보내지 않음).</p><button class="navbtn" id="reset">이 기기의 기록 모두 지우기</button></section></div>
      ${footer()}</main>${dock()}`;
    document.getElementById('reset').onclick = () => { if (confirm('체크 표시와 입력값을 모두 지울까요?')) { Object.keys(localStorage).filter((k) => k.startsWith('aim:') || k.startsWith('aiguide-')).forEach((k) => localStorage.removeItem(k)); toast('지웠어요.'); } };
    window.scrollTo(0, 0);
  }

  // ---------- 길잡이 ----------
  // 옛 「AI 잘 쓰는 법」(/ai-guide/)의 주소(#/ask/3, #/usage/2/m3, #/guide/g3 …)도 그대로 열린다.
  const input = document.getElementById('q');
  function route() {
    const [p, a, b] = location.hash.replace(/^#\/?/, '').split('/');
    if (input && p !== 'find' && document.activeElement !== input) input.value = '';
    if (p === 'c' && a) return manual(a);
    if (p === 'lib') return library(a);
    if (p === 'about') return about();
    if (p === 'rules') return rules();
    if (p === 'prompts') return prompts(a, b);
    if (p === 'check') return checks();
    if (p === 'sources') return sources();
    if (p === 'find' && a) { let q = a; try { q = decodeURIComponent(a); } catch (e) { /* 그대로 */ } if (input && input.value.trim() !== q) input.value = q; return find(q, b); }
    if (p === 'k') return home(a);
    const s = G.sections.find((x) => x.id === p); if (s) return section(s, a);
    const bk = bookOf(p); if (bk) return a ? chapter(bk, bk.id === 'guide' ? a.replace(/^g/, '') : a, b) : book(bk);
    return home();
  }
  if (input) {
    let tm = 0; let from = '#/';
    const go = () => {
      const q = input.value.trim(); const cur = location.hash;
      if (!cur.startsWith('#/find/')) from = cur || '#/';
      const to = q ? '#/find/' + encodeURIComponent(q) : (cur.startsWith('#/find/') ? from : cur);
      if (to === cur) return;
      if (cur.startsWith('#/find/') && q) { history.replaceState(null, '', to); route(); } else location.hash = to;
    };
    input.addEventListener('input', (e) => { if (e.isComposing) return; clearTimeout(tm); tm = setTimeout(go, 260); });
    input.addEventListener('compositionend', () => { clearTimeout(tm); tm = setTimeout(go, 260); });
    input.addEventListener('keydown', (e) => { if (e.isComposing) return; if (e.key === 'Enter') { clearTimeout(tm); go(); input.blur(); } if (e.key === 'Escape') { input.value = ''; go(); } });
  }

  async function start() {
    try {
      [S.catalog, S.tools, G] = await Promise.all([getJSON('data/catalog.json'), getJSON('data/tools.json'), getJSON('guide/guide.json')]);
    } catch (e) {
      app.innerHTML = '<main class="wrap"><p class="empty">자료를 불러오지 못했어요. 새로고침해 보세요.</p></main>'; return;
    }
    // 구글 시트의 '추가 자료' 탭 (선택). 실패해도 기본 자료로 동작.
    if (CFG.SHEET_API) {
      getJSON(CFG.SHEET_API + '?view=resources').then((rows) => {
        S.extra = (rows || []).filter((r) => r.name && r.url).map((r, i) => ({ id: 'sheet-' + i, name: r.name, kind: r.kind || '자료', area: r.area || 'etc', url: r.url, desc: r.desc || '', stars: r.stars || '', fromSheet: true }));
        idx = null;
        if (location.hash.startsWith('#/lib') && S.extra.length) route();
      }).catch(() => {});
    }
    window.addEventListener('hashchange', route);
    let w = wide(); window.addEventListener('resize', () => { if (w !== wide()) { w = wide(); route(); } });
    route();
  }
  start();
})();
