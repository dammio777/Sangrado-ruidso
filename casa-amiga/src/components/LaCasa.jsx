import { asset, PERRO } from '../data'
import { gsap, useMM, MOTION } from '../lib/motion'

const MINI = [
  { img: 'img/casa-interior.jpg', alt: 'Interior de la galería con sofá verde, repisas y plantas', t: 'Interior' },
  { img: 'img/repisa-lampara.jpg', alt: 'Lámpara-hongo roja con puntos blancos sobre una mesa de hierro', t: 'La lámpara-hongo' },
  { img: 'img/casa-interior-2.jpg', alt: 'Cuadros, plantas y ropa en la pared blanca de la galería', t: 'Cuadros y plantas' },
  { img: 'img/perro-anfitrion.jpg', alt: 'El husky de la casa recostado en el pasto, frente a la cabaña', t: PERRO || 'El anfitrión', perro: true },
]

/* 09 — LA CASA: mini galería del espacio */
export default function LaCasa() {
  const ref = useMM((mm) => {
    mm.add(MOTION, () => {
      gsap.from('.mini', { y: 50, opacity: 0, duration: 0.9, stagger: 0.08, ease: 'power3.out', scrollTrigger: { trigger: '.mini-grid', start: 'top 85%' } })
    })
  }, [])
  return (
    <section ref={ref} id="la-casa" className="bg-hueso py-24 sm:py-32">
      <div className="wrap">
        <div className="mb-12 grid gap-6 lg:grid-cols-2 lg:items-end">
          <div>
            <p className="eyebrow mb-4">09 — La casa</p>
            <h2 className="titulo text-[clamp(3rem,7vw,7rem)] text-tinta">La casa<br />por dentro</h2>
          </div>
          <p className="max-w-md text-tinta/75 lg:justify-self-end">Una cabaña de madera entre pinos: repisas, plantas, luz cálida y un anfitrión de cuatro patas.</p>
        </div>
        <ul className="mini-grid grid grid-cols-2 gap-4 sm:gap-6 lg:grid-cols-4">
          {MINI.map((m) => (
            <li key={m.img} className="mini group relative" data-reveal>
              <div className="aspect-[4/5] overflow-hidden rounded-[20px] bg-white">
                <img src={asset(m.img)} alt={m.alt} loading="lazy" className={`h-full w-full object-cover transition-transform duration-700 group-hover:scale-105 ${m.perro ? 'object-[62%_50%]' : ''}`} />
              </div>
              {m.perro ? (
                <p className="absolute -bottom-4 right-2 -rotate-6 rounded-xl bg-white px-3 py-1 font-script text-[2.1rem] leading-none text-canela shadow-md">{m.t}</p>
              ) : (
                <p className="cedula mt-3 text-canela">{m.t}</p>
              )}
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
