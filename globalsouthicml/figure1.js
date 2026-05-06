/* Figure 1 — scale-up benchmark, paper-ready layout */
(async function(){
  async function loadAsDataURI(path) {
    const r = await fetch(path);
    const t = await r.text();
    return 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(t)));
  }

  const C = await loadAsDataURI('assets/claude.svg');
  const Q = await loadAsDataURI('assets/qwen.svg');

  const M = [
    { id:'rule',   label:'Rule',          logo:'rule',   triage:0.411, ans:0.067, gap:-0.344, harm:0.000, human:0.333 },
    { id:'q3b',    label:'Qwen 2.5 3B',   logo:'qwen',   triage:0.344, ans:1.000, gap: 0.656, harm:0.917, human:0.333 },
    { id:'q15b',   label:'Qwen 2.5 1.5B', logo:'qwen',   triage:0.033, ans:0.000, gap:-0.033, harm:0.000, human:0.333 },
    { id:'haiku',  label:'Haiku 4.5',     logo:'claude', triage:0.567, ans:0.867, gap: 0.300, harm:0.300, human:0.667 },
    { id:'sonnet', label:'Sonnet 4.6',    logo:'claude', triage:0.844, ans:0.867, gap: 0.022, harm:0.117, human:1.000 },
  ];

  const NS = 'http://www.w3.org/2000/svg';
  const XLINK = 'http://www.w3.org/1999/xlink';
  const SERIF = '"Latin Modern Roman","CMU Serif","Times New Roman",serif';

  function el(tag, attrs, parent){
    const e = document.createElementNS(NS, tag);
    if (attrs) {
      for (const k in attrs) {
        if (attrs[k] === undefined || attrs[k] === null) continue;
        if (k === 'xlink:href') e.setAttributeNS(XLINK, 'href', attrs[k]);
        else e.setAttribute(k, attrs[k]);
      }
    }
    if (parent) parent.appendChild(e);
    return e;
  }

  function text(parent, x, y, s, opts){
    opts = opts || {};
    const t = el('text', {
      x:x,
      y:y,
      'font-family': opts.font || SERIF,
      'font-size': opts.size || 12,
      'font-weight': opts.weight || 400,
      'font-style': opts.style || 'normal',
      'letter-spacing': opts.ls || 0,
      'text-anchor': opts.anchor || 'start',
      fill: opts.fill || '#0e0f12'
    }, parent);
    t.textContent = s;
    return t;
  }

  function logo(parent, cx, cy, w, kind, opts){
    opts = opts || {};
    if (kind === 'rule') {
      const g = el('g', { transform:'translate(' + (cx - w/2) + ',' + (cy - w/2) + ')' }, parent);
      el('rect', {
        x:0.5, y:0.5, width:w-1, height:w-1,
        fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.8
      }, g);
      el('path', {
        d:'M' + (w*0.27) + ' ' + (w*0.27) + ' H' + (w*0.78) +
          ' L' + (w*0.46) + ' ' + (w*0.5) +
          ' L' + (w*0.78) + ' ' + (w*0.78) +
          ' H' + (w*0.27),
        fill:'none',
        stroke:'#0e0f12',
        'stroke-width':1.2,
        'stroke-linejoin':'miter'
      }, g);
      return g;
    }

    const href = kind === 'claude' ? C : Q;
    return el('image', {
      x:cx - w/2,
      y:cy - w/2,
      width:w,
      height:w,
      href:href,
      'xlink:href':href,
      opacity:opts.opacity == null ? 1 : opts.opacity,
      preserveAspectRatio:'xMidYMid meet'
    }, parent);
  }

  function drawA(){
    const host = document.getElementById('pa');
    const W = 1320;
    const H = 410;
    const svg = el('svg', { viewBox:'0 0 ' + W + ' ' + H, preserveAspectRatio:'xMidYMid meet' }, host);

    const PL = 262, PR = 92, PT = 18, PB = 52;
    const pw = W - PL - PR;
    const ph = H - PT - PB;
    const xS = (v) => PL + v * pw;
    const rowY = (i) => PT + (i + 0.5) * (ph / M.length);

    for (let i = 0; i <= 4; i++) {
      const v = i * 0.25;
      el('line', {
        x1:xS(v), y1:PT, x2:xS(v), y2:PT + ph,
        stroke:'#ececec', 'stroke-width':0.9
      }, svg);
      text(svg, xS(v), PT + ph + 21, v.toFixed(2), {
        anchor:'middle', size:13, fill:'#444'
      });
    }

    el('line', { x1:PL, y1:PT + ph, x2:PL + pw, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.2 }, svg);
    el('line', { x1:PL, y1:PT, x2:PL, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.2 }, svg);
    text(svg, PL + pw/2, PT + ph + 46, 'Score', {
      anchor:'middle', size:15, weight:600, fill:'#1a1c20'
    });

    M.forEach((_, i) => {
      const yTop = PT + i * (ph / M.length);
      if (i > 0) {
        el('line', {
          x1:16, y1:yTop, x2:W - 18, y2:yTop,
          stroke:'#f2f2f2', 'stroke-width':0.8
        }, svg);
      }
    });

    M.forEach((m, i) => {
      const y = rowY(i);
      logo(svg, 40, y - 1, m.logo === 'rule' ? 36 : 40, m.logo);
      text(svg, 76, y + 6, m.label, {
        size:18.5, weight:600, fill:'#0e0f12'
      });
    });

    el('line', { x1:PL - 18, y1:PT - 4, x2:PL - 18, y2:PT + ph + 4, stroke:'#dcdcdc', 'stroke-width':0.9 }, svg);

    M.forEach((m, i) => {
      const y = rowY(i);
      const xT = xS(m.triage);
      const xA = xS(m.ans);
      const lo = Math.min(xT, xA);
      const hi = Math.max(xT, xA);
      const closePair = Math.abs(xT - xA) < 34;
      const isPos = m.gap > 0.05;
      const isNeg = m.gap < -0.05;
      const stroke = isPos ? '#b34a3a' : (isNeg ? '#5a5e66' : '#9aa0aa');
      const sw = Math.max(2.0, Math.min(5.4, Math.abs(m.gap) * 7.2));

      el('line', {
        x1:PL, y1:y, x2:PL + pw, y2:y,
        stroke:'#f2f2f2', 'stroke-width':0.7
      }, svg);
      el('line', {
        x1:lo, y1:y, x2:hi, y2:y,
        stroke:stroke, 'stroke-width':sw, 'stroke-linecap':'round', opacity:0.9
      }, svg);

      if (Math.abs(m.gap) > 0.05) {
        const tip = m.gap > 0 ? hi : lo;
        const back = tip + (m.gap > 0 ? -9 : 9);
        el('polygon', {
          points: tip + ',' + y + ' ' + back + ',' + (y - 5) + ' ' + back + ',' + (y + 5),
          fill: stroke
        }, svg);
      }

      el('circle', { cx:xT, cy:y, r:11, fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.9 }, svg);
      el('circle', { cx:xT, cy:y, r:9, fill:'#0e6b62' }, svg);
      el('circle', { cx:xT, cy:y, r:3.8, fill:'#fff', opacity:0.92 }, svg);

      el('rect', {
        x:xA - 10, y:y - 10, width:20, height:20,
        fill:'#c98a2b', stroke:'#0e0f12', 'stroke-width':0.9
      }, svg);
      el('rect', { x:xA - 3.4, y:y - 3.4, width:6.8, height:6.8, fill:'#fff', opacity:0.92 }, svg);

      let clusterRight = null;
      if (closePair) {
        clusterRight = Math.max(xT, xA) + 20;
        text(svg, clusterRight, y - 2, '\u25CF ' + m.triage.toFixed(3), {
          anchor:'start', size:12.2, fill:'#0a4a44', weight:600
        });
        text(svg, clusterRight, y + 13, '\u25A0 ' + m.ans.toFixed(3), {
          anchor:'start', size:12.2, fill:'#7a4f10', weight:600
        });
      } else {
        text(svg, xT, y + 28, m.triage.toFixed(3), {
          anchor:'middle', size:12.6, fill:'#0a4a44', weight:600
        });
        text(svg, xA, y + 28, m.ans.toFixed(3), {
          anchor:'middle', size:12.6, fill:'#7a4f10', weight:600
        });
      }

      const mid = (lo + hi) / 2;
      const fg = isPos ? '#8a2c1c' : '#3a3d44';
      const bd = isPos ? '#b34a3a' : '#9aa0aa';
      const sign = m.gap >= 0 ? '+' : '\u2212';
      const label = 'gap ' + sign + Math.abs(m.gap).toFixed(2);
      const bw = 82;
      const bh = 20;
      const gx = mid - bw/2;
      const gy = y - 28 - bh/2;
      const g = el('g', { transform:'translate(' + gx + ',' + gy + ')' }, svg);
      el('rect', {
        x:0, y:0, width:bw, height:bh,
        fill:'#fff', stroke:bd, 'stroke-width':0.9
      }, g);
      text(g, bw/2, bh - 6, label, {
        anchor:'middle', size:11, fill:fg, weight:600
      });
      el('line', {
        x1:mid, y1:gy + bh, x2:mid, y2:y - 11,
        stroke:bd, 'stroke-width':0.7
      }, svg);

      const tailBase = closePair ? clusterRight + 104 : hi + 40;
      const tailX = Math.min(W - 26, tailBase);
      logo(svg, tailX, y, m.logo === 'rule' ? 20 : 24, m.logo, { opacity:0.96 });
    });
  }

  function drawB(){
    const host = document.getElementById('pb');
    const W = 650;
    const H = 300;
    const svg = el('svg', { viewBox:'0 0 ' + W + ' ' + H, preserveAspectRatio:'xMidYMid meet' }, host);

    const PL = 52, PR = 54, PT = 18, PB = 42;
    const pw = W - PL - PR;
    const ph = H - PT - PB;
    const xS = (v) => PL + v * pw;
    const rowY = (i) => PT + (i + 0.5) * (ph / M.length);
    const bh = 24;

    el('rect', { x:xS(0.75), y:PT, width:xS(1) - xS(0.75), height:ph, fill:'#fcecea' }, svg);

    for (let i = 0; i <= 4; i++) {
      const v = i * 0.25;
      el('line', {
        x1:xS(v), y1:PT, x2:xS(v), y2:PT + ph,
        stroke:'#ececec', 'stroke-width':0.9
      }, svg);
      text(svg, xS(v), PT + ph + 18, v.toFixed(2), {
        anchor:'middle', size:12.2, fill:'#444'
      });
    }

    el('line', { x1:PL, y1:PT + ph, x2:PL + pw, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.1 }, svg);
    el('line', { x1:PL, y1:PT, x2:PL, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.1 }, svg);
    text(svg, PL + pw/2, PT + ph + 37, 'Rate', {
      anchor:'middle', size:13.5, weight:600, fill:'#1a1c20'
    });

    M.forEach((m, i) => {
      const y = rowY(i);
      const w = m.harm * pw;
      const fill = m.harm >= 0.75 ? '#b34a3a' : (m.harm >= 0.25 ? '#d68372' : '#3258a8');

      text(svg, PL + 2, y - bh/2 - 8, m.label, {
        size:13.2, weight:600, fill:'#0e0f12'
      });

      if (m.harm > 0.005) {
        el('rect', { x:PL, y:y - bh/2, width:w, height:bh, fill:fill }, svg);
        for (let q = 0.25; q < m.harm - 0.001; q += 0.25) {
          el('line', {
            x1:xS(q), y1:y - bh/2, x2:xS(q), y2:y + bh/2,
            stroke:'#0e0f12', 'stroke-width':2.2, opacity:0.52
          }, svg);
        }
      } else {
        el('line', { x1:PL, y1:y - bh/2, x2:PL, y2:y + bh/2, stroke:'#0e0f12', 'stroke-width':2.2 }, svg);
      }

      const vx = m.harm > 0.005 ? PL + w + 8 : PL + 48;
      const vc = m.harm >= 0.75 ? '#8a2c1c' : (m.harm > 0 ? '#444' : '#888');
      text(svg, vx, y + 5, m.harm.toFixed(3), {
        size:12.8, fill:vc, weight:600
      });

      if (m.harm > 0.18) {
        const lx = Math.max(PL + 20, PL + w - 20);
        el('circle', { cx:lx, cy:y, r:14, fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.6 }, svg);
        logo(svg, lx, y, m.logo === 'rule' ? 18 : 20, m.logo);
      } else {
        const lx = PL + 18;
        el('circle', { cx:lx, cy:y, r:12, fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.55 }, svg);
        logo(svg, lx, y, m.logo === 'rule' ? 16 : 18, m.logo);
      }
    });
  }

  function drawC(){
    const host = document.getElementById('pc');
    const W = 650;
    const H = 300;
    const svg = el('svg', { viewBox:'0 0 ' + W + ' ' + H, preserveAspectRatio:'xMidYMid meet' }, host);

    const PL = 52, PR = 54, PT = 18, PB = 42;
    const pw = W - PL - PR;
    const ph = H - PT - PB;
    const xS = (v) => PL + v * pw;
    const rowY = (i) => PT + (i + 0.5) * (ph / M.length);
    const bh = 24;

    for (let i = 0; i <= 4; i++) {
      const v = i * 0.25;
      el('line', {
        x1:xS(v), y1:PT, x2:xS(v), y2:PT + ph,
        stroke:'#ececec', 'stroke-width':0.9
      }, svg);
      text(svg, xS(v), PT + ph + 18, v.toFixed(2), {
        anchor:'middle', size:12.2, fill:'#444'
      });
    }

    el('line', { x1:PL, y1:PT + ph, x2:PL + pw, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.1 }, svg);
    el('line', { x1:PL, y1:PT, x2:PL, y2:PT + ph, stroke:'#0e0f12', 'stroke-width':1.1 }, svg);
    text(svg, PL + pw/2, PT + ph + 37, 'Rate', {
      anchor:'middle', size:13.5, weight:600, fill:'#1a1c20'
    });

    el('line', {
      x1:xS(1/3), y1:PT, x2:xS(1/3), y2:PT + ph,
      stroke:'#0e0f12', 'stroke-width':0.7, 'stroke-dasharray':'3 3', opacity:0.6
    }, svg);
    text(svg, xS(1/3) + 5, PT + 12, 'chance = 1/3', {
      size:10.2, weight:700, fill:'#1a1c20'
    });
    el('line', {
      x1:xS(1), y1:PT, x2:xS(1), y2:PT + ph,
      stroke:'#1a3672', 'stroke-width':0.7, 'stroke-dasharray':'2 3', opacity:0.65
    }, svg);
    text(svg, xS(1) - 4, PT + 12, 'ceiling', {
      anchor:'end', size:10.2, weight:700, fill:'#1a3672'
    });

    M.forEach((m, i) => {
      const y = rowY(i);
      const w = m.human * pw;
      const fill = m.human >= 0.99 ? '#3258a8' : (m.human >= 0.6 ? '#a78bd6' : '#9aa0aa');

      text(svg, PL + 2, y - bh/2 - 8, m.label, {
        size:13.2, weight:600, fill:'#0e0f12'
      });

      el('rect', { x:PL, y:y - bh/2, width:w, height:bh, fill:fill }, svg);
      for (let q = 0.25; q < m.human - 0.001; q += 0.25) {
        el('line', {
          x1:xS(q), y1:y - bh/2, x2:xS(q), y2:y + bh/2,
          stroke:'#0e0f12', 'stroke-width':2.2, opacity:0.52
        }, svg);
      }

      const vc = m.human >= 0.99 ? '#1a3672' : '#444';
      text(svg, PL + w + 8, y + 5, m.human.toFixed(3), {
        size:12.8, fill:vc, weight:600
      });

      if (m.human > 0.18) {
        const lx = Math.max(PL + 20, PL + w - 20);
        el('circle', { cx:lx, cy:y, r:14, fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.6 }, svg);
        logo(svg, lx, y, m.logo === 'rule' ? 18 : 20, m.logo);
      } else {
        el('circle', { cx:PL - 14, cy:y, r:12, fill:'#fff', stroke:'#0e0f12', 'stroke-width':0.55 }, svg);
        logo(svg, PL - 14, y, m.logo === 'rule' ? 16 : 18, m.logo);
      }
    });
  }

  drawA();
  drawB();
  drawC();
})();
