/* GNON PRO MUSIC — mini runtime: executa os templates das telas (sc-for / sc-if / {{ }}) num app único com rotas. */
(function () {
  'use strict';
  var SVGNS = 'http://www.w3.org/2000/svg';
  var EXPR = /\{\{\s*([\w.$]+)\s*\}\}/g;
  var WHOLE = /^\s*\{\{\s*([\w.$]+)\s*\}\}\s*$/;

  function lookup(scope, path) {
    var parts = path.split('.'), v = scope;
    for (var i = 0; i < parts.length; i++) { if (v == null) return undefined; v = v[parts[i]]; }
    return v;
  }
  function str(v) { return v == null ? '' : String(v); }

  // ---------- compile: DOM do template -> função (scope, out) que empurra vnodes ----------
  var ROUTE_HREF = {};
  function compileNodes(nodes, ns) {
    var fns = [];
    for (var i = 0; i < nodes.length; i++) { var f = compileNode(nodes[i], ns); if (f) fns.push(f); }
    return function (scope, out) { for (var i = 0; i < fns.length; i++) fns[i](scope, out); };
  }
  function pushText(out, s) {
    if (s === '') return;
    var last = out.length - 1;
    if (last >= 0 && typeof out[last] === 'string') out[last] += s; else out.push(s);
  }
  function compileNode(node, ns) {
    if (node.nodeType === 3) {
      var text = node.data;
      if (text.indexOf('{{') < 0) return function (scope, out) { pushText(out, text); };
      return function (scope, out) { pushText(out, text.replace(EXPR, function (m, p) { return str(lookup(scope, p)); })); };
    }
    if (node.nodeType !== 1) return null;
    var tag = node.localName;
    if (tag === 'sc-for') {
      var lm = WHOLE.exec(node.getAttribute('list') || ''), as = node.getAttribute('as') || 'item';
      var body = compileNodes(node.childNodes, ns);
      return function (scope, out) {
        var list = lm ? lookup(scope, lm[1]) : null;
        if (!list) return;
        for (var i = 0; i < list.length; i++) { var s = Object.create(scope); s[as] = list[i]; s.$index = i; body(s, out); }
      };
    }
    if (tag === 'sc-if') {
      var im = WHOLE.exec(node.getAttribute('value') || ''), ibody = compileNodes(node.childNodes, ns);
      return function (scope, out) {
        var v = im ? lookup(scope, im[1]) : false;
        if (v && v !== 'false') ibody(scope, out);
      };
    }
    var myNs = (tag === 'svg') ? SVGNS : ns;
    var attrs = [];
    for (var a = 0; a < node.attributes.length; a++) {
      var n = node.attributes[a].name, v = node.attributes[a].value;
      if (n.indexOf('hint-placeholder') === 0) continue;
      if (tag === 'a' && n === 'href' && ROUTE_HREF[v]) v = ROUTE_HREF[v];
      var isEvent = n.length > 2 && n.charAt(0) === 'o' && n.charAt(1) === 'n';
      var w = WHOLE.exec(v);
      attrs.push({ n: n, v: v, ev: isEvent, whole: w ? w[1] : null, dyn: v.indexOf('{{') >= 0 });
    }
    var kids = compileNodes(node.childNodes, myNs);
    return function (scope, out) {
      var vn = { t: tag, ns: myNs, a: {}, h: {}, c: [] };
      for (var i = 0; i < attrs.length; i++) {
        var at = attrs[i];
        if (at.ev) {
          var fn = at.whole ? lookup(scope, at.whole) : null;
          if (typeof fn === 'function') vn.h[at.n.slice(2)] = fn;
        } else if (!at.dyn) vn.a[at.n] = at.v;
        else vn.a[at.n] = at.v.replace(EXPR, function (m, p) { return str(lookup(scope, p)); });
      }
      kids(scope, vn.c);
      out.push(vn);
    };
  }
  function compileTemplate(html, ns) {
    var t = document.createElement('template');
    t.innerHTML = html;
    return compileNodes(t.content.childNodes, ns);
  }

  // ---------- patch: vnode -> DOM real ----------
  function make(v) {
    if (typeof v === 'string') return document.createTextNode(v);
    var el = v.ns ? document.createElementNS(v.ns, v.t) : document.createElement(v.t);
    el._tag = v.t; el._ns = v.ns; el._a = {}; el._h = {}; el._l = {};
    applyAttrs(el, v);
    for (var i = 0; i < v.c.length; i++) el.appendChild(make(v.c[i]));
    if (v.t === 'textarea' || v.t === 'input') { if (v.a.value != null) el.value = v.a.value; }
    return el;
  }
  function applyAttrs(el, v) {
    var old = el._a, a = v.a, k;
    for (k in a) {
      if (old[k] === a[k]) continue;
      if (k === 'value' && (v.t === 'textarea' || v.t === 'input')) { if (el.value !== a[k]) el.value = a[k]; }
      else if (k === 'class') el.setAttribute('class', a[k]);
      else el.setAttribute(k, a[k]);
      old[k] = a[k];
    }
    for (k in old) if (!(k in a)) { el.removeAttribute(k); delete old[k]; }
    for (k in v.h) {
      if (!el._l[k]) { el._l[k] = 1; (function (type) { el.addEventListener(type, function (e) { var f = el._h[type]; if (f) f(e); }); })(k); }
    }
    el._h = v.h;
  }
  function sync(parent, kids) {
    var dom = parent.childNodes, i, d, nv;
    for (i = 0; i < kids.length; i++) {
      nv = kids[i]; d = dom[i];
      if (!d) { parent.appendChild(make(nv)); continue; }
      if (typeof nv === 'string') {
        if (d.nodeType === 3) { if (d.data !== nv) d.data = nv; } else parent.replaceChild(make(nv), d);
      } else if (d.nodeType === 1 && d._tag === nv.t && d._ns === nv.ns && (d._a['data-key'] || '') === (nv.a['data-key'] || '')) {
        applyAttrs(d, nv);
        if (nv.t === 'textarea') { if (nv.a.value != null && d.value !== nv.a.value) d.value = nv.a.value; }
        else sync(d, nv.c);
      } else parent.replaceChild(make(nv), d);
    }
    while (parent.childNodes.length > kids.length) parent.removeChild(parent.lastChild);
  }

  // ---------- app ----------
  var shared = {};
  var current = null;      // { comp, tpl, name }
  var stage = null;
  var queued = false, rendering = false, dirty = false;

  function DCLogic() { this.props = {}; }
  Object.defineProperty(DCLogic.prototype, 'state', { get: function () { return shared; }, set: function () {} });
  DCLogic.prototype.setState = function (p) {
    if (typeof p === 'function') p = p(shared);
    for (var k in p) shared[k] = p[k];
    schedule();
  };
  function schedule() {
    if (queued) return;
    queued = true;
    Promise.resolve().then(function () { queued = false; render(); });
  }
  function render() {
    if (!current) return;
    if (rendering) { dirty = true; return; }
    rendering = true;
    try {
      do {
        dirty = false;
        var vals = current.comp.renderVals();
        var out = [];
        current.tpl(vals, out);
        sync(stage, out);
      } while (dirty);
    } finally { rendering = false; }
  }

  var SCREENS = {}, TITLES = {};
  function route() {
    var h = (location.hash || '').replace(/^#\/?/, '').split('?')[0] || 'entrar';
    if (!SCREENS[h]) h = 'entrar';
    if (window.GNON.guard) { var g = window.GNON.guard(h); if (g && g !== h) { location.replace('#/' + g); return; } }
    if (current && current.name === h) { return; }
    if (current && current.comp.componentWillUnmount) current.comp.componentWillUnmount();
    var first = !current;
    var def = SCREENS[h];
    shared.sheet = false; shared.sy = 0; shared.tx = 0; shared.rs = 'idle'; shared.edit = null;
    current = { name: h, comp: new def.Component(), tpl: def.tpl };
    stage.textContent = '';
    document.documentElement.setAttribute('data-nav', first ? 'first' : 'again');
    document.title = 'GNON PRO MUSIC — ' + TITLES[h];
    render();
    if (current.comp.componentDidMount) current.comp.componentDidMount();
    var sc = stage.querySelector('.nosb'); if (sc) sc.scrollTop = 0;
  }

  // ---------- palco: 390 x H escalado ao tamanho da tela ----------
  function layout() {
    var vw = window.innerWidth, vh = window.innerHeight, root = document.documentElement, s, H, left, top = 0;
    if (vw <= 520) { s = vw / 390; H = vh / s; left = 0; root.setAttribute('data-frame', 'phone'); }
    else { s = 1; H = Math.min(844, Math.max(560, vh - 40)); left = (vw - 390) / 2; top = Math.max(0, (vh - H) / 2); root.setAttribute('data-frame', 'desk'); }
    var st = document.getElementById('stage');
    st.style.setProperty('--H', H.toFixed(1) + 'px');
    st.style.height = H.toFixed(1) + 'px';
    st.style.transform = 'translate3d(' + left.toFixed(1) + 'px,' + top.toFixed(1) + 'px,0) scale(' + s.toFixed(5) + ')';
  }

  window.GNON = {
    DCLogic: DCLogic,
    refresh: function () { schedule(); },
    resetState: function () { for (var k in shared) delete shared[k]; },
    state: shared,
    defineScreen: function (name, title, tplHtml, Component) {
      SCREENS[name] = { tpl: compileTemplate(tplHtml, null), Component: Component };
      TITLES[name] = title;
    },
    routes: function (map) { ROUTE_HREF = map; },
    start: function () {
      stage = document.getElementById('stage');
      layout();
      window.addEventListener('resize', layout);
      window.addEventListener('orientationchange', layout);
      if (window.visualViewport) window.visualViewport.addEventListener('resize', layout);
      window.addEventListener('hashchange', route);
      route();
    }
  };
})();
