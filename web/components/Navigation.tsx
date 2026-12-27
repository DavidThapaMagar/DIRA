'use client';
import { useEffect, useState } from 'react';
import { business, nav } from '@/lib/config';
import { Logo } from './Logo';
export function Navigation() {
  const [open, setOpen] = useState(false);
  useEffect(() => { if (!open) return; const f = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false); addEventListener('keydown', f); return () => removeEventListener('keydown', f); }, [open]);
  return (
    <header className="fixed inset-x-0 top-0 z-40 bg-white text-navy shadow-[0_1px_0_rgb(11_31_58/.12)]">
      <div className="mx-auto flex max-w-[100rem] items-center justify-between gap-6 px-6 py-3 lg:px-10">
        <a href="#film" aria-label={`${business.name}, home`}><Logo /></a>
        <nav aria-label="Main" className="hidden items-center gap-7 whitespace-nowrap font-semibold lg:flex">{nav.map(n => <a key={n.label} href={n.href} className="link py-3">{n.label}</a>)}<a href="#contact" className="btn !min-h-11 !px-5">Free Inspection</a></nav>
        <button type="button" className="-mr-3 min-h-11 px-3 font-bold lg:hidden" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>{open ? 'Close' : 'Menu'}</button>
      </div>
      {open && <nav id="menu" aria-label="Main" className="flex h-[calc(100dvh-3.75rem)] flex-col gap-1 overflow-auto bg-white px-6 pt-6 lg:hidden">{nav.map(n => <a key={n.label} href={n.href} onClick={() => setOpen(false)} className="py-3 text-3xl font-extrabold tracking-[-.03em]">{n.label}</a>)}<a href="#contact" onClick={() => setOpen(false)} className="btn mt-5">Free Inspection</a></nav>}
    </header>
  );
}
