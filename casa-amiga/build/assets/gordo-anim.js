// Utilidades de animación para Gordo dibujado (usa assets/gordo-toon.js).
(function () {
  const INK = '#161616', W = '#fff';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = k => k * k * (3 - 2 * k);
  const back = k => { const c = 1.9; k = clamp(k, 0, 1); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
  const r1 = n => Math.round(n * 10) / 10;
  const st = (w = 7) => `fill="${W}" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
  const ln = (w = 6) => `fill="none" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
  const boilF = (id, seed, sc = 4) => `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.014" numOctaves="2" seed="${seed | 0}"/><feDisplacementMap in="SourceGraphic" scale="${sc}" xChannelSelector="R" yChannelSelector="G"/></filter>`;
  let uid = 0;

  // caminata (fase en radianes; dir 1 = hacia la derecha)
  function walk(ph, dir = 1) {
    const A = 52, H = 58, fx = p => -A * Math.cos(p) * dir, lift = p => Math.max(0, Math.sin(p)) * H;
    const pr = ph + Math.PI;
    return {
      footL: [-44 + fx(ph), -22 - lift(ph)], footR: [44 + fx(pr), -22 - lift(pr)],
      footRotL: -16 * dir * Math.max(0, Math.sin(ph)), footRotR: -16 * dir * Math.max(0, Math.sin(pr)),
      handL: [-178 + 44 * Math.cos(ph) * dir, -140 - 14 * Math.abs(Math.cos(ph))], handR: [178 - 44 * Math.cos(ph) * dir, -140 - 14 * Math.abs(Math.cos(ph))],
      bob: -6 - 10 * Math.abs(Math.cos(ph)), lean: 4 * dir, head: { rot: 2.5 * Math.sin(ph * 2) * dir, dx: 8 * dir, dy: 0 },
      look: [7 * dir, 0], tail: 10 * Math.sin(ph), mouth: 'open',
    };
  }
  // poses por tiempo con rebote
  function keyed(KEYS, t, dur = .32) {
    let i = 0; while (i + 1 < KEYS.length && t >= KEYS[i + 1][0]) i++;
    const get = p => (typeof p === 'string' ? GORDO_POSES[p] : p) || {};
    const cur = get(KEYS[i][1]), prev = i > 0 ? get(KEYS[i - 1][1]) : cur;
    return gordoMix(prev, cur, back((t - KEYS[i][0]) / dur));
  }
  // vida: respiración, cola, parpadeo, saludo
  function alive(pose, t, o = {}) {
    const p = gordoMix(pose, pose, 0);
    p.bob += Math.sin(t * 3.1) * 2.2; p.tail += Math.sin(t * 7) * 6; p.head.rot += Math.sin(t * 1.7) * 1.2;
    if (o.wave === 'R') { p.handR = [p.handR[0] + Math.sin(t * 12) * 30, p.handR[1] + Math.cos(t * 12) * 8]; }
    if (o.wave === 'L') { p.handL = [p.handL[0] + Math.sin(t * 12) * 30, p.handL[1] + Math.cos(t * 12) * 8]; }
    if (p.eyes === 'open') for (const b of (o.blinkAt || [])) if (t >= b && t < b + .13) p.eyes = 'blink';
    return p;
  }
  const seed = t => 1 + Math.floor(t * 8) % 37;
  // aparece con rebote y se va rápido
  function pop(t, a, b) { return t < a ? 0 : t > b ? clamp(1 - (t - b) / .16, 0, 1) : back((t - a) / .3); }

  function bubble(cx, cy, lines, k, sd, fs = 90, tailX = 0) {
    if (k <= 0) return '';
    const id = 'bb' + (uid++ % 300), n = Math.max(...lines.map(l => l.length));
    const w = n * fs * .4 + 130, h = lines.length * fs * .98 + 64, x = -w / 2, y = -h / 2, r = Math.min(70, h / 2);
    const d = `M${x + r},${y} H${-x - r} Q${-x},${y} ${-x},${y + r} V${-y - r} Q${-x},${-y} ${-x - r},${-y} H${tailX + 46} L${tailX + 4},${-y + 62} L${tailX - 28},${-y} H${x + r} Q${x},${-y} ${x},${-y - r} V${y + r} Q${x},${y} ${x + r},${y}Z`;
    const tx = lines.map((l, i) => `<text x="0" y="${r1(y + 32 + fs * .8 + i * fs * .98)}" text-anchor="middle" font-family="Caveat" font-weight="700" font-size="${fs}" fill="${INK}">${l}</text>`).join('');
    return `${boilF(id, sd, 3.5)}<g transform="translate(${cx},${r1(cy + (1 - k) * 60)}) scale(${r1(k * 100) / 100}) rotate(${r1((1 - k) * -6)})"><g filter="url(#${id})"><path d="${d}" ${st(8)}/></g>${tx}</g>`;
  }
  const ICON = {
    cuadro: `<g transform="rotate(-6)"><rect x="-78" y="-66" width="156" height="132" rx="8" ${st()}/><rect x="-58" y="-46" width="116" height="92" ${st(5)}/><path d="M-58,40 L-22,-6 L4,24 L26,2 L58,40" ${ln(5)}/><circle cx="30" cy="-22" r="10" ${st(5)}/><path d="M0,-66 L0,-92" ${ln(5)}/></g>`,
    hongo: `<path d="M-84,-8 Q-80,-88 0,-90 Q80,-88 84,-8 Q0,10 -84,-8Z" ${st()}/><circle cx="-38" cy="-48" r="11" ${st(5)}/><circle cx="6" cy="-66" r="9" ${st(5)}/><circle cx="42" cy="-40" r="12" ${st(5)}/><circle cx="-4" cy="-28" r="7" ${st(5)}/>
      <path d="M-24,-2 Q-30,40 -34,70 Q0,84 34,70 Q30,40 24,-2" ${st()}/><path d="M-44,72 Q0,96 44,72 Q46,90 0,94 Q-46,90 -44,72Z" ${st()}/>
      <path d="M-112,-70 l-22,-12 M-96,-104 l-14,-20 M112,-70 l22,-12 M96,-104 l14,-20 M0,-112 v-24" ${ln(5)}/>`,
    matera: `<path d="M-62,-6 H62 L48,78 Q0,92 -48,78Z" ${st()}/><path d="M-70,-22 H70 V-2 H-70Z" ${st()}/><path d="M-22,34 q0,8 0,0 M22,34 q0,8 0,0" ${ln(9)}/><path d="M-14,50 Q0,62 14,50" ${ln(5)}/>
      <path d="M0,-22 Q-8,-70 0,-104 Q10,-70 0,-22Z M-10,-22 Q-52,-44 -70,-82 Q-30,-74 -10,-22Z M10,-22 Q52,-44 70,-82 Q30,-74 10,-22Z" ${st(6)}/>`,
    taza: `<path d="M-60,-30 H60 Q60,62 0,66 Q-60,62 -60,-30Z" ${st()}/><path d="M58,-12 Q100,-14 96,16 Q92,42 50,36" ${ln(7)}/><path d="M-76,78 H76" ${ln(7)}/><path d="M-24,-56 q-12,-18 0,-34 q12,-16 0,-32 M16,-56 q-12,-18 0,-34 q12,-16 0,-32" ${ln(5)}/>`,
  };
  function icon(name, x, y, k, rot, sd) {
    if (k <= 0) return '';
    const id = 'ic' + (uid++ % 300);
    return `${boilF(id, sd, 3.5)}<g transform="translate(${x},${r1(y)}) scale(${r1(k * 100) / 100}) rotate(${r1(rot)})" filter="url(#${id})">${ICON[name]}</g>`;
  }
  function heart(x, y, s, op, rot = 0) {
    if (op <= 0 || s <= 0) return '';
    return `<g transform="translate(${r1(x)},${r1(y)}) rotate(${r1(rot)}) scale(${r1(s / 30 * 100) / 100})" opacity="${r1(op)}"><path d="M0,26 C-40,-2 -34,-34 -14,-34 C-4,-34 0,-24 0,-20 C0,-24 4,-34 14,-34 C34,-34 40,-2 0,26Z" ${st(7)}/></g>`;
  }
  function puff(x, y, r, op) { return `<g opacity="${r1(op * .8)}"><circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r)}" ${st(5)}/><circle cx="${r1(x + r * 1.1)}" cy="${r1(y + r * .3)}" r="${r1(r * .6)}" ${st(5)}/></g>`; }
  function spark(x, y, s, op, rot = 0) { return op <= 0 ? '' : `<g transform="translate(${r1(x)},${r1(y)}) rotate(${r1(rot)}) scale(${r1(s * 100) / 100})" opacity="${r1(op)}"><path d="M0,-30 Q4,-4 30,0 Q4,4 0,30 Q-4,4 -30,0 Q-4,-4 0,-30Z" ${st(6)}/></g>`; }

  window.GordoAnim = { clamp, ease, back, walk, keyed, alive, seed, pop, bubble, icon, heart, puff, spark };
})();
