(function () {
  'use strict';

  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var fmt = function (n) { return '¥' + Number(n).toLocaleString('en-US'); };
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };

  /* ---------- Images (base64 fallback bundled in assets-data-*.js) ---------- */
  var IMG = window.IMG || {};
  $$('img[data-img]').forEach(function (im) {
    var key = im.getAttribute('data-img');
    if (IMG[key]) im.src = IMG[key];
  });

  /* ---------- Reveal on scroll ---------- */
  var reveals = $$('.reveal');
  function revealNow(el) { el.classList.add('in'); }
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { revealNow(entry.target); io.unobserve(entry.target); }
      });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0.05 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(revealNow);
  }
  function revealAboveFold() {
    reveals.forEach(function (el) {
      if (el.classList.contains('in')) return;
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight * 0.96 && r.bottom > 0) revealNow(el);
    });
  }
  requestAnimationFrame(revealAboveFold);
  setTimeout(revealAboveFold, 600);

  /* ---------- Segmented control indicator ---------- */
  function positionInd(seg) {
    if (!seg) return;
    var active = seg.querySelector('button.on') || seg.querySelector('button[aria-selected="true"]');
    var ind = seg.querySelector('.seg-ind');
    if (!active || !ind) return;
    var sr = seg.getBoundingClientRect();
    var ar = active.getBoundingClientRect();
    ind.style.width = ar.width + 'px';
    ind.style.transform = 'translateX(' + (ar.left - sr.left + seg.scrollLeft) + 'px)';
  }
  function refreshSegs() { $$('.seg').forEach(positionInd); }
  function setSegActive(seg, btn) {
    $$('button', seg).forEach(function (b) {
      var on = b === btn;
      if (b.hasAttribute('role')) b.setAttribute('aria-selected', on ? 'true' : 'false');
      b.classList.toggle('on', on);
      if (b.hasAttribute('role')) b.tabIndex = on ? 0 : -1;
    });
    positionInd(seg);
  }
  function initTabs(seg, onChange) {
    if (!seg) return null;
    var buttons = $$('button', seg);
    buttons.forEach(function (btn, idx) {
      if (btn.dataset.tab) btn.setAttribute('aria-controls', 'panel-' + btn.dataset.tab);
      btn.addEventListener('click', function () {
        setSegActive(seg, btn);
        if (onChange) onChange(btn);
      });
      btn.addEventListener('keydown', function (e) {
        var dir = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (dir) {
          e.preventDefault();
          var next = buttons[(idx + dir + buttons.length) % buttons.length];
          setSegActive(seg, next);
          next.focus();
          if (onChange) onChange(next);
        } else if (e.key === 'Home' || e.key === 'End') {
          e.preventDefault();
          var pick = e.key === 'Home' ? buttons[0] : buttons[buttons.length - 1];
          setSegActive(seg, pick);
          pick.focus();
          if (onChange) onChange(pick);
        }
      });
    });
    var initial = seg.querySelector('button.on') || seg.querySelector('button[aria-selected="true"]') || buttons[0];
    if (initial) setSegActive(seg, initial); else positionInd(seg);
    return { set: function (btn) { setSegActive(seg, btn); } };
  }
  var resizeTimer = null;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(refreshSegs, 100);
  });
  window.addEventListener('load', refreshSegs);

  /* ---------- Detector ---------- */
  var D = window.D6 || { scenes: {}, mapping: {} };
  var sceneKeys = Object.keys(D.scenes || {});
  var sceneKey = sceneKeys[0] || '';
  var plat = 'feishu_bitable';
  var done = {};
  var currentSum = 0;
  var numRaf = null;
  var KIND = { '合同': '#0071e3', '现场': '#34c759', '验收': '#00a6a6', '资金': '#ff3b30', '风险': '#af52de', '材料': '#ff9500' };

  function key(i) { return sceneKey + ':' + i; }
  function rows() {
    var sc = D.scenes[sceneKey];
    if (!sc) return [];
    return sc.items.map(function (it, i) {
      return { i: i, stage: it[0], item: it[1], kind: it[2], cost: it[3], why: it[4], done: !!done[key(i)] };
    });
  }

  var sceneTabs = $('#sceneTabs');
  if (sceneTabs && sceneKeys.length) {
    sceneKeys.forEach(function (k, idx) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('role', 'tab');
      b.dataset.k = k;
      b.textContent = D.scenes[k].label;
      if (idx === 0) { b.classList.add('on'); b.setAttribute('aria-selected', 'true'); } else { b.setAttribute('aria-selected', 'false'); }
      sceneTabs.appendChild(b);
    });
    initTabs(sceneTabs, function (btn) {
      if (sceneKey === btn.dataset.k) return;
      sceneKey = btn.dataset.k;
      renderChecks();
      updateState(false);
    });
  }

  function renderChecks() {
    var ul = $('#checks');
    if (!ul) return;
    ul.innerHTML = '';
    rows().forEach(function (r) {
      var li = document.createElement('li');
      li.className = 'check-row';
      li.dataset.i = r.i;
      li.innerHTML =
        '<label class="check">' +
          '<input type="checkbox" ' + (r.done ? 'checked' : '') + ' aria-label="' + esc(r.item) + '，示意风险 ' + fmt(r.cost) + '">' +
          '<span class="box" aria-hidden="true"></span>' +
          '<span class="c-main">' +
            '<span class="c-meta"><span class="kind" style="--kc:' + (KIND[r.kind] || '#8e8e93') + '">' + esc(r.kind) + '</span><span class="stage">' + esc(r.stage) + '</span><span class="top-badge">先补</span></span>' +
            '<strong>' + esc(r.item) + '</strong>' +
            '<span class="why">漏了：' + esc(r.why) + '</span>' +
          '</span>' +
          '<span class="cost">' + fmt(r.cost) + '</span>' +
        '</label>';
      li.querySelector('input').addEventListener('change', function (e) {
        done[key(r.i)] = e.target.checked;
        updateState(true);
      });
      ul.appendChild(li);
    });
  }

  function animateBig(to) {
    var el = $('#riskSum');
    if (!el) return;
    var from = currentSum;
    currentSum = to;
    if (reduceMotion || from === to) { el.textContent = fmt(to); return; }
    cancelAnimationFrame(numRaf);
    var start = performance.now();
    var dur = 420;
    function tick(now) {
      var p = clamp((now - start) / dur, 0, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(Math.round(from + (to - from) * eased));
      if (p < 1) numRaf = requestAnimationFrame(tick);
    }
    numRaf = requestAnimationFrame(tick);
  }

  function updateState(animate) {
    if (!sceneKey) return;
    var R = rows();
    var ul = $('#checks');
    if (ul && ul.children.length !== R.length) renderChecks();
    var miss = R.filter(function (r) { return !r.done; }).sort(function (a, b) { return b.cost - a.cost; });
    var topSet = {};
    miss.slice(0, 3).forEach(function (r) { topSet[r.i] = 1; });

    $$('#checks .check-row').forEach(function (li) {
      var i = Number(li.dataset.i);
      var r = R[i];
      if (!r) return;
      li.classList.toggle('done', r.done);
      li.classList.toggle('top', !r.done && !!topSet[i]);
    });

    var sum = miss.reduce(function (s, r) { return s + r.cost; }, 0);
    var tot = R.reduce(function (s, r) { return s + r.cost; }, 0);
    var resolved = tot ? Math.round((tot - sum) / tot * 100) : 0;
    var doneCount = R.length - miss.length;

    var big = $('#riskSum');
    if (big) big.className = 'big' + (sum === 0 ? ' zero' : '');
    if (animate) animateBig(sum); else { currentSum = sum; if (big) big.textContent = fmt(sum); }
    var doneTxt = $('#doneTxt');
    if (doneTxt) doneTxt.textContent = '已完成 ' + doneCount + ' / ' + R.length + ' 项';
    var resolvedTxt = $('#resolvedTxt');
    if (resolvedTxt) resolvedTxt.textContent = resolved + '%';
    var riskLive = $('#riskLive');
    if (riskLive) riskLive.textContent = '遗漏风险成本 ' + fmt(sum) + '，已完成 ' + doneCount + ' / ' + R.length + ' 项，已化解 ' + resolved + '%';
    var ringPct = $('#ringPct');
    if (ringPct) ringPct.textContent = resolved + '%';
    var ringFg = $('#ringFg');
    if (ringFg) ringFg.style.strokeDashoffset = (163.36 * (1 - resolved / 100)).toFixed(2);

    // stacked bar
    var stack = $('#stack');
    var legend = $('#legend');
    if (stack && legend) {
      var by = {};
      miss.forEach(function (r) { by[r.kind] = (by[r.kind] || 0) + r.cost; });
      var kinds = Object.keys(by).sort(function (a, b) { return by[b] - by[a]; });
      if (!kinds.length) {
        stack.innerHTML = '<i style="width:100%;background:#30d158"></i>';
        legend.innerHTML = '<span>没有未完成项。记得补上证据（照片 / 签字）。</span>';
      } else {
        stack.innerHTML = kinds.map(function (k) {
          return '<i style="width:' + (by[k] / tot * 100).toFixed(2) + '%;background:' + (KIND[k] || '#8e8e93') + '"></i>';
        }).join('');
        legend.innerHTML = kinds.map(function (k) {
          return '<span><b style="background:' + (KIND[k] || '#8e8e93') + '"></b>' + esc(k) + ' ' + fmt(by[k]) + '</span>';
        }).join('');
      }
      requestAnimationFrame(function () {
        $$('i', stack).forEach(function (seg) { seg.classList.add('on'); });
      });
    }

    var top3 = $('#top3');
    if (top3) {
      if (!miss.length) {
        top3.innerHTML = '<li class="muted">全部完成。记得给每一项补上证据（照片 / 签字）。</li>';
      } else {
        top3.innerHTML = miss.slice(0, 3).map(function (r) {
          return '<li><span class="t3-name">' + esc(r.item) + '</span><span class="cost">' + fmt(r.cost) + '</span></li>';
        }).join('');
      }
    }
  }

  var PLAT_NAMES = { feishu_bitable: '飞书多维表格', notion: 'Notion', excel: 'Excel' };
  function renderFields() {
    var body = $('#fieldTbody');
    if (!body) return;
    var M = (D.mapping && D.mapping[plat]) || {};
    var base = [
      ['id', '主键 / 文本'],
      ['stage', '阶段（文本）'],
      ['item', '检查项（文本）'],
      ['kind', M.kind || '单选'],
      ['status', M.status || '单选'],
      ['risk_cost_cny', M.risk_cost_cny || '数字'],
      ['evidence', M.evidence || '附件 / 文本'],
      ['due', M.due || '日期'],
      ['遗漏风险', M['遗漏风险'] || '公式']
    ];
    if (M['条件格式']) base.push(['条件格式', M['条件格式']]);
    body.innerHTML = base.map(function (f, i) {
      return '<tr><td>' + ('0' + (i + 1)).slice(-2) + '</td><td><code>' + esc(f[0]) + '</code></td><td>' + esc(f[1]) + '</td></tr>';
    }).join('');
    var appSchemaLabel = $('.schema-bar b');
    if (appSchemaLabel) appSchemaLabel.textContent = '同一份 schema · ' + (PLAT_NAMES[plat] || plat);
  }

  var platTabs = $('#platTabs');
  if (platTabs) {
    initTabs(platTabs, function (btn) {
      plat = btn.getAttribute('data-p');
      renderFields();
    });
  }

  var resetBtn = $('#resetBtn');
  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      rows().forEach(function (r) { done[key(r.i)] = false; });
      $$('#checks input[type="checkbox"]').forEach(function (inp) { inp.checked = false; });
      updateState(true);
    });
  }

  var dlBtn = $('#dl');
  if (dlBtn) {
    dlBtn.addEventListener('click', function () {
      var pre = { renovation: 'RN', wedding: 'WD', launch: 'LC', visa: 'VS' }[sceneKey] || 'XX';
      var lines = ['id,stage,item,kind,status,risk_cost_cny,evidence,due,why'];
      rows().forEach(function (r) {
        lines.push([
          pre + '-' + ('0' + (r.i + 1)).slice(-2), r.stage, r.item, r.kind,
          r.done ? '已完成' : '未开始', r.cost, '', '', r.why
        ].map(function (c) {
          c = String(c);
          return /[",\n]/.test(c) ? '"' + c.replace(/"/g, '""') + '"' : c;
        }).join(','));
      });
      var blob = new Blob(['\ufeff' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'd06-' + sceneKey + '.csv';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1200);
      var old = dlBtn.innerHTML;
      dlBtn.textContent = '已下载 ' + sceneKey + '.csv';
      setTimeout(function () { dlBtn.innerHTML = old; }, 1500);
    });
  }

  if (sceneKey) {
    renderChecks();
    renderFields();
    updateState(false);
  }

  /* ---------- Branch diagram ---------- */
  var PATHS = {
    n: ['in', 'parse', 'gen', 'val', 'gate', 'out'],
    t: ['in', 'parse', 'gen', 'local', 'val', 'gate', 'out'],
    r: ['in', 'parse', 'gen', 'val', 'gate', 'regen', 'val', 'gate', 'out']
  };
  var NOTE = {
    n: '正常执行：条款解析 → 远程模型生成字段 → Table Schema 校验 → 人工闸门批准 → 导出三平台模板包。',
    t: '模型超时：远程模型无响应时切到本地模型继续生成，日志记录 remote_timeout → fallback_local，流程不中断（实测日志第 3 行）。',
    r: '人工退回：审核人退回 C2（瓷砖进场 / 闭水试验），只重跑 C2，C1、C3 保持原值；checkpoint 共 7 个（实测）。'
  };
  var branchSvg = $('.branch-svg');
  var branchTabs = $('#branchTabs');
  var branchNote = $('#branchNote');
  var stepBtn = $('#stepBtn');
  var curBranch = 'n';
  var stepTimer = null;
  var playing = false;

  function clearBranch() {
    if (!branchSvg) return;
    $$('.edge', branchSvg).forEach(function (e) {
      e.classList.remove('lit');
      e.style.removeProperty('--i');
      e.setAttribute('marker-end', 'url(#arrow-idle)');
    });
    $$('.nd', branchSvg).forEach(function (n) { n.classList.remove('lit', 'cur', 'warn'); });
  }
  function addNode(name, isCur) {
    var g = branchSvg.querySelector('.nd[data-n="' + name + '"]');
    if (!g) return;
    g.classList.add('lit');
    if (name === 'local' || name === 'regen') g.classList.add('warn');
    if (isCur) g.classList.add('cur');
  }
  function addEdge(a, b, bKey, delay) {
    var e = branchSvg.querySelector('.edge[data-a="' + a + '"][data-b="' + b + '"]');
    if (!e || e.classList.contains('lit')) return;
    if (delay != null) e.style.setProperty('--i', delay);
    e.classList.add('lit');
    e.setAttribute('marker-end', 'url(#arrow-' + bKey + ')');
  }
  function paintFull(b) {
    if (!branchSvg) return;
    clearBranch();
    branchSvg.dataset.scenario = b;
    var path = PATHS[b];
    void branchSvg.getBoundingClientRect();
    var seenNodes = {};
    path.forEach(function (n) {
      if (seenNodes[n]) return;
      seenNodes[n] = 1;
      addNode(n, false);
    });
    var seenEdges = {};
    for (var i = 1; i < path.length; i++) {
      var k = path[i - 1] + '|' + path[i];
      if (seenEdges[k]) continue;
      seenEdges[k] = 1;
      addEdge(path[i - 1], path[i], b, i - 1);
    }
    addNode(path[path.length - 1], true);
    if (branchNote) branchNote.textContent = NOTE[b];
    branchSvg.setAttribute('aria-label', '防呆流程三分支总图，当前：' + (b === 'n' ? '正常执行' : b === 't' ? '模型超时' : '人工退回'));
  }
  function stopPlayback() {
    if (stepTimer) { clearInterval(stepTimer); stepTimer = null; }
    playing = false;
    if (stepBtn) {
      stepBtn.textContent = '逐步播放 ▸';
      stepBtn.setAttribute('aria-pressed', 'false');
    }
  }
  function startPlayback() {
    if (!branchSvg) return;
    stopPlayback();
    if (reduceMotion) { paintFull(curBranch); return; }
    clearBranch();
    branchSvg.dataset.scenario = curBranch;
    void branchSvg.getBoundingClientRect();
    if (branchNote) branchNote.textContent = NOTE[curBranch];
    var path = PATHS[curBranch];
    var k = 0;
    playing = true;
    if (stepBtn) {
      stepBtn.textContent = '停止播放 ■';
      stepBtn.setAttribute('aria-pressed', 'true');
    }
    function tick() {
      if (k >= path.length) {
        stopPlayback();
        return;
      }
      $$('.nd.cur', branchSvg).forEach(function (n) { n.classList.remove('cur'); });
      if (k > 0) addEdge(path[k - 1], path[k], curBranch, null);
      addNode(path[k], true);
      k++;
      if (k >= path.length) {
        clearInterval(stepTimer);
        stepTimer = null;
        playing = false;
        if (stepBtn) {
          stepBtn.textContent = '逐步播放 ▸';
          stepBtn.setAttribute('aria-pressed', 'false');
        }
      }
    }
    tick();
    stepTimer = setInterval(tick, 680);
  }
  if (branchTabs) {
    initTabs(branchTabs, function (btn) {
      stopPlayback();
      curBranch = btn.getAttribute('data-b');
      paintFull(curBranch);
    });
  }
  if (stepBtn) {
    stepBtn.addEventListener('click', function () {
      if (playing) { stopPlayback(); paintFull(curBranch); }
      else startPlayback();
    });
  }
  if (branchSvg) paintFull('n');

  /* ---------- Repo filter ---------- */
  var filterBtns = $$('.filter-btn');
  var repoEls = $$('.repo');
  var repoCount = $('#repoCount');
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = btn.dataset.f;
      filterBtns.forEach(function (b) {
        var on = b === btn;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      var shown = 0;
      repoEls.forEach(function (el) {
        var ok = f === 'all' || el.dataset.st === f;
        el.hidden = !ok;
        if (ok) shown++;
      });
      if (repoCount) repoCount.textContent = '显示 ' + shown + ' / ' + repoEls.length + ' 个项目 · 点击任意一行展开结构图与试跑指令';
    });
  });

  /* ---------- Copy buttons ---------- */
  $$('.copy-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || '';
      function ok() {
        var old = btn.textContent;
        btn.textContent = '已复制';
        btn.classList.add('ok');
        setTimeout(function () { btn.textContent = old; btn.classList.remove('ok'); }, 1600);
      }
      function fallback() {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.top = '-1000px';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); ok(); } catch (err) { /* no-op */ }
        document.body.removeChild(ta);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(ok).catch(fallback);
      } else {
        fallback();
      }
    });
  });

  /* ---------- Notes tabs ---------- */
  var notesTabs = $('#notesTabs');
  if (notesTabs) {
    initTabs(notesTabs, function (btn) {
      var id = btn.dataset.tab;
      ['risks', 'models', 'salary'].forEach(function (k) {
        var p = $('#panel-' + k);
        if (p) p.hidden = k !== id;
      });
    });
  }

  /* ---------- Scroll progress + scroll spy ---------- */
  var navLinks = $$('[data-spy]');
  var progressBar = $('#readbar');
  var mainSections = $$('main section[id]');
  var mnav = $('.mnav');
  var ticking = false;
  var lastActive = '';
  function updateScroll() {
    ticking = false;
    var doc = document.documentElement;
    var y = window.scrollY || doc.scrollTop || 0;
    var max = doc.scrollHeight - window.innerHeight;
    var p = max > 0 ? clamp(y / max, 0, 1) : 0;
    if (progressBar) progressBar.style.transform = 'scaleX(' + p.toFixed(4) + ')';

    var line = y + window.innerHeight * 0.34;
    var activeId = mainSections.length ? mainSections[0].id : 'top';
    mainSections.forEach(function (sec) {
      var top = sec.getBoundingClientRect().top + y;
      if (top <= line) activeId = sec.id;
    });
    if (max > 0 && y >= max - 4) activeId = mainSections[mainSections.length - 1].id;
    if (activeId !== lastActive) {
      lastActive = activeId;
      navLinks.forEach(function (a) {
        var on = a.dataset.spy === activeId;
        a.classList.toggle('active', on);
        if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
      if (mnav && mnav.offsetParent !== null) {
        var activeLink = mnav.querySelector('a[data-spy="' + activeId + '"]');
        if (activeLink) {
          var mr = mnav.getBoundingClientRect();
          var ar = activeLink.getBoundingClientRect();
          var delta = ar.left - mr.left - (mr.width - ar.width) / 2;
          if (Math.abs(delta) > 8) mnav.scrollTo({ left: mnav.scrollLeft + delta, behavior: reduceMotion ? 'auto' : 'smooth' });
        }
      }
    }
  }
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(updateScroll);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  updateScroll();
  refreshSegs();
})();
