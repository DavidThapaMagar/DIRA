'use client';
import { useState } from 'react';
import { business, faqs, nav, reviews, serviceNames, services, steps } from '@/lib/config';
import { Logo } from './Logo';
export const Ph = ({ children }: { children: string }) => children.startsWith('[') ? <em className="ph" title="Placeholder: edit in lib/config.ts">{children}</em> : <>{children}</>;
export const askAbout = (service: string) => dispatchEvent(new CustomEvent('ask-about', { detail: service }));

export function Services() {
  return (
    <section id="services" className="bg-white py-24 md:py-32"><div className="wrap">
      <h2 className="h2 max-w-3xl">Our services</h2><p className="mt-5 max-w-xl text-lg">Roofing first, plus the siding, gutters and fencing around it. Choose any service to ask about it.</p>
      <div className="mt-16 space-y-20">{services.map((g, i) => (
        <div key={g.group} className={`grid gap-8 lg:gap-14 ${i % 2 ? 'lg:grid-cols-[1fr_1.15fr]' : 'lg:grid-cols-[1.15fr_1fr]'}`}>
          <img src={g.image} alt={g.alt} width="1400" height="875" loading="lazy" className={`aspect-[16/10] w-full object-cover lg:h-full ${i % 2 ? 'lg:order-2' : ''}`} />
          <div><h3 className="h3 mb-4">{g.group}</h3><ul className="border-t border-navy/20">{g.items.map(([n, d]) => <li key={n} className="border-b border-navy/20"><a href="#contact" onClick={() => askAbout(n)} className="group grid grid-cols-[1fr_auto] items-center gap-4 py-4"><span><b className="block text-lg text-navy group-hover:underline group-hover:decoration-orange group-hover:decoration-2 group-hover:underline-offset-4">{n}</b><span>{d}</span></span><span aria-hidden="true" className="text-xl text-navy transition-transform group-hover:translate-x-1">→</span></a></li>)}</ul></div>
        </div>))}</div>
    </div></section>
  );
}
export function Systems() {
  const S = [{ t: 'Residential roofing', img: 'img/metal.webp', alt: 'A standing seam metal porch roof below a charcoal shingle roof', d: 'Pitched roofs shed water quickly, so the work is in the layers, valleys and edges.', l: ['Architectural shingles for main roof slopes', 'Standing seam metal for porches and accents', 'Membrane for flat additions', 'Gutters, siding and fencing to match'], s: 'Residential Roofing' }, { t: 'Commercial roofing', img: 'img/commercial.webp', alt: 'A low-rise commercial building with a white flat roof, rooftop units and metal cladding', d: 'Low-slope roofs drain slowly, so seams, drains and rooftop equipment get the most attention.', l: ['Flat membrane roofs, with sealed seams', 'Metal roofing and edge details', 'Flashing around units, vents and skylights', 'Inspections and leak repair'], s: 'Commercial Roofing' }];
  return (
    <section id="systems" className="bg-navy text-white"><div className="grid lg:grid-cols-2">{S.map((x, i) => (
      <div key={x.t} className={i ? 'max-lg:border-t lg:border-l border-white/20' : ''}><img src={x.img} alt={x.alt} width="1400" height="875" loading="lazy" className="aspect-[16/10] w-full object-cover" />
        <div className="px-6 py-14 md:px-12 md:py-20"><h2 className="h2 !text-white">{x.t}</h2><p className="mt-5 max-w-md text-lg text-white/90">{x.d}</p><ul className="mt-7 space-y-2 text-lg">{x.l.map(l => <li key={l} className="flex gap-3"><span aria-hidden="true" className="mt-[.8em] h-0.5 w-4 shrink-0 bg-orange" />{l}</li>)}</ul><a href="#contact" onClick={() => askAbout(x.s)} className="btn2 mt-9 [--h:var(--color-navy)] [--l:var(--color-white)]">Ask about {x.t.toLowerCase()}</a></div></div>))}</div></section>
  );
}
export function About() {
  return (
    <section id="about" className="bg-white pt-24 md:pt-32"><div className="wrap grid gap-8 lg:grid-cols-[1fr_1.4fr] lg:gap-16"><h2 className="h2">About DiRa</h2>
      <div className="text-lg md:text-xl md:leading-relaxed"><p>{business.name} looks after the outside of a building: the roof first, then the siding, gutters and fencing that go with it. One company can inspect it, repair it or replace it.</p><p className="mt-5"><Ph>{business.story}</Ph></p></div></div></section>
  );
}
export function Process() {
  return (
    <section id="process" className="bg-white py-24 md:py-32"><div className="wrap"><h2 className="h2 max-w-2xl">Our process</h2>
      <ol className="mt-14 grid gap-x-8 gap-y-10 md:grid-cols-5">{steps.map(([t, d], i) => <li key={t} className="border-t-4 border-navy pt-5 first:border-orange"><span className="text-4xl font-extrabold tracking-tight text-navy">{i + 1}</span><h3 className="mt-3 text-xl font-bold leading-tight">{t}</h3><p className="mt-2">{d}</p></li>)}</ol></div></section>
  );
}
export function Storm() {
  return (
    <section id="storm" className="bg-[#e9edf2] py-24 md:py-32"><div className="wrap grid gap-12 lg:grid-cols-[1fr_1.1fr] lg:gap-16">
      <div><h2 className="h2">Storm damage and insurance help</h2><p className="mt-6 text-lg">After hail or high wind, good records make a claim easier. We inspect the roof, photograph what we find and explain it in plain language, so you know where you stand before you file.</p>
        <div className="mt-9 flex flex-wrap gap-3"><a href="#contact" onClick={() => askAbout('Storm, Wind and Hail Damage Repair')} className="btn">Get storm damage checked</a><a href="#contact" onClick={() => askAbout('Insurance Claim Assistance')} className="btn2">Ask about a claim</a></div>
        <p className="mt-6 text-base">You file the claim, and your insurer decides what your policy covers.</p></div>
      <div className="bg-white p-7 md:p-10"><h3 className="h3">What we document</h3><ul className="mt-5 grid gap-x-8 gap-y-2 text-lg sm:grid-cols-2">{['Missing or creased shingles', 'Hail marks', 'Lifted edges', 'Bent or worn flashing', 'Dented gutters', 'Signs of leaks inside'].map(x => <li key={x} className="border-b border-navy/15 py-2">{x}</li>)}</ul>
        <h3 className="h3 mt-10">How we help</h3><ol className="mt-5 space-y-3 text-lg">{['Inspect the roof and note the date of the storm.', 'Give you photos and a written summary of the damage.', 'Go through our findings with your adjuster if you’d like us there.', 'Complete the repairs you approve.'].map((x, i) => <li key={x} className="flex gap-4"><b className="text-navy">{i + 1}</b>{x}</li>)}</ol></div>
    </div></section>
  );
}
export function BeforeAfter() {
  const [x, setX] = useState(50);
  return (
    <section id="work" className="bg-white py-24 md:py-32"><div className="wrap"><div className="grid gap-5 md:grid-cols-2 md:items-end"><h2 className="h2">Before and after</h2><p className="text-lg">Drag across the house to compare. This is a 3D illustration of the home above, not a customer project. Real project photos will go here.</p></div>
      <div className="ba relative mt-12 aspect-[16/10] select-none overflow-hidden bg-[#dfe5ea]"><img src="img/after.webp" alt="After: charcoal shingles, metal porch roof, white siding and new gutters" width="1400" height="875" loading="lazy" className="absolute inset-0 h-full w-full object-cover" />
        <img src="img/before.webp" alt="Before: aging brown shingles, faded siding and worn gutters" width="1400" height="875" loading="lazy" className="absolute inset-0 h-full w-full object-cover" style={{ clipPath: `inset(0 ${100 - x}% 0 0)` }} />
        <span className="absolute left-4 top-4 bg-navy px-3 py-1 font-bold text-white transition-opacity" style={{ opacity: x < 14 ? 0 : 1 }}>Before</span><span className="absolute right-4 top-4 bg-navy px-3 py-1 font-bold text-white transition-opacity" style={{ opacity: x > 86 ? 0 : 1 }}>After</span>
        <span aria-hidden="true" className="absolute inset-y-0 w-1 -translate-x-1/2 bg-orange" style={{ left: `${x}%` }}><span className="absolute left-1/2 top-1/2 grid h-12 w-12 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-orange text-lg font-extrabold text-navy">↔</span></span>
        <input type="range" min="0" max="100" value={x} onChange={e => setX(+e.target.value)} aria-label="Compare before and after" aria-valuetext={`${x}% before, ${100 - x}% after`} /></div></div></section>
  );
}
export function Reviews() {
  return (
    <section id="reviews" className="bg-[#e9edf2] py-24 md:py-28"><div className="wrap"><h2 className="h2">Customer reviews</h2>
      {reviews.length ? <div className="mt-12 grid gap-10 md:grid-cols-3">{reviews.map(r => <figure key={r.name} className="border-t-4 border-orange pt-5"><blockquote className="text-xl leading-relaxed">“{r.quote}”</blockquote><figcaption className="mt-4 font-bold text-navy">{r.name}{r.town && <span className="block font-medium text-charcoal">{r.town}</span>}</figcaption></figure>)}</div>
        : <div className="mt-10 grid gap-8 md:grid-cols-3">{[1, 2, 3].map(i => <figure key={i} className="border-2 border-dashed border-gray p-7"><blockquote className="text-xl"><Ph>[Verified customer review]</Ph></blockquote><figcaption className="mt-6"><Ph>[Customer name, town]</Ph></figcaption></figure>)}</div>}
    </div></section>
  );
}
export function Faq() {
  return (
    <section id="faq" className="bg-white py-24 md:py-32"><div className="wrap grid gap-10 lg:grid-cols-[1fr_1.7fr]"><h2 className="h2">Frequently asked questions</h2>
      <div className="border-t border-navy/20">{faqs.map(([q, a]) => <details key={q} className="border-b border-navy/20"><summary className="flex min-h-16 items-center justify-between gap-6 py-4 text-xl font-bold text-navy"><h3 className="tracking-[-.015em]">{q}</h3><span aria-hidden="true" className="plus text-3xl font-light leading-none">+</span></summary><p className="max-w-2xl pb-6 pr-8 text-lg">{a}</p></details>)}</div></div></section>
  );
}
export function Footer() {
  const social = business.social;
  return (
    <footer className="bg-navy pb-10 pt-20 text-white"><div className="wrap"><div className="grid gap-12 md:grid-cols-[1.3fr_.7fr_1.6fr_1fr]">
      <div><Logo /><p className="mt-6 max-w-xs text-white/90">Roofing, siding, gutters and fencing for homes and commercial buildings.</p></div>
      <nav aria-label="Footer"><h2 className="mb-4 text-lg font-bold !text-white">Explore</h2><ul className="space-y-1">{nav.map(n => <li key={n.label}><a className="link inline-block py-1.5" href={n.href}>{n.label}</a></li>)}</ul></nav>
      <div><h2 className="mb-4 text-lg font-bold !text-white">Services</h2><ul className="gap-x-8 sm:columns-2">{serviceNames.map(s => <li key={s}><a className="link inline-block py-1.5" href="#contact" onClick={() => askAbout(s)}>{s}</a></li>)}</ul></div>
      <div><h2 className="mb-4 text-lg font-bold !text-white">Contact</h2><ul className="space-y-3">{[business.phone, business.email, business.address, business.hours, business.area].map(x => <li key={x}><Ph>{x}</Ph></li>)}</ul><ul className="mt-6 space-y-1">{social.map(s => <li key={s.label}>{s.href ? <a className="link" href={s.href}>{s.label}</a> : <Ph>{`[${s.label} link]`}</Ph>}</li>)}</ul></div>
    </div><div className="mt-16 flex flex-wrap items-center justify-between gap-4 border-t border-white/25 pt-6 text-sm"><p>© {new Date().getFullYear()} {business.name}</p><button type="button" className="link min-h-11" onClick={() => { dispatchEvent(new Event('toggle-stats')); document.getElementById('film')?.scrollIntoView(); }}>Measure film speed on this device</button></div></div></footer>
  );
}
