// Escenas de foto completa (vertical a pantalla llena; horizontal en tarjeta grande sobre afiche).
// Cada escena: { img, pos, h, col, word, mono, vibes, lines:[...], tag, clip }
function buildFull(list, holder, prefix) {
  list.forEach((sc, i) => {
    const d = document.createElement('div'); d.className = 'layer' + (sc.h ? ' H' : ''); d.id = prefix + i;
    const fs = sc.size || (Math.max(...sc.lines.map(l => l.length)) > 13 ? 108 : 128);
    const hd = `<div class="hd">${sc.mono ? `<div class="mono">${sc.mono}</div>` : ''}${sc.vibes ? `<div class="vibes">${sc.vibes}</div>` : ''}<div class="anton" style="font-size:${fs}px">${sc.lines.map(l => `<span class="mask"><span class="ch">${l}</span></span>`).join('<br>')}</div></div>${sc.tag ? `<div class="tag"><i></i>${sc.tag}</div>` : ''}`;
    d.innerHTML = sc.h
      ? `<div class="hcard"><div class="in"><img src="${sc.img}" style="object-position:${sc.pos || '50% 50%'}"></div></div>${hd}`
      : `<img class="full" src="${sc.img}" style="object-position:${sc.pos || '50% 50%'}"><div class="shade top"></div><div class="shade bot"></div>${hd}`;
    holder.appendChild(d); if (sc.h) poster(prefix + i, sc.col || '#E6A765', sc.word || 'Amiga', null);
  });
}
function animFull(L, sc, u, len, wipe) {
  L.style.clipPath = wipe ? wipe(u) : `circle(${eio(p(u, 0, .5)) * 2000}px at 50% 50%)`;
  const m = L.querySelector('.hd .mono'); if (m) m.style.opacity = p(u, .2, .5);
  const v = L.querySelector('.hd .vibes'); if (v) { const z = p(u, .2, .7); v.style.opacity = z; v.style.transform = `translateY(${(1 - eo(z)) * 26}px)`; }
  [...L.querySelectorAll('.hd .ch')].forEach((c, k) => rise(c, p(u, .3 + k * .12, .8 + k * .12)));
  let im;
  if (sc.h) {
    const c = L.querySelector('.hcard'), z = p(u, .2, .9);
    c.style.transform = `translateY(${(1 - eo(z)) * 260}px) rotate(${(1 - eo(z)) * -4}deg)`; c.style.opacity = eo(p(u, .2, .5));
    im = c.querySelector('img'); im.style.transform = `scale(${lerp(1.16, 1.03, eo(p(u, .2, len)))})`;
  } else { im = L.querySelector('.full'); im.style.transform = `scale(${lerp(1.16, 1.03, eo(p(u, 0, len)))})`; }
  if (sc.clip) setClip(im, sc.clip, Math.max(0, u - (sc.clipDelay || 0)));
  const tg = L.querySelector('.tag'); if (tg) { const z = p(u, .9, 1.4); tg.style.opacity = z; tg.style.transform = `translateY(${(1 - eo(z)) * 40}px) scale(${lerp(.85, 1, soft(z))})`; }
}
