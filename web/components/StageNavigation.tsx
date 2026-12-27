'use client';
import { useEffect, useRef } from 'react';
import type { Engine } from '@/lib/engine';
import { stages } from '@/lib/config';
export function StageNavigation({ engine }: { engine: Engine }) {
  const bar = useRef<HTMLSpanElement>(null), top = useRef<HTMLSpanElement>(null), list = useRef<HTMLOListElement>(null);
  useEffect(() => { let was = -1; return engine.listen(p => {
    let i = stages.findIndex(s => p < s.to); if (i < 0) i = stages.length - 1; const s = stages[i], along = (i + Math.min(1, (p - s.from) / (s.to - s.from))) / stages.length;
    if (bar.current) bar.current.style.transform = `scaleY(${Math.min(1, along * stages.length / (stages.length - 1))})`; if (top.current) top.current.style.transform = `scaleX(${p})`;
    if (i === was) return; was = i; list.current?.querySelectorAll('button').forEach((b, k) => { b.toggleAttribute('data-on', k === i); b.toggleAttribute('data-past', k < i); if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); }); }); }, [engine]);
  return (
    <nav aria-label="Film chapters">
      <span className="absolute bottom-0 left-0 h-1 w-full bg-navy/15 md:hidden"><span ref={top} className="block h-full w-full origin-left bg-orange" style={{ transform: 'scaleX(0)' }} /></span>
      <div className="absolute right-7 top-1/2 hidden -translate-y-1/2 md:block">
        <span className="absolute bottom-5 right-[4.5px] top-5 w-0.5 bg-white/60"><span ref={bar} className="block h-full w-full origin-top bg-orange" style={{ transform: 'scaleY(0)' }} /></span>
        <ol ref={list} className="relative flex h-[22rem] flex-col justify-between">{stages.map(s => <li key={s.id}><button type="button" onClick={() => engine.go(s.jump)} className="stage flex h-10 w-full items-center justify-end gap-3 text-sm font-bold text-navy"><span>{s.label}</span><i /></button></li>)}</ol>
      </div>
    </nav>
  );
}
