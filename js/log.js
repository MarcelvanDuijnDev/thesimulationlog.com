// Search, filters, order and "on this day" for the log. The entries themselves are in the page.
(function () {
    'use strict';
    var $ = function (s) { return document.querySelector(s); }, all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var list = $('#log'), search = $('#search'), count = $('#count'), empty = $('#empty'), order = $('#order'), facts = $('#facts');
    var plain = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’']/g, ''); };
    var eras = all('.era'), entries = all('.entry').map(function (el) { return { el: el, kind: el.dataset.kind, text: plain(el.textContent) }; });
    var kind = '', saved = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private window */ } } };

    function show() {
        var words = plain(search.value).split(/\s+/).filter(Boolean), n = 0;
        entries.forEach(function (e) {
            var on = (!kind || e.kind === kind) && words.every(function (w) { return e.text.indexOf(w) >= 0; });
            e.el.hidden = !on; if (on) n++;
        });
        eras.forEach(function (s) {
            var left = all('.entry:not([hidden])', s).length, link = $('.eras a[href="#' + s.id + '"]');
            s.hidden = !left; link.classList.toggle('none', !left); link.querySelector('span').textContent = left;
        });
        all('.kinds button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.kind === kind)); });
        var filtered = kind || words.length;
        count.firstChild.textContent = filtered ? n + (n === 1 ? ' entry found ' : ' entries found ') : n + ' entries ';
        $('#clear').hidden = !filtered; empty.hidden = n > 0;
        var q = new URLSearchParams(); if (search.value.trim()) q.set('q', search.value.trim()); if (kind) q.set('kind', kind);
        history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash);
        mark();
    }
    function clear() { search.value = ''; kind = ''; show(); }
    function sort(newest) {
        eras.sort(function (a, b) { return (a.dataset.n - b.dataset.n) * (newest ? -1 : 1); }).forEach(function (s) {
            list.appendChild(s);
            all('.entry', s).sort(function (a, b) { return (a.dataset.n - b.dataset.n) * (newest ? -1 : 1); }).forEach(function (e) { s.appendChild(e); });
            var nav = $('.eras'); nav.appendChild($('.eras a[href="#' + s.id + '"]'));
        });
        order.textContent = newest ? 'Oldest first' : 'Newest first'; order.dataset.newest = newest ? '1' : ''; saved.set('sl_newest', newest ? '1' : ''); mark();
    }
    function mark() {
        var now = null;
        eras.forEach(function (s) { if (!s.hidden && (!now || s.getBoundingClientRect().top < innerHeight * 0.4)) now = s; });
        all('.eras a').forEach(function (a) { a.classList.toggle('on', !!now && a.hash === '#' + now.id); });
    }
    // A link to an entry always works, also when a filter hides that entry.
    function open() {
        var t = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (t && t.closest('#log') && (t.hidden || t.closest('.era').hidden)) { clear(); t.scrollIntoView(); }
    }
    function go(e) { var id = e.el.id; if (location.hash === '#' + id) document.getElementById(id).scrollIntoView(); else location.hash = id; }

    search.addEventListener('input', show);
    all('.kinds button').forEach(function (b) { b.addEventListener('click', function () { kind = kind === b.dataset.kind ? '' : b.dataset.kind; show(); }); });
    $('#clear').addEventListener('click', function () { clear(); search.focus(); });
    order.addEventListener('click', function () { sort(!order.dataset.newest); });
    facts.addEventListener('change', function () { document.body.classList.toggle('no-facts', !facts.checked); saved.set('sl_nofacts', facts.checked ? '' : '1'); });
    $('#random').addEventListener('click', function () {
        var from = entries.filter(function (e) { return !e.el.hidden && '#' + e.el.id !== location.hash; }); if (from.length) go(from[Math.floor(Math.random() * from.length)]);
    });
    document.addEventListener('keydown', function (e) { if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); search.focus(); } });
    window.addEventListener('hashchange', open);
    var busy; window.addEventListener('scroll', function () { if (!busy) busy = requestAnimationFrame(function () { busy = 0; mark(); }); }, { passive: true });

    // On this day, or else the next anniversary.
    var today = new Date(), y = today.getFullYear(), day = new Date(y, today.getMonth(), today.getDate()), best = null;
    entries.forEach(function (e) {
        if (!e.el.dataset.day) return;
        var p = e.el.dataset.day.split('-'), d = new Date(y, p[0] - 1, +p[1]); if (d < day) d = new Date(y + 1, p[0] - 1, +p[1]);
        if (!best || d < best.d) best = { d: d, e: e };
    });
    if (best) {
        var same = +best.d === +day, box = $('#today'), a = document.createElement('a'), p = document.createElement('p');
        box.querySelector('h2').textContent = same ? 'On this day' : 'Next anniversary: ' + best.d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long' });
        a.href = '#' + best.e.el.id; a.textContent = best.e.el.querySelector('h3').textContent + ', ' + best.e.el.dataset.year;
        p.textContent = best.e.el.querySelector('.line').textContent; box.append(a, p); box.hidden = false;
    }

    var start = new URLSearchParams(location.search); search.value = start.get('q') || '';
    if (all('.kinds button').some(function (b) { return b.dataset.kind === start.get('kind'); })) kind = start.get('kind');
    if (saved.get('sl_nofacts')) { facts.checked = false; document.body.classList.add('no-facts'); }
    if (saved.get('sl_newest')) sort(true);
    show(); open();
    if (location.hash.length > 1 && saved.get('sl_newest')) { var t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
})();
