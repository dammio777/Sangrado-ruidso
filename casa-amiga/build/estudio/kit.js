// Casa Amiga · ayudas de animación para las capas de texto (todas dependen solo del tiempo t: el render es cuadro a cuadro).
const $ = id => document.getElementById(id);
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => cl((t - a) / (b - a));                       // progreso 0→1 entre a y b
const easeOut = x => 1 - Math.pow(1 - cl(x), 3);
const easeIn = x => Math.pow(cl(x), 3);
const easeIO = x => (x = cl(x), x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
// resorte estilo Apple: llega a 1 con un rebote pequeño
const resorte = (x, rebote = 1) => { x = cl(x); return x >= 1 ? 1 : 1 - Math.exp(-7 * x) * Math.cos(9.5 * x * rebote) * (1 - x * .15); };
// visibilidad: entra entre a y a+ent, sale entre b-sal y b
const vis = (t, a, b, ent = .35, sal = .35) => Math.min(easeOut(pr(t, a, a + ent)), 1 - easeIn(pr(t, b - sal, b)));
function css(el, o) { el = typeof el === 'string' ? $(el) : el; for (const k in o) el.style[k] = o[k]; }
// entrada «sube y frena» con desenfoque, típica de iOS
function sube(el, t, a, b, dy = 40, ent = .5, sal = .35) {
  const v = vis(t, a, b, ent, sal), x = easeOut(pr(t, a, a + ent));
  css(el, { opacity: v.toFixed(3), transform: `translateY(${((1 - x) * dy).toFixed(1)}px)`, filter: `blur(${((1 - x) * 8).toFixed(1)}px)` });
}
// aparece con resorte (escala)
function brota(el, t, a, b, ent = .6, sal = .3, desde = .6) {
  const s = desde + (1 - desde) * resorte(pr(t, a, a + ent)), o = Math.min(cl(pr(t, a, a + .18)), 1 - easeIn(pr(t, b - sal, b)));
  css(el, { opacity: o.toFixed(3), transform: `scale(${s.toFixed(4)})` });
}
// subtítulo karaoke: cada palabra se ilumina cuando «se dice» (reparto uniforme entre a y b-0.25)
function karaoke(el, t, a, b) {
  el = typeof el === 'string' ? $(el) : el;
  const ws = el.querySelectorAll('.w'), n = ws.length, fin = b - .25, paso = Math.min(.42, (fin - a) / Math.max(1, n));
  sube(el, t, a - .05, b, 24, .3, .3);
  ws.forEach((w, i) => {
    const x = easeOut(pr(t, a + i * paso, a + i * paso + .18));
    w.style.opacity = (.38 + .62 * x).toFixed(3); w.style.transform = `translateY(${((1 - x) * 6).toFixed(1)}px)`;
  });
}
// parte un texto en palabras .w (respeta <span class=e> de emojis)
function palabras(el) {
  el = typeof el === 'string' ? $(el) : el;
  const out = [];
  el.childNodes.forEach(n => {
    if (n.nodeType === 3) n.textContent.split(/\s+/).filter(Boolean).forEach(w => out.push(w));
    else out.push(n.outerHTML);                                        // un emoji o una etiqueta = una palabra
  });
  el.innerHTML = out.map(w => `<span class="w">${w}</span>`).join(' ');
}
// escribe un texto letra a letra (para la tarjeta de chat)
function escribe(el, txt, t, a, cps = 28) {
  el = typeof el === 'string' ? $(el) : el;
  const n = Math.floor(cl((t - a) * cps, 0, [...txt].length));
  el.textContent = [...txt].slice(0, n).join('');
}
