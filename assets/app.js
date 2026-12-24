/* AI 사용설명서 — 카드 대시보드 + 단계별 매뉴얼 + 도구·스킬 도서관
   데이터: data/catalog.json, data/tools.json, data/manuals/<id>.json
   (선택) 구글 시트 연동: assets/config.js 의 SHEET_API (Apps Script 웹앱 주소) */
(() => {
  'use strict';
  const CFG = window.AIM_CONFIG || {};
  const app = document.getElementById('app');
  const S = { catalog: null, tools: null, manuals: {}, extra: [] };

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

  // ---------- 머리 ----------
  function header(active) {
    return `<header class="top"><div class="top-in">
      <a class="brand" href="#/"><span class="brand-mark">AI</span>AI 사용설명서</a>
      <nav class="top-nav" aria-label="주 메뉴">
        <a class="navbtn ${active === 'home' ? 'on' : ''}" href="#/">카드<span class="l"> 모음</span></a>
        <a class="navbtn ${active === 'lib' ? 'on' : ''}" href="#/lib">도구·스킬<span class="l"> 도서관</span></a>
        <a class="navbtn ${active === 'about' ? 'on' : ''}" href="#/about">안내</a>
      </nav></div></header>`;
  }

  // ---------- 카드 ----------
  function cardHTML(c) {
    const co = courseOf(c.course);
    if (c.status !== 'ready') {
      return `<div class="card soon c-${esc(co.color || '')}" aria-disabled="true">
        <span class="no">준비 중</span><h3>${esc(c.title)}</h3><p class="res">${esc(c.result)}</p>
        <div class="meta">${(c.uses || []).slice(0, 2).map((u) => `<span class="pill">${esc((toolOf(u) || {}).name || u)}</span>`).join('')}</div></div>`;
    }
    const done = isCardDone(c);
    return `<a class="card c-${esc(co.color || '')}" href="#/c/${esc(c.id)}">
      ${done ? '<span class="check" aria-label="끝냄">✓</span>' : ''}
      <span class="no">${esc(co.short || '')} ${esc(c.no || '')}</span>
      <h3>${esc(c.title)}</h3>
      <p class="res">${esc(c.result)}</p>
      ${c.steps ? `<ol class="steps-in">${c.steps.map((s) => `<li>${rich(s)}</li>`).join('')}</ol>` : ''}
      <div class="meta">
        <span class="pill">${esc(c.time || '')}</span>
        <span class="pill">${levelName(c.level)}</span>
        ${c.cost && c.cost !== '무료' ? `<span class="pill pay">${esc(c.cost)}</span>` : ''}
        ${c.videos ? `<span class="pill vid">▶ 영상 ${c.videos}</span>` : ''}
      </div></a>`;
  }

  // 넓은 화면의 한 줄 카드 수 — 마지막 줄이 비지 않게 장수에 맞춘다
  function gridCols(n) { return n <= 5 ? n : n === 6 || n === 9 ? 3 : 4; }

  function home() {
    const courses = S.catalog.courses;
    let t = store.get('tab', courses[0].id);
    if (!courses.find((c) => c.id === t)) t = courses[0].id;
    const co = courseOf(t);
    const cards = S.catalog.cards.filter((c) => c.course === co.id);
    const ready = cards.filter((c) => c.status === 'ready');
    const nDone = ready.filter(isCardDone).length;
    const tabs = courses.map((c) => {
      const n = S.catalog.cards.filter((x) => x.course === c.id).length;
      return `<button class="tab c-${esc(c.color || '')} ${c.id === t ? 'on' : ''}" role="tab" aria-selected="${c.id === t}" aria-controls="course-${esc(c.id)}" data-t="${esc(c.id)}">
        <span class="tab-name">${esc(c.tab || c.short || c.title)}</span><span class="tab-n">${n}</span></button>`;
    }).join('');
    app.innerHTML = header('home') + `<main id="main" class="wrap">
      <section class="hero">
        <h1>${esc(S.catalog.hero.title)}</h1>
        <p>${esc(S.catalog.hero.sub)}</p>
      </section>
      <nav class="tabs" role="tablist" aria-label="코스">${tabs}</nav>
      <section class="section c-${esc(co.color || '')}" id="course-${esc(co.id)}" role="tabpanel">
        <div class="section-head"><h2>${esc(co.title)}</h2><span class="note">${esc(co.note || '')}</span></div>
        ${co.goal ? `<div class="course-goal"><span class="lab">이 코스를 다 하면</span><span class="goal">${esc(co.goal)}</span>
          ${ready.length > 1 ? `<span class="progress" title="${nDone}/${ready.length} 카드 끝냄"><i style="width:${Math.round(100 * nDone / ready.length)}%"></i></span>` : ''}
          ${co.source ? `<span class="src">${rich(co.source)}</span>` : ''}</div>` : ''}
        <div class="grid${cards.length <= 6 ? ' few' : ''}" style="--cols:${gridCols(cards.length)}">${cards.map(cardHTML).join('')}</div></section>
      ${footer()}
    </main>`;
    app.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => {
      store.set('tab', b.dataset.t); home();
      const tb = document.querySelector('.tabs'); if (tb && tb.getBoundingClientRect().top < 0) tb.scrollIntoView({ block: 'start' });
    }));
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
    const c = cardOf(id);
    if (!c) { app.innerHTML = header('') + '<main class="wrap"><p class="empty">없는 카드예요. <a href="#/">처음으로</a></p></main>'; return; }
    let m = S.manuals[id];
    if (!m) {
      app.innerHTML = header('') + '<main class="wrap"><p class="empty">불러오는 중…</p></main>';
      try { m = S.manuals[id] = await getJSON(`data/manuals/${id}.json`); } catch (e) { app.innerHTML = header('') + '<main class="wrap"><p class="empty">매뉴얼을 불러오지 못했어요. 새로고침해 보세요.</p></main>'; return; }
    }
    const co = courseOf(c.course);
    const siblings = S.catalog.cards.filter((x) => x.course === c.course && x.status === 'ready');
    const idx = siblings.findIndex((x) => x.id === id);
    const prev = siblings[idx - 1]; const next = siblings[idx + 1];
    const done = doneSteps(id);
    store.set('total:' + id, m.steps.length);
    const prepItems = (m.prep || []);
    const prepDone = store.get('prep:' + id, []);
    const toc = `<aside class="toc" aria-label="이 카드의 차례"><div class="toc-in">
      <div class="toc-lab">차례</div>
      <a href="#/c/${esc(id)}/top" data-jump="top">이걸 하면</a>
      ${prepItems.length ? `<a href="#/c/${esc(id)}/prep" data-jump="prep">준비물</a>` : ''}
      <div class="toc-steps">${m.steps.map((st, k) => `<a href="#/c/${esc(id)}/s${k + 1}" data-jump="s${k + 1}" class="${done.includes(k) ? 'ok' : ''}"><b>${done.includes(k) ? '✓' : k + 1}</b><span>${esc(plain(st.title))}</span></a>`).join('')}</div>
      ${m.better && m.better.length ? `<a href="#/c/${esc(id)}/better" data-jump="better">더 잘하기</a>` : ''}
      ${m.trouble && m.trouble.length ? `<a href="#/c/${esc(id)}/trouble" data-jump="trouble">막혔을 때</a>` : ''}
      <button class="navbtn toc-focus" data-focus>한 단계씩 보기</button></div></aside>`;
    app.innerHTML = header('') + `<main id="main" class="wrap manual c-${esc(co.color || '')}"><div class="mlayout">${toc}<div class="mcontent" id="top">
      <nav class="crumb" aria-label="위치"><a href="#/">카드 모음</a>›<a href="#/" data-goto="${esc(co.id)}">${esc(co.title)}</a>›<span>${esc(co.short || '')} ${esc(c.no || '')}</span></nav>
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
          <div><div class="pt">${rich(p.t)}${t ? `<span class="kind">${esc(t.kind)}</span>` : ''}</div>${p.d ? `<div class="pd">${rich(p.d)}${t ? ` · <a href="#/lib/${esc(t.id)}">도서관에서 보기</a>` : ''}</div>` : (t ? `<div class="pd"><a href="#/lib/${esc(t.id)}">도서관에서 보기</a></div>` : '')}</div></li>`; }).join('')}</ul></section>` : ''}
      <section class="block"><h2>따라하기 <span class="cnt">${m.steps.length}단계</span><button class="navbtn stepmode-btn" id="focusbtn">한 단계씩 보기</button></h2>
        <div class="steps">${m.steps.map((s, i) => stepHTML(s, i, id, done, m.steps.length)).join('')}</div></section>
      ${m.better && m.better.length ? `<section class="block" id="better"><h2>더 잘하기 <span class="cnt">보고 → 말하고 → 다시 확인</span></h2><div class="better">
        ${m.better.map((b, k) => `<div class="bt"><div class="sym">${rich(b.sym)}</div>${copyBlock({ label: '이렇게 요청', text: b.ask }, `${id}-b${k}`)}${b.chg ? `<p class="chg">${rich(b.chg)}</p>` : ''}</div>`).join('')}</div></section>` : ''}
      ${m.trouble && m.trouble.length ? `<section class="block" id="trouble"><h2>막혔을 때</h2>${m.trouble.map((t) => `<details class="faq"><summary>${rich(t.q)}</summary><div>${rich(t.a)}</div></details>`).join('')}</section>` : ''}
      ${m.caution && m.caution.length ? `<section class="block"><h2>주의</h2>${m.caution.map((t) => `<div class="tip warn">${rich(t)}</div>`).join('')}</section>` : ''}
      ${m.next ? `<div class="tip ok"><b>다음 한 걸음</b> ${rich(m.next)}</div>` : ''}
      ${m.source ? `<p class="src">출처·참고: ${rich(m.source)}</p>` : ''}
      ${CFG.SHEET_API ? `<div class="feedback" id="fb">이 카드 어땠어요? <button data-fb="good">따라 했어요</button><button data-fb="stuck">막혔어요</button></div>` : ''}
      <div class="navrow">${prev ? `<a href="#/c/${esc(prev.id)}"><small>‹ 이전 카드</small>${esc(prev.title)}</a>` : ''}${next ? `<a class="nx" href="#/c/${esc(next.id)}"><small>다음 카드 ›</small>${esc(next.title)}</a>` : `<a class="nx" href="#/"><small>코스 끝 ›</small>카드 모음으로</a>`}</div>
      ${footer()}
    </div></div></main>`;
    wireCopies(app);
    app.querySelectorAll('[data-jump]').forEach((a) => a.addEventListener('click', (e) => {
      e.preventDefault(); const el = document.getElementById(a.dataset.jump); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }));
    app.querySelectorAll('[data-focus]').forEach((b) => b.addEventListener('click', () => openFocus(id, m, 0)));
    if ('IntersectionObserver' in window) {
      const links = [...app.querySelectorAll('.toc-steps a')];
      const io = new IntersectionObserver((ents) => ents.forEach((en) => {
        if (en.isIntersecting) { links.forEach((l) => l.classList.toggle('cur', l.dataset.jump === en.target.id)); }
      }), { rootMargin: '-30% 0px -60% 0px' });
      app.querySelectorAll('.step').forEach((el) => io.observe(el));
    }
    app.querySelectorAll('[data-goto]').forEach((a) => a.addEventListener('click', () => store.set('tab', a.dataset.goto)));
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

  // ---------- 도서관 ----------
  function library(focusId) {
    const q = (store.get('lq', '') || '').toLowerCase();
    const area = store.get('larea', 'all');
    const areas = S.catalog.areas;
    const all = S.tools.concat(S.extra);
    const list = all.filter((t) => (area === 'all' || t.area === area) && (!q || [t.name, t.repo, t.desc, t.kind].join(' ').toLowerCase().includes(q)));
    app.innerHTML = header('lib') + `<main id="main" class="wrap">
      <section class="hero"><h1>도구·스킬 도서관</h1><p>카드에서 쓴 스킬·앱·자료를 한곳에 모았어요. 어디에 썼는지, 어디서 받는지, 설치 요청문까지 바로 복사할 수 있어요. 별 수는 ${esc(S.catalog.starsAt || '')} 기준.</p></section>
      <div class="lib-tools"><input id="lq" type="search" placeholder="이름·설명으로 찾기" value="${esc(store.get('lq', ''))}" style="flex:1 1 240px;padding:10px 14px;border-radius:12px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font:inherit" aria-label="도서관 찾기"></div>
      <div class="chips"><button class="chip ${area === 'all' ? 'on' : ''}" data-a="all">전체 ${all.length}</button>
        ${areas.map((a) => { const n = all.filter((t) => t.area === a.id).length; return n ? `<button class="chip ${area === a.id ? 'on' : ''}" data-a="${esc(a.id)}">${esc(a.name)} ${n}</button>` : ''; }).join('')}</div>
      <div class="lib" style="margin-top:16px">${list.map((t) => itemHTML(t)).join('') || '<p class="empty">찾는 도구가 없어요.</p>'}</div>
      ${footer()}</main>`;
    const li = document.getElementById('lq');
    const search = () => { store.set('lq', li.value); const p = li.selectionStart; library(); const n = document.getElementById('lq'); n.focus(); n.setSelectionRange(p, p); };
    // 한글 조합 중에 화면을 다시 그리면 글자가 깨지므로(ㅎ하한한) 조합이 끝난 뒤에 찾는다
    li.addEventListener('input', (e) => { if (!e.isComposing) search(); });
    li.addEventListener('compositionend', search);
    app.querySelectorAll('[data-a]').forEach((b) => b.addEventListener('click', () => { store.set('larea', b.dataset.a); library(); }));
    wireCopies(app);
    if (focusId) { const el = document.getElementById('t-' + focusId); if (el) { el.scrollIntoView({ block: 'center' }); el.style.outline = '3px solid var(--accent)'; } } else window.scrollTo(0, 0);
  }
  function itemHTML(t) {
    const used = usedIn(t.id);
    return `<article class="item" id="t-${esc(t.id)}">
      <div class="top-row"><span class="kindtag">${esc(t.kind)}</span>${t.stars ? `<span class="star">★ ${esc(t.stars)}</span>` : ''}${t.cost ? `<span class="pill ${t.cost === '무료' ? '' : 'pay'}">${esc(t.cost)}</span>` : ''}</div>
      <h3>${esc(t.name)}</h3>${t.repo ? `<div class="repo">${esc(t.repo)}</div>` : ''}
      <p class="desc">${rich(t.desc)}</p>
      ${t.make ? `<p class="desc"><b>이걸로 만들 수 있는 것</b> ${rich(t.make)}</p>` : ''}
      ${used.length ? `<div class="used">쓴 곳: ${used.map((c) => `<a href="#/c/${esc(c.id)}">${esc(courseOf(c.course).short || '')} ${esc(c.no)} ${esc(c.title)}</a>`).join(' · ')}</div>` : ''}
      ${t.install ? copyBlock({ label: '설치 요청문', note: 'AI에게 붙여넣기', text: t.install }, 'lib-' + t.id) : ''}
      <div class="acts">${t.url ? `<a class="pri" href="${esc(t.url)}" target="_blank" rel="noopener">${t.url.includes('github.com') ? 'GitHub에서 보기' : '사이트 열기'} ↗</a>` : ''}
        ${(t.links || []).map((l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)} ↗</a>`).join('')}</div>
    </article>`;
  }

  // ---------- 안내 ----------
  function about() {
    const a = S.catalog.about;
    app.innerHTML = header('about') + `<main id="main" class="wrap about"><section class="hero"><h1>${esc(a.title)}</h1><p>${esc(a.sub)}</p></section>
      <div class="prose">${a.sections.map((s) => `<section><h2>${esc(s.h)}</h2>${s.p ? s.p.map((p) => `<p>${rich(p)}</p>`).join('') : ''}${s.li ? `<ul>${s.li.map((l) => `<li>${rich(l)}</li>`).join('')}</ul>` : ''}</section>`).join('')}
      <section><h2>내 기록 지우기</h2><p>체크 표시와 빈칸 입력값은 이 기기 브라우저에만 저장돼요(서버로 보내지 않음).</p><button class="navbtn" id="reset">이 기기의 기록 모두 지우기</button></section></div>
      ${footer()}</main>`;
    document.getElementById('reset').onclick = () => { if (confirm('체크 표시와 입력값을 모두 지울까요?')) { Object.keys(localStorage).filter((k) => k.startsWith('aim:')).forEach((k) => localStorage.removeItem(k)); toast('지웠어요.'); } };
    window.scrollTo(0, 0);
  }

  // ---------- 길잡이 ----------
  function route() {
    const h = location.hash.replace(/^#\/?/, '');
    const [p, a] = h.split('/');
    if (p === 'c' && a) return manual(a);
    if (p === 'lib') return library(a);
    if (p === 'about') return about();
    return home();
  }

  // 가판대 단추(home.js가 맨 윗줄에 한 번 넣음)는 화면을 새로 그릴 때마다 지워지므로 다시 넣는다.
  let hubNav = [];
  new MutationObserver(() => {
    const bar = app.querySelector('.top-in');
    if (!bar) return;
    const now = bar.querySelectorAll('.sk-nav');
    if (now.length) hubNav = [...now]; else bar.prepend(...hubNav);
  }).observe(app, { childList: true, subtree: true });

  async function start() {
    try {
      [S.catalog, S.tools] = await Promise.all([getJSON('data/catalog.json'), getJSON('data/tools.json')]);
    } catch (e) {
      app.innerHTML = '<main class="wrap"><p class="empty">자료를 불러오지 못했어요. 새로고침해 보세요.</p></main>'; return;
    }
    // 구글 시트의 '추가 자료' 탭 (선택). 실패해도 기본 자료로 동작.
    if (CFG.SHEET_API) {
      getJSON(CFG.SHEET_API + '?view=resources').then((rows) => {
        S.extra = (rows || []).filter((r) => r.name && r.url).map((r, i) => ({ id: 'sheet-' + i, name: r.name, kind: r.kind || '자료', area: r.area || 'etc', url: r.url, desc: r.desc || '', stars: r.stars || '', fromSheet: true }));
        if (location.hash.startsWith('#/lib')) route();
      }).catch(() => {});
    }
    window.addEventListener('hashchange', route);
    route();
  }
  start();
})();
