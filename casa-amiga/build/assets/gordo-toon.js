// Gordo dibujado (cartoon blanco y negro, estilo «rubber hose»).
// gordoSVG(pose) devuelve el SVG (texto) del personaje. Origen = centro del piso; -y = arriba.
// Alto aprox. 550 unidades con s=1.
(function () {
  const INK = '#161616', W = '#ffffff', G = '#c9c9c9', SW = 9;
  const DEF = {
    x: 0, y: 0, jump: 0, s: 1, flip: 1, sx: 1, sy: 1, lean: 0, bob: 0,
    head: { rot: 0, dx: 0, dy: 0 }, look: [0, 0], eyes: 'open', mouth: 'smile', brow: 0, ear: 0,
    handL: [-186, -124], handR: [186, -124], bendL: -.22, bendR: .22, frontL: 0, frontR: 0,
    footL: [-68, -22], footR: [68, -22], footRotL: 0, footRotR: 0,
    tail: 0, seed: 1, boil: 4.5, shadow: 1,
  };
  const r1 = n => Math.round(n * 10) / 10;
  const P = (x, y) => `${r1(x)},${r1(y)}`;

  function merge(a, b) {
    const o = Array.isArray(a) ? a.slice() : { ...a };
    for (const k in b) o[k] = (b[k] && typeof b[k] === 'object' && !Array.isArray(b[k])) ? merge(a[k] || {}, b[k]) : b[k];
    return o;
  }
  // mezcla de dos poses (k 0..1): números se interpolan, textos cambian a la mitad
  function mix(a, b, k) {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * k;
    if (Array.isArray(a) && Array.isArray(b)) return a.map((v, i) => mix(v, b[i], k));
    if (a && b && typeof a === 'object' && typeof b === 'object') { const o = {}; for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) o[key] = (key in a && key in b) ? mix(a[key], b[key], k) : (key in b ? b[key] : a[key]); return o; }
    return k < .5 ? a : b;
  }
  function hose(ax, ay, bx, by, bend, w) {
    const mx = (ax + bx) / 2, my = (ay + by) / 2, dx = bx - ax, dy = by - ay;
    const d = `M${P(ax, ay)} Q${P(mx - dy * bend, my + dx * bend)} ${P(bx, by)}`;
    return `<path d="${d}" stroke="${INK}" stroke-width="${w + 2 * SW}" stroke-linecap="round" fill="none"/><path d="${d}" stroke="${W}" stroke-width="${w}" stroke-linecap="round" fill="none"/>`;
  }
  const st = `fill="${W}" stroke="${INK}" stroke-width="${SW}" stroke-linejoin="round" stroke-linecap="round"`;
  const ln = `fill="none" stroke="${INK}" stroke-width="${SW - 2}" stroke-linecap="round" stroke-linejoin="round"`;

  function paw(x, y, ang) { // mano: bolita con deditos
    return `<g transform="translate(${P(x, y)}) rotate(${r1(ang)})"><circle r="31" ${st}/><path d="M-11,-30 q2,12 -1,20 M11,-30 q-2,12 1,20" ${ln}/></g>`;
  }
  function foot(x, y, rot, dir) {
    return `<g transform="translate(${P(x, y)}) rotate(${r1(rot)})"><ellipse cx="${10 * dir}" cy="0" rx="50" ry="27" ${st}/><path d="M${22 * dir},-24 q${3 * dir},10 0,19 M${38 * dir},-17 q${3 * dir},8 0,14" ${ln}/></g>`;
  }
  function eye(cx, cy, mode, lx, ly, side) {
    if (mode === 'blink') return `<path d="M${cx - 21},${cy} q21,13 42,0" ${ln}/>`;
    if (mode === 'happy') return `<path d="M${cx - 22},${cy + 8} q22,-30 44,0" ${ln} stroke-width="${SW}"/>`;
    const ry = mode === 'wide' ? 34 : 29, rx = mode === 'wide' ? 22 : 19;
    const x = cx + lx, y = cy + ly;
    return `<ellipse cx="${r1(x)}" cy="${r1(y)}" rx="${rx}" ry="${ry}" fill="${INK}"/><path d="M${r1(x + 1)},${r1(y - 4)} L${r1(x + 23)},${r1(y - 26)} L${r1(x + 26)},${r1(y - 2)} Z" fill="${W}"/>`;
  }
  function mouth(mode) {
    const smile = `<path d="M0,40 V54 M-36,47 Q-18,72 0,54 Q18,72 36,47" ${ln}/>`;
    if (mode === 'smile') return smile;
    if (mode === 'o') return `<path d="M0,40 V52" ${ln}/><ellipse cx="0" cy="68" rx="13" ry="15" fill="${INK}"/>`;
    const tongue = mode === 'tongue'
      ? `<path d="M-15,74 Q-19,122 2,126 Q22,122 17,74 Q1,66 -15,74Z" fill="${W}" stroke="${INK}" stroke-width="${SW - 3}" stroke-linejoin="round"/><path d="M1,80 V106" ${ln} stroke-width="4"/>`
      : `<path d="M-13,80 Q-14,100 0,101 Q14,100 13,80 Q0,74 -13,80Z" fill="${W}" stroke="${INK}" stroke-width="${SW - 4}"/>`;
    return `<path d="M-30,56 Q0,116 30,56 Q0,64 -30,56Z" fill="${INK}" stroke="${INK}" stroke-width="${SW - 3}" stroke-linejoin="round"/>${tongue}${smile}`;
  }
  const HEAD = 'M0,-128 C66,-132 132,-110 156,-52 Q172,-22 196,-2 Q172,8 164,24 Q178,42 186,64 Q160,64 150,76 C130,116 62,132 0,132 C-62,132 -130,116 -150,76 Q-160,64 -186,64 Q-178,42 -164,24 Q-172,8 -196,-2 Q-172,-22 -156,-52 C-132,-110 -66,-132 0,-128Z';
  const CAP = 'M-220,-6 Q-168,-70 -116,-76 Q-64,-82 -34,-54 Q-14,-34 0,-2 Q14,-34 34,-54 Q64,-82 116,-76 Q168,-70 220,-6 L220,-210 L-220,-210Z';
  const BODY = 'M0,-294 C84,-294 132,-252 146,-196 Q172,-176 154,-154 Q178,-124 152,-106 C144,-62 92,-42 0,-42 C-92,-42 -144,-62 -152,-106 Q-178,-124 -154,-154 Q-172,-176 -146,-196 C-132,-252 -84,-294 0,-294Z';
  const TAIL = 'M0,0 C44,8 84,-8 104,-40 Q134,-36 128,-66 Q158,-76 142,-104 Q166,-128 138,-148 Q148,-184 110,-184 Q96,-214 62,-198 Q40,-212 26,-190 C52,-178 62,-148 44,-126 C22,-104 -4,-62 0,0Z';
  let uid = 0;

  function gordoSVG(pose) {
    const p = merge(DEF, pose || {}), id = 'g' + (uid++ % 400);
    const b = p.bob, hx = p.head.dx, hy = -365 + b + p.head.dy;
    const shL = [-126, -206 + b], shR = [126, -206 + b], hipL = [-60, -84 + b], hipR = [60, -84 + b];
    const armL = hose(shL[0], shL[1], p.handL[0], p.handL[1], p.bendL, 30) + paw(p.handL[0], p.handL[1], Math.atan2(p.handL[1] - shL[1], p.handL[0] - shL[0]) * 57.3 + 90);
    const armR = hose(shR[0], shR[1], p.handR[0], p.handR[1], p.bendR, 30) + paw(p.handR[0], p.handR[1], Math.atan2(p.handR[1] - shR[1], p.handR[0] - shR[0]) * 57.3 + 90);
    const legs = hose(hipL[0], hipL[1], p.footL[0], p.footL[1] - 8, .08, 32) + hose(hipR[0], hipR[1], p.footR[0], p.footR[1] - 8, -.08, 32)
      + foot(p.footL[0], p.footL[1], p.footRotL, -1) + foot(p.footR[0], p.footR[1], p.footRotR, 1);
    const earT = a => `rotate(${r1(a)} 122 -84)`;
    const ear = `<path d="M78,-96 Q104,-182 138,-166 Q166,-120 166,-58 Z" fill="${INK}" stroke="${INK}" stroke-width="${SW}" stroke-linejoin="round"/><path d="M106,-100 Q116,-146 132,-140 Q146,-112 146,-80 Z" fill="${W}"/>`;
    const [lx, ly] = p.look;
    const head = `<g transform="translate(${P(hx, hy)}) rotate(${r1(p.head.rot)})">
      <g transform="${earT(p.ear)}">${ear}</g><g transform="scale(-1,1)"><g transform="${earT(p.ear)}">${ear}</g></g>
      <clipPath id="${id}c"><path d="${HEAD}"/></clipPath>
      <path d="${HEAD}" ${st}/>
      <g clip-path="url(#${id}c)"><path d="${CAP}" fill="${INK}"/></g>
      <path d="${HEAD}" fill="none" stroke="${INK}" stroke-width="${SW}" stroke-linejoin="round"/>
      <ellipse cx="${r1(-66 + lx * .3)}" cy="${r1(-100 - p.brow)}" rx="15" ry="10" fill="${W}" transform="rotate(-14 -66 -100)"/>
      <ellipse cx="${r1(66 + lx * .3)}" cy="${r1(-100 - p.brow)}" rx="15" ry="10" fill="${W}" transform="rotate(14 66 -100)"/>
      ${eye(-64, -20, p.eyes, lx, ly)}${eye(64, -20, p.eyes, lx, ly)}
      <g transform="translate(${r1(lx * .6)},${r1(ly * .5)})">
        <path d="M-70,34 Q-92,84 -46,100 M70,34 Q92,84 46,100" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>
        <path d="M-27,8 Q0,-4 27,8 Q31,28 0,40 Q-31,28 -27,8Z" fill="${INK}" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
        <ellipse cx="-10" cy="14" rx="8" ry="4.5" fill="${W}" transform="rotate(-18 -10 14)"/>
        ${mouth(p.mouth)}
      </g>
      <path d="M-170,22 l-14,10 M170,22 l14,10" ${ln} stroke-width="5" opacity="0"/>
    </g>`;
    const body = `<g transform="translate(0,${r1(b)})"><path d="${BODY}" ${st}/>
      <path d="M-52,-206 l17,19 l15,-14 l20,21 l20,-21 l15,14 l17,-19" ${ln}/>
      <path d="M-58,-92 Q0,-66 58,-92" ${ln} stroke-width="5"/></g>`;
    const tail = `<g transform="translate(${P(112, -100 + b)}) rotate(${r1(8 + p.tail)})"><path d="${TAIL}" ${st}/><path d="M50,-44 q26,-8 40,-30 M72,-98 q20,-6 32,-22 M66,-150 q16,-2 26,-14" ${ln} stroke-width="5"/></g>`;
    const sh = p.shadow ? `<ellipse cx="${r1(p.x)}" cy="${r1(p.y + 6 * p.s)}" rx="${r1(170 * p.s * Math.max(.5, 1 - p.jump * .0022))}" ry="${r1(22 * p.s * Math.max(.5, 1 - p.jump * .0022))}" fill="#000" opacity="${Math.round(Math.max(.05, .15 - p.jump * .0005) * 100) / 100}"/>` : '';
    const boil = p.boil ? `<filter id="${id}b" x="-15%" y="-15%" width="130%" height="130%"><feTurbulence type="fractalNoise" baseFrequency="0.014" numOctaves="2" seed="${p.seed | 0}"/><feDisplacementMap in="SourceGraphic" scale="${p.boil}" xChannelSelector="R" yChannelSelector="G"/></filter>` : '';
    if (p.only === 'head') return `${boil}<g transform="translate(${P(p.x, p.y)}) scale(${p.s})" ${p.boil ? `filter="url(#${id}b)"` : ''}><g transform="translate(0,${365 - b})">${head}</g></g>`;
    return `${sh}${boil}<g transform="translate(${P(p.x, p.y - p.jump * p.s)}) scale(${r1(p.s * p.flip * 100) / 100},${p.s}) rotate(${r1(p.lean)}) scale(${p.sx},${p.sy})" ${p.boil ? `filter="url(#${id}b)"` : ''}>
      ${tail}${legs}${p.frontL ? '' : armL}${p.frontR ? '' : armR}${body}${head}${p.frontL ? armL : ''}${p.frontR ? armR : ''}</g>`;
  }

  // ---- poses con nombre (bocetos) ----
  const POSES = {
    quieto: {},
    saluda: { handR: [250, -366], bendR: -.3, head: { rot: 5 }, mouth: 'open', tail: 12 },
    feliz: { handL: [-240, -330], handR: [240, -330], bendL: .3, bendR: -.3, eyes: 'happy', mouth: 'tongue', bob: -6, tail: 16, ear: -6 },
    lengua: { mouth: 'tongue', head: { rot: -5 }, tail: 10 },
    yo: { handR: [50, -178], bendR: .5, frontR: 1, mouth: 'open', head: { rot: -3 }, brow: 5 },
    senala: { handL: [-300, -250], bendL: .12, look: [-9, -2], head: { rot: -6, dx: -8 }, mouth: 'open' },
    sorpresa: { eyes: 'wide', mouth: 'o', brow: 12, handL: [-214, -256], handR: [214, -256], bendL: .35, bendR: -.35, ear: -10, bob: -8 },
    paso1: { footL: [-104, -22], footR: [82, -70], footRotR: -18, handL: [-150, -170], handR: [214, -156], bob: -12, lean: 4, tail: -8, head: { rot: 3 } },
    paso2: { footL: [-56, -76], footR: [110, -22], footRotL: 16, handL: [-216, -150], handR: [152, -172], bob: -12, lean: 4, tail: 10, head: { rot: -2 } },
    guino: { eyes: 'blink', mouth: 'smile', head: { rot: 6 }, handL: [-150, -206], bendL: .6 },
    amor: { eyes: 'happy', mouth: 'smile', handL: [-40, -170], handR: [40, -170], bendL: -.5, bendR: .5, frontL: 1, frontR: 1, head: { rot: -7 }, tail: 14 },
    piensa: { handR: [66, -252], bendR: .6, frontR: 1, look: [7, -9], brow: 8, head: { rot: 7 }, mouth: 'smile' },
    brinca: { jump: 90, footL: [-84, -4], footR: [84, -4], footRotL: -20, footRotR: 20, handL: [-250, -350], handR: [250, -350], bendL: .3, bendR: -.3, eyes: 'happy', mouth: 'tongue', sy: 1.04, sx: .97, tail: 20 },
    timido: { handL: [-60, -150], handR: [60, -150], bendL: -.4, bendR: .4, frontL: 1, frontR: 1, look: [0, 8], head: { rot: 4, dy: 6 }, mouth: 'smile', ear: 10, tail: -6 },
    muestra: { handR: [300, -210], bendR: -.1, handL: [-150, -210], bendL: .6, look: [9, 0], head: { rot: 5, dx: 6 }, mouth: 'open', tail: 8 },
  };
  window.gordoSVG = gordoSVG; window.GORDO_POSES = POSES; window.gordoMix = (a, b, k) => mix(merge(DEF, a), merge(DEF, b), k); window.GORDO_INK = INK;
})();
