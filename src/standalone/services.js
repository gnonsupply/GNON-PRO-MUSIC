/* GNON PRO MUSIC — serviços reais do app: conta (local), gravação de voz, base musical, mixagem, biblioteca e player. */
(function () {
  'use strict';
  var G = window.GNON, svc = G.svc = {};

  // ================= armazenamento simples (localStorage com fallback em memória) =================
  var mem = {};
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return mem[k] !== undefined ? mem[k] : d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { mem[k] = v; } }

  // ================= conta (somente neste aparelho) =================
  var enc = new TextEncoder();
  function b64(buf) { var s = '', a = new Uint8Array(buf); for (var i = 0; i < a.length; i++) s += String.fromCharCode(a[i]); return btoa(s); }
  function ub64(s) { var b = atob(s), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
  function weak(pw, salt) { var h = 5381, s = pw + salt; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return 'w' + h; }
  function hash(pw, salt64) {
    if (!(window.crypto && crypto.subtle)) return Promise.resolve(weak(pw, salt64));
    return crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']).then(function (key) {
      return crypto.subtle.deriveBits({ name: 'PBKDF2', salt: ub64(salt64), iterations: 120000, hash: 'SHA-256' }, key, 256);
    }).then(b64);
  }
  function slug(n) { return String(n).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 18) || 'artista'; }
  function initials(n) { var p = String(n).trim().split(/\s+/); return ((p[0] || '?')[0] + (p.length > 1 ? p[p.length - 1][0] : '')).toUpperCase(); }
  function pub(u) { return u ? { email: u.email, name: u.name, handle: u.handle, bio: u.bio || '', photo: u.photo || '', initials: initials(u.name), following: u.following || [] } : null; }
  function bad(msg) { return Promise.resolve({ ok: false, error: msg }); }
  var RESERVED = { gnonpromusic: 1, gnon: 1, admin: 1, suporte: 1, oficial: 1 };

  // foto: recorta o centro em quadrado, reduz para 320 px e guarda como JPEG pequeno (cabe no armazenamento do aparelho)
  svc.photoFromFile = function (file) {
    return new Promise(function (res, rej) {
      if (!file || !/^image\//.test(file.type || '') || file.size > 30 * 1024 * 1024) return rej(new Error('tipo'));
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () {
        try {
          var S = 320, c = document.createElement('canvas'), w = img.naturalWidth, h = img.naturalHeight, m = Math.min(w, h);
          if (!m) throw new Error('vazia');
          c.width = c.height = S;
          var ctx = c.getContext('2d');
          ctx.fillStyle = '#16161B'; ctx.fillRect(0, 0, S, S);
          ctx.imageSmoothingQuality = 'high';
          ctx.drawImage(img, (w - m) / 2, (h - m) / 2, m, m, 0, 0, S, S);
          res(c.toDataURL('image/jpeg', 0.86));
        } catch (e) { rej(e); } finally { URL.revokeObjectURL(url); }
      };
      img.onerror = function () { URL.revokeObjectURL(url); rej(new Error('imagem')); };
      img.src = url;
    });
  };

  svc.auth = {
    user: function () { var em = lsGet('gnon.session', null); var us = lsGet('gnon.users', {}); return em && us[em] ? pub(us[em]) : null; },
    signup: function (f) {
      var name = String(f.name || '').trim(), email = String(f.email || '').trim().toLowerCase(), pw = String(f.password || '');
      if (name.length < 2) return Promise.resolve({ ok: false, error: 'Informe seu nome.' });
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return Promise.resolve({ ok: false, error: 'Digite um e-mail válido.' });
      if (pw.length < 8) return Promise.resolve({ ok: false, error: 'A senha precisa ter pelo menos 8 caracteres.' });
      var us = lsGet('gnon.users', {});
      if (us[email]) return Promise.resolve({ ok: false, error: 'Já existe uma conta com esse e-mail. Toque em "Entrar".' });
      var salt = b64(crypto.getRandomValues ? crypto.getRandomValues(new Uint8Array(16)) : new Uint8Array(16));
      return hash(pw, salt).then(function (h) {
        var base = slug(name), handle = base, n = 1, taken = {};
        Object.keys(us).forEach(function (k) { taken[us[k].handle] = 1; });
        while (taken[handle] || handle === 'gnonpromusic') handle = base + (++n);
        us[email] = { email: email, name: name, handle: handle, salt: salt, hash: h, created: Date.now(), following: ['gnonpromusic'] };
        lsSet('gnon.users', us); lsSet('gnon.session', email);
        return svc.loadTracks().then(function () { return { ok: true }; });
      });
    },
    login: function (f) {
      var email = String(f.email || '').trim().toLowerCase(), pw = String(f.password || '');
      var us = lsGet('gnon.users', {}), u = us[email];
      if (!u || !pw) return Promise.resolve({ ok: false, error: 'E-mail ou senha incorretos.' });
      return hash(pw, u.salt).then(function (h) {
        if (h !== u.hash) return { ok: false, error: 'E-mail ou senha incorretos.' };
        lsSet('gnon.session', email);
        return svc.loadTracks().then(function () { return { ok: true }; });
      });
    },
    logout: function () { lsSet('gnon.session', null); cache = []; svc.audio.sync(null, false); G.refresh(); },
    // edita nome, @usuário, bio e foto (só neste aparelho). photo: '' remove, undefined mantém.
    updateProfile: function (f) {
      var em = lsGet('gnon.session', null), us = lsGet('gnon.users', {}), u = em && us[em];
      if (!u) return bad('Sua sessão acabou. Entre de novo.');
      var name = String(f.name == null ? u.name : f.name).trim().replace(/\s+/g, ' ');
      var handle = String(f.handle == null ? u.handle : f.handle).trim().replace(/^@+/, '').toLowerCase();
      var bio = String(f.bio == null ? (u.bio || '') : f.bio).replace(/\r/g, '').trim();
      var photo = f.photo === undefined ? (u.photo || '') : String(f.photo || '');
      if (name.length < 2) return bad('Informe seu nome, com pelo menos 2 letras.');
      if (name.length > 40) return bad('O nome pode ter no máximo 40 caracteres.');
      if (!/^[a-z0-9._]{3,20}$/.test(handle)) return bad('O @usuário precisa ter de 3 a 20 caracteres: letras minúsculas, números, ponto ou _.');
      if (RESERVED[handle]) return bad('Esse @usuário é reservado. Escolha outro.');
      var clash = Object.keys(us).some(function (k) { return k !== em && us[k].handle === handle; });
      if (clash) return bad('Esse @usuário já está em uso. Escolha outro.');
      if (bio.length > 120) return bad('A bio pode ter no máximo 120 caracteres.');
      if (photo && photo.indexOf('data:image/') !== 0) photo = '';
      u.name = name; u.handle = handle; u.bio = bio; u.photo = photo;
      lsSet('gnon.users', us);
      G.refresh();
      return Promise.resolve({ ok: true });
    }
  };

  // ================= biblioteca (IndexedDB) =================
  var cache = [], dbp = null, memTracks = [];
  function open() {
    if (dbp) return dbp;
    dbp = new Promise(function (res, rej) {
      if (!window.indexedDB) return rej(new Error('sem IndexedDB'));
      var r = indexedDB.open('gnon', 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('tracks', { keyPath: 'id' }); };
      r.onsuccess = function () { res(r.result); };
      r.onerror = function () { rej(r.error); };
    });
    return dbp;
  }
  function run(mode, fn) {
    return open().then(function (db) {
      return new Promise(function (res, rej) {
        var t = db.transaction('tracks', mode), req = fn(t.objectStore('tracks'));
        t.oncomplete = function () { res(req ? req.result : undefined); };
        t.onerror = function () { rej(t.error); };
        t.onabort = function () { rej(t.error); };
      });
    });
  }
  function dbAll() { return run('readonly', function (s) { return s.getAll(); }).catch(function () { return memTracks.slice(); }); }
  function dbPut(t) { return run('readwrite', function (s) { return s.put(t); }).catch(function () { memTracks = memTracks.filter(function (x) { return x.id !== t.id; }); memTracks.push(t); }); }
  function dbDel(id) { return run('readwrite', function (s) { return s.delete(id); }).catch(function () { memTracks = memTracks.filter(function (x) { return x.id !== id; }); }); }

  var COVER = {
    Trap: { ty: 'moon', bg: '#1D1D24', fg: '#D4FF3A' }, Funk: { ty: 'bars', bg: '#F5F5F7', fg: '#050507' },
    Sertanejo: { ty: 'dots', bg: '#8B5CF6', fg: '#D4FF3A' }, Pagode: { ty: 'stripes', bg: '#FF8A65', fg: '#050507' },
    Pop: { ty: 'sun', bg: '#D4FF3A', fg: '#050507' }, MPB: { ty: 'ring', bg: '#7CC4FF', fg: '#0A0A0C' },
    Rock: { ty: 'twin', bg: '#050507', fg: '#7CC4FF', fg2: '#D4FF3A' }, Gospel: { ty: 'arch', bg: '#B9A2FF', fg: '#050507' }
  };
  svc.loadTracks = function () {
    var u = svc.auth.user();
    cache.forEach(function (t) { if (t.url) URL.revokeObjectURL(t.url); });
    if (!u) { cache = []; G.refresh(); return Promise.resolve(); }
    return dbAll().then(function (all) {
      cache = all.filter(function (t) { return t.user === u.email; }).sort(function (a, b) { return b.created - a.created; });
      cache.forEach(function (t) { t.url = URL.createObjectURL(t.audio); });
      G.refresh();
    });
  };
  svc.userTracks = function () { return cache; };
  svc.cover = function (style) { return COVER[style] || COVER.Pop; };
  svc.saveTrack = function (t) {
    var u = svc.auth.user();
    var rec = { id: 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), user: u.email, created: Date.now(), vis: 'priv' };
    for (var k in t) rec[k] = t[k];
    rec.url = URL.createObjectURL(rec.audio);
    cache.unshift(rec);
    G.refresh();
    var stored = {}; for (var k2 in rec) if (k2 !== 'url') stored[k2] = rec[k2];
    return dbPut(stored).then(function () { return rec; });
  };
  function persist(t) { var s = {}; for (var k in t) if (k !== 'url') s[k] = t[k]; return dbPut(s); }
  svc.setVis = function (id, vis) { cache.forEach(function (t) { if (t.id === id) { t.vis = vis; persist(t); } }); G.refresh(); };
  svc.deleteTrack = function (id) {
    cache = cache.filter(function (t) { if (t.id === id) { svc.audio.release(t.url); URL.revokeObjectURL(t.url); } return t.id !== id; });
    G.refresh(); return dbDel(id);
  };
  svc.clearMine = function () { var ids = cache.map(function (t) { return t.id; }); return Promise.all(ids.map(function (i) { return svc.deleteTrack(i); })); };

  // ================= player de áudio (compartilhado entre telas) =================
  var el = new Audio(), ended = false;
  el.preload = 'auto';
  el.addEventListener('ended', function () { ended = true; });
  svc.audio = {
    sync: function (url, playing, repeat) {
      if (url && url.indexOf('demo:') === 0) { url = svc.demoUrl(url.slice(5)); el.loop = true; } else el.loop = !!repeat;
      if (!url) { if (!el.paused) el.pause(); return; }
      if (el._u !== url) { el._u = url; el.src = url; ended = false; }
      if (playing) { if (el.paused && !ended) { var p = el.play(); if (p && p.catch) p.catch(function () {}); } }
      else if (!el.paused) el.pause();
    },
    release: function (url) { if (el._u === url) { el.pause(); el.removeAttribute('src'); el._u = null; } },
    time: function () { return el.currentTime || 0; },
    duration: function () { return isFinite(el.duration) ? el.duration : 0; },
    ended: function () { return ended; }
  };

  // ================= base musical sintetizada =================
  function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function nb(c) {
    if (c._nb) return c._nb;
    var b = c.createBuffer(1, c.sampleRate, c.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    return (c._nb = b);
  }
  function tone(c, d, t, f, len, v, type, lp, atk) {
    var o = c.createOscillator(), g = c.createGain(), n = o;
    o.type = type || 'sine'; o.frequency.value = f;
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + (atk || 0.01)); g.gain.exponentialRampToValueAtTime(0.0008, t + len);
    if (lp) { var fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = lp; o.connect(fl); n = fl; }
    n.connect(g); g.connect(d); o.start(t); o.stop(t + len + 0.03);
  }
  function noise(c, d, t, len, type, freq, v, q) {
    var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = nb(c); f.type = type; f.frequency.value = freq; if (q) f.Q.value = q;
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0008, t + len);
    s.connect(f); f.connect(g); g.connect(d); s.start(t, Math.random() * 0.4); s.stop(t + len + 0.03);
  }
  function kick(c, d, t, v) {
    var o = c.createOscillator(), g = c.createGain();
    o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.12);
    g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.32);
    o.connect(g); g.connect(d); o.start(t); o.stop(t + 0.34);
  }
  function snare(c, d, t, v) { noise(c, d, t, 0.16, 'bandpass', 1900, v, 0.8); tone(c, d, t, 190, 0.1, v * 0.5, 'triangle'); }
  function shaper() { var s = new Float32Array(257); for (var i = 0; i < 257; i++) { var x = i / 128 - 1; s[i] = Math.tanh(x * 3.2); } return s; }

  // k=bumbo s=caixa h=chimbal o=chimbal aberto  ch=acordes  cs=passos dos acordes  ct=tipo  bs=passos do baixo  bt=tipo do baixo  sv=volume da caixa
  var STY = {
    Trap:      { bpm: 140, k: [0, 6, 10], s: [8], h: [0, 2, 4, 6, 8, 10, 12, 13, 14, 15], o: [], ch: [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], cs: [0], ct: 'pad', bs: [0, 10], bt: '808' },
    Funk:      { bpm: 130, k: [0, 3, 6, 10, 12], s: [4, 12], h: [0, 2, 4, 6, 8, 10, 12, 14], o: [], ch: [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [57, 60, 64, 67]], cs: [0, 3, 6, 10], ct: 'pluck', bs: [0, 3, 6, 10, 12], bt: 'bass', sv: 0.4 },
    Sertanejo: { bpm: 92, k: [0, 8], s: [4, 12], h: [2, 6, 10, 14], o: [], ch: [[55, 59, 62, 67], [50, 54, 57, 62], [52, 55, 59, 64], [48, 52, 55, 60]], cs: [0, 3, 6, 8, 10, 12], ct: 'strum', bs: [0, 8], bt: 'bass', sv: 0.35 },
    Pagode:    { bpm: 100, k: [0, 6, 8, 14], s: [4, 12], h: [0, 3, 6, 8, 11, 14], o: [], ch: [[48, 52, 55, 59], [53, 57, 60, 64], [55, 59, 62, 65], [48, 52, 55, 59]], cs: [0, 6, 10], ct: 'strum', bs: [0, 6, 8, 14], bt: 'bass', sv: 0.3 },
    Pop:       { bpm: 112, k: [0, 4, 8, 12], s: [4, 12], h: [2, 6, 10, 14], o: [2, 6, 10, 14], ch: [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]], cs: [0, 2, 4, 6, 8, 10, 12, 14], ct: 'pluck', bs: [0, 3, 6, 8, 11, 14], bt: 'bass' },
    MPB:       { bpm: 86, k: [0, 7, 10], s: [4, 12], h: [0, 3, 6, 8, 11, 14], o: [], ch: [[50, 53, 57, 60], [43, 47, 50, 53], [48, 52, 55, 59], [45, 48, 52, 55]], cs: [0, 6, 10], ct: 'strum', bs: [0, 6, 8, 14], bt: 'bass', sv: 0.22 },
    Rock:      { bpm: 124, k: [0, 6, 8, 10], s: [4, 12], h: [0, 2, 4, 6, 8, 10, 12, 14], o: [14], ch: [[52, 59, 64], [48, 55, 60], [55, 62, 67], [50, 57, 62]], cs: [0, 2, 4, 6, 8, 10, 12, 14], ct: 'dist', bs: [0, 2, 4, 6, 8, 10, 12, 14], bt: 'bass' },
    Gospel:    { bpm: 78, k: [0, 8], s: [4, 12], h: [0, 4, 8, 12], o: [], ch: [[48, 52, 55, 60], [53, 57, 60, 65], [55, 59, 62, 67], [57, 60, 64, 69]], cs: [0, 8], ct: 'piano', bs: [0], bt: 'bass', sv: 0.25 }
  };
  svc.styles = Object.keys(STY);
  svc.bpm = function (s) { return (STY[s] || STY.Pop).bpm; };

  function scheduleBar(c, d, t0, cfg, bi) {
    var step = 60 / cfg.bpm / 4, ch = cfg.ch[bi % cfg.ch.length], sv = cfg.sv || 0.5, i, t;
    var has = function (arr, s) { return arr.indexOf(s) >= 0; };
    var dist = null;
    if (cfg.ct === 'dist') { dist = c.createWaveShaper(); dist.curve = shaper(); var gg = c.createGain(); gg.gain.value = 0.35; dist.connect(gg); gg.connect(d); }  // um só distorcedor por compasso
    for (i = 0; i < 16; i++) {
      t = t0 + i * step;
      if (has(cfg.k, i)) kick(c, d, t, 0.9);
      if (has(cfg.s, i)) snare(c, d, t, sv);
      if (has(cfg.h, i)) noise(c, d, t, has(cfg.o, i) ? 0.12 : 0.04, 'highpass', 7500, i % 4 === 0 ? 0.16 : 0.09);
      if (has(cfg.bs, i)) {
        if (cfg.bt === '808') tone(c, d, t, mtof(ch[0] - 24), step * 3.2, 0.55, 'sine', 400, 0.005);
        else tone(c, d, t, mtof(ch[0] - 12), step * 1.8, 0.4, 'triangle', 700, 0.008);
      }
      if (has(cfg.cs, i)) {
        var k;
        if (cfg.ct === 'pad') { if (i === 0) for (k = 0; k < ch.length; k++) tone(c, d, t, mtof(ch[k]), step * 15, 0.045, 'sawtooth', 1100, 0.18); }
        else if (cfg.ct === 'pluck') tone(c, d, t, mtof(ch[(i / 2) % ch.length | 0] + 12), step * 2.6, 0.13, 'triangle', 3200, 0.006);
        else if (cfg.ct === 'strum') for (k = 0; k < ch.length; k++) tone(c, d, t + k * 0.014, mtof(ch[k]), 0.7, 0.07, 'triangle', 2600, 0.006);
        else if (cfg.ct === 'piano') for (k = 0; k < ch.length; k++) { tone(c, d, t, mtof(ch[k]), 1.6, 0.06, 'triangle', 2400, 0.01); tone(c, d, t, mtof(ch[k] + 12), 1.0, 0.025, 'sine'); }
        else if (cfg.ct === 'dist') {
          [ch[0], ch[1]].forEach(function (m) { tone(c, dist, t, mtof(m), step * 1.9, 0.12, 'sawtooth', 2600, 0.004); });
        }
      }
    }
  }

  // ================= gravação ao vivo, tocando a base =================
  var AC = window.AudioContext || window.webkitAudioContext;
  svc.canRecord = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && AC);
  var live = null, MAXSEC = 75;

  svc.engine = {
    begin: function (style, cb) {
      var cfg = STY[style] || STY.Pop, md = navigator.mediaDevices, ctx0;
      // o contexto de áudio nasce AGORA, dentro do toque do usuário: iPhone/Safari e Chrome travam o som se for criado depois do aviso do microfone
      try { ctx0 = new AC(); if (ctx0.resume) { var rp = ctx0.resume(); if (rp && rp.catch) rp.catch(function () {}); } } catch (e) { return Promise.reject(e); }
      var raw = { audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 } };
      var ask = md.getUserMedia(raw).catch(function (e) {
        if (e && (e.name === 'OverconstrainedError' || e.name === 'ConstraintNotSatisfiedError' || e.name === 'TypeError')) return md.getUserMedia({ audio: true });
        throw e;
      });
      return ask.then(function (stream) {
        var ctx = ctx0, fail = function (name) {
          try { stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {}
          try { ctx.close(); } catch (e) {}
          var er = new Error(name); er.name = name; throw er;
        };
        var tr = stream.getAudioTracks()[0], st = tr && tr.getSettings ? tr.getSettings() : {};
        if (!tr) fail('NotFoundError');
        if (st.sampleRate && Math.abs(st.sampleRate - ctx.sampleRate) > 1 && /Firefox/i.test(navigator.userAgent)) {
          // o Firefox só liga o microfone a um contexto com a mesma taxa de amostragem
          try { ctx.close(); } catch (e) {}
          try { ctx = new AC({ sampleRate: st.sampleRate }); } catch (e) { ctx = new AC(); }
        }
        var go = ctx.state === 'running' ? Promise.resolve() : Promise.race([
          ctx.resume(), new Promise(function (_, no) { setTimeout(function () { no(new Error('travou')); }, 2500); })
        ]);
        var chain = go.then(function () { if (ctx.state !== 'running') throw new Error('travou'); }).catch(function () { fail('AudioBlocked'); }).then(function () {
          var step = 60 / cfg.bpm / 4, bar = step * 16;
          var master = ctx.createGain(); master.gain.value = 0.55; master.connect(ctx.destination);
          var src = ctx.createMediaStreamSource(stream), an = ctx.createAnalyser(); an.fftSize = 1024; src.connect(an);
          var sp = ctx.createScriptProcessor(2048, 1, 1), mute = ctx.createGain(); mute.gain.value = 0; src.connect(sp); sp.connect(mute); mute.connect(ctx.destination);
          var t0 = ctx.currentTime + 0.25, tRec = t0 + bar, chunks = [], got = 0, recording = false, nextBar = 0, sent = -1, startedCb = false, stalled = false;
          var buf = new Float32Array(an.fftSize), wall0 = Date.now();
          var pump = function () {
            if (ctx.state === 'suspended' && ctx.resume) ctx.resume();
            while (t0 + nextBar * bar < ctx.currentTime + 0.4) { scheduleBar(ctx, master, t0 + nextBar * bar, cfg, nextBar); nextBar++; }
            var now = ctx.currentTime;
            if (now < tRec) { var n = Math.floor((now - t0) / (bar / 4)); if (n >= 0 && n < 4 && n !== sent) { sent = n; cb.onCount && cb.onCount(4 - n); } }
            else if (!startedCb) { startedCb = true; cb.onRecording && cb.onRecording(); }
            if (recording && got / ctx.sampleRate >= MAXSEC) { cb.onLimit && cb.onLimit(); }
            if (!stalled) {
              if (Date.now() - wall0 > 3000 && now < 0.1) { stalled = true; cb.onStall && cb.onStall('audio'); }
              else if (startedCb && got === 0 && now > tRec + 1.6) { stalled = true; cb.onStall && cb.onStall('mic'); }
            }
          };
          sp.onaudioprocess = function (e) {
            if (!recording) { if (ctx.currentTime >= tRec) recording = true; else return; }
            var d = e.inputBuffer.getChannelData(0); chunks.push(new Float32Array(d)); got += d.length;
          };
          var timer = setInterval(pump, 60); pump();
          live = {
            ctx: ctx, stream: stream, timer: timer, sp: sp, an: an, buf: buf, cfg: cfg, style: style,
            level: function () { an.getFloatTimeDomainData(buf); var s = 0; for (var i = 0; i < buf.length; i++) s += buf[i] * buf[i]; return Math.min(1, Math.sqrt(s / buf.length) * 4); },
            secs: function () { return got / ctx.sampleRate; },
            chunks: chunks, sr: ctx.sampleRate
          };
          return true;
        });
        return chain.catch(function (e) {
          if (live && live.stream === stream) svc.engine._stop();
          else { try { stream.getTracks().forEach(function (t) { t.stop(); }); } catch (x) {} try { ctx.close(); } catch (x) {} }
          throw e;
        });
      }, function (e) { try { ctx0.close(); } catch (x) {} throw e; });
    },
    level: function () { return live ? live.level() : 0; },
    secs: function () { return live ? live.secs() : 0; },
    _stop: function () {
      if (!live) return null;
      var l = live; live = null;
      clearInterval(l.timer); l.sp.onaudioprocess = null;
      try { l.stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {}
      try { l.ctx.close(); } catch (e) {}
      return l;
    },
    cancel: function () { svc.engine._stop(); },
    finish: function () {
      var l = svc.engine._stop(); if (!l) return null;
      var n = 0, i; l.chunks.forEach(function (c) { n += c.length; });
      var pcm = new Float32Array(n), o = 0;
      l.chunks.forEach(function (c) { pcm.set(c, o); o += c.length; });
      var pk = 0, ss = 0, a;
      for (i = 0; i < n; i++) { a = pcm[i] < 0 ? -pcm[i] : pcm[i]; if (a > pk) pk = a; ss += a * a; }
      return { pcm: pcm, sr: l.sr, style: l.style, seconds: n / l.sr, peak: pk, rms: n ? Math.sqrt(ss / n) : 0 };
    }
  };

  // ================= mixagem final (voz + base) e WAV =================
  function wav(L, R, sr) {
    var n = L.length, buf = new ArrayBuffer(44 + n * 4), v = new DataView(buf), i, o = 44;
    var w = function (p, s) { for (var k = 0; k < s.length; k++) v.setUint8(p + k, s.charCodeAt(k)); };
    w(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); w(8, 'WAVE'); w(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
    v.setUint32(24, sr, true); v.setUint32(28, sr * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 4, true);
    for (i = 0; i < n; i++) {
      var a = Math.max(-1, Math.min(1, L[i])), b = Math.max(-1, Math.min(1, R[i]));
      v.setInt16(o, a < 0 ? a * 0x8000 : a * 0x7fff, true); v.setInt16(o + 2, b < 0 ? b * 0x8000 : b * 0x7fff, true); o += 4;
    }
    return new Blob([buf], { type: 'audio/wav' });
  }
  function impulse(c, secs) {
    var len = Math.floor(c.sampleRate * secs), b = c.createBuffer(2, len, c.sampleRate);
    for (var ch = 0; ch < 2; ch++) { var d = b.getChannelData(ch); for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.4); }
    return b;
  }
  svc.render = function (take) {
    var OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    var cfg = STY[take.style] || STY.Pop, step = 60 / cfg.bpm / 4, bar = step * 16, sr = 44100;
    var total = take.seconds + 2.2, oc = new OAC(2, Math.ceil(total * sr), sr), i;
    var lim = oc.createDynamicsCompressor(); lim.threshold.value = -8; lim.ratio.value = 12; lim.attack.value = 0.003; lim.release.value = 0.12; lim.connect(oc.destination);
    var master = oc.createGain(); master.gain.value = 1; master.connect(lim);
    var beat = oc.createGain(); beat.gain.setValueAtTime(0.5, 0); beat.gain.setValueAtTime(0.5, Math.max(0, total - 1.8)); beat.gain.linearRampToValueAtTime(0, total); beat.connect(master);
    for (i = 0; i < Math.ceil(total / bar); i++) scheduleBar(oc, beat, i * bar, cfg, i);
    var buf = oc.createBuffer(1, take.pcm.length, take.sr); buf.copyToChannel(take.pcm, 0);
    var vs = oc.createBufferSource(); vs.buffer = buf;
    var hp = oc.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 90;
    var pk = oc.createBiquadFilter(); pk.type = 'peaking'; pk.frequency.value = 3200; pk.gain.value = 3; pk.Q.value = 0.9;
    var cp = oc.createDynamicsCompressor(); cp.threshold.value = -26; cp.ratio.value = 3.2; cp.attack.value = 0.006; cp.release.value = 0.18;
    var vg = oc.createGain(); vg.gain.value = take.rms > 0 ? Math.max(0.9, Math.min(16, 0.11 / take.rms)) : 1.7;
    var cv = oc.createConvolver(); cv.buffer = impulse(oc, 1.6); var wet = oc.createGain(); wet.gain.value = 0.26;
    vs.connect(hp); hp.connect(pk); pk.connect(cp); cp.connect(vg); vg.connect(master); vg.connect(cv); cv.connect(wet); wet.connect(master);
    vs.start(0);
    return oc.startRendering().then(function (out) {
      var L = out.getChannelData(0), R = out.getChannelData(1), pk2 = 0, k;
      for (k = 0; k < L.length; k++) { var a = Math.abs(L[k]), b = Math.abs(R[k]); if (a > pk2) pk2 = a; if (b > pk2) pk2 = b; }
      var g = pk2 > 0 ? 0.9 / pk2 : 1;
      for (k = 0; k < L.length; k++) { L[k] *= g; R[k] *= g; }
      return { blob: wav(L, R, sr), dur: total, peak: pk2 };
    });
  };

  // ================= bases de exemplo (faixas da comunidade, sem vocal) =================
  var demoCache = {}, demoBusy = {}, DEMOSTY = { 'R&B': 'MPB', 'Eletrônica': 'Pop' };
  svc.renderInstrumental = function (style) {
    var OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    var cfg = STY[style] || STY.Pop, bar = 60 / cfg.bpm * 4, sr = 44100, bars = 8, total = bar * bars;
    var oc = new OAC(2, Math.ceil(total * sr), sr), i;
    var lim = oc.createDynamicsCompressor(); lim.threshold.value = -8; lim.ratio.value = 12; lim.connect(oc.destination);
    var g = oc.createGain(); g.gain.value = 0.55; g.connect(lim);
    for (i = 0; i < bars; i++) scheduleBar(oc, g, i * bar, cfg, i);
    return oc.startRendering().then(function (out) { return wav(out.getChannelData(0), out.getChannelData(1), sr); });
  };
  svc.demoUrl = function (genre) {
    var key = DEMOSTY[genre] || genre; if (!STY[key]) key = 'Pop';
    if (demoCache[key]) return demoCache[key];
    if (!demoBusy[key]) {
      demoBusy[key] = true;
      svc.renderInstrumental(key).then(function (blob) { demoCache[key] = URL.createObjectURL(blob); G.refresh(); }).catch(function () { demoBusy[key] = false; });
    }
    return null;
  };

  // ================= tracks para o player =================
  svc.allTracks = function (demo) {
    var u = cache.map(function (t) {
      var c = svc.cover(t.style);
      return { t: t.title, a: svc.auth.user() ? svc.auth.user().name : '', g: t.style, d: Math.max(1, Math.round(t.dur)), ty: c.ty, bg: c.bg, fg: c.fg, fg2: c.fg2, audio: t.url, uid: t.id };
    });
    return demo.concat(u);
  };

  svc.init = function () { return svc.loadTracks().catch(function () {}); };
})();
