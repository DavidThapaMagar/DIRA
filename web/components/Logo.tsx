import { business } from '@/lib/config';
export const Logo = () => (
  <span className="flex items-center gap-3"><svg viewBox="0 0 44 36" width="44" height="36" aria-hidden="true"><path d="M3 21 22 5l19 16" fill="none" stroke="#F97316" strokeWidth="6" strokeLinejoin="miter" /><path d="M10 25 22 15l12 10v9H10z" fill="currentColor" /></svg>
    <span className="leading-none"><b className="block text-[1.35rem] font-extrabold tracking-[-.03em]">{business.short}</b><span className="mt-1 block text-[.78rem] font-semibold">{business.tagline}</span></span></span>
);
