// Kit común de animación para los videos de Casa Amiga
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, p = (t, a, b) => clamp((t - a) / (b - a));
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, ei = x => x * x * x;
const soft = x => { const c = .8, c3 = c + 1; return 1 + c3 * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2) };
const rise = (el, x, d = 110) => { el.style.transform = `translateY(${(1 - eo(x)) * d}%)` };
const URL_CA = 'casa-amiga-henna.vercel.app';
// marcador "IMAGEN PRONTO": úsalo en lugar de <img> cuando falte material
const pronto = label => `<div class="pronto"><b>IMAGEN PRONTO</b><i>${label}</i></div>`;
const img = (src, pos) => src ? `<img src="${src}" style="object-position:${pos || '50% 50%'}">` : '';
// fondo estilo afiche: color plano + palabra gigante + texto vertical opcional
function poster(layer, color, word, vert) {
  const L = $(layer); L.style.background = color;
  const g = document.createElement('div'); g.className = 'pg big'; g.textContent = word; L.insertBefore(g, L.firstChild);
  if (vert) { const v = document.createElement('div'); v.className = 'pg vert'; v.textContent = vert; L.insertBefore(v, L.firstChild.nextSibling); }
}
function makeShow(S) { return (id, t) => { const [a, b] = S[id]; const on = t >= a && t < b; $(id).style.display = on ? 'block' : 'none'; return on ? t - a : null } }
// entrada típica de polaroid / tarjeta
function slideIn(el, x, fromX, rot0, rot1, u, k = 0) {
  el.style.opacity = x > 0 ? 1 : 0;
  el.style.transform = `translate(${(1 - eo(x)) * fromX}px,${(1 - eo(x)) * 120 + Math.sin(u * 1.6 + k) * 6}px) rotate(${lerp(rot0, rot1, eo(x))}deg)`;
}
function badge(t, on, off, text) {
  const b = $('badge'); if (!b) return; if (text) $('badgeTxt').textContent = text;
  const v = p(t, on, on + .8) * (1 - p(t, off, off + .5)); b.style.opacity = v; b.style.transform = `translateX(-50%) translateY(${(1 - eo(p(t, on, on + .8))) * -30}px)`;
}
function grain(t) { const g = $('grain'); if (g) g.style.transform = `translate(${(Math.floor(t * 30) * 37) % 200 - 100}px,${(Math.floor(t * 30) * 61) % 200 - 100}px)` }
async function waitImgs() { await Promise.all([...document.images].filter(i => !i.complete).map(i => i.decode().catch(() => { }))) }
// clips de video (cuadros a 30 fps en assets/clips/<nombre>/0001.jpg…)
const CLIPN = { 'udu': 150, 'gordo-visitas': 120, 'gordo-caricia': 141, 'gordo-perro': 120, 'barro-vasija': 139, 'barro-figura': 132, 'ruta-1': 96, 'ruta-2': 96, 'ruta-3': 96, 'ruta-4': 96, 'llegada-dia': 96, 'interior': 270 };
const clipSrc = (name, t) => `assets/clips/${name}/${String(clamp(Math.floor(t * 30) + 1, 1, CLIPN[name])).padStart(4, '0')}.jpg`;
function setClip(imgEl, name, t) { if (!imgEl) return; const s = clipSrc(name, t); if (imgEl.getAttribute('src') !== s) imgEl.setAttribute('src', s); }
