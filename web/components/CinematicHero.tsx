'use client';
import { useCallback, useEffect, useRef, useState } from 'react';
import { Engine } from '@/lib/engine';
import { StageCaptions } from './StageCaptions';
import { StageNavigation } from './StageNavigation';
import { PlaybackControls } from './PlaybackControls';
import { Markers } from './Markers';
import { business, stages } from '@/lib/config';
import { CanvasSequence, type Stats } from './CanvasSequence';

export function CinematicHero() {
  const section = useRef<HTMLElement>(null); const [engine, setEngine] = useState<Engine>(); const [ready, setReady] = useState(false); const [failed, setFailed] = useState(false); const [reduced, setReduced] = useState<boolean>();
  const [showStats, setShowStats] = useState(false); const readout = useRef<HTMLDivElement>(null);
  useEffect(() => { const q = matchMedia('(prefers-reduced-motion: reduce)'); const f = () => setReduced(q.matches); f(); q.addEventListener('change', f); return () => q.removeEventListener('change', f); }, []);
  useEffect(() => { if (reduced !== false || failed) return; history.scrollRestoration = 'manual'; const e = new Engine(section.current!); setEngine(e); (window as unknown as { __film: Engine }).__film = e; return () => { e.destroy(); setEngine(undefined); }; }, [reduced, failed]);
  useEffect(() => { const f = () => setShowStats(v => !v); addEventListener('toggle-stats', f); return () => removeEventListener('toggle-stats', f); }, []);
  const onStats = useCallback((s: Stats) => { if (readout.current) readout.current.textContent = `${s.fps.toFixed(0)} fps · slowest frame ${s.worst.toFixed(0)} ms · ${s.loaded}/${s.count} frames loaded · ${s.size}`; }, []);
  const onReady = useCallback(() => setReady(true), []); const onFail = useCallback((m: string) => { console.error('Film:', m); setFailed(true); }, []);

  if (reduced || failed) return <StaticHero failed={failed} />;
  return (
    <section ref={section} id="film" aria-label="How we rebuild a home's exterior" className="relative h-[560vh] bg-white md:h-[650vh]">
      <div className="sticky top-0 h-dvh w-full overflow-hidden">
        <picture><source media="(max-aspect-ratio: 1/1)" srcSet="poster-mobile.webp" /><img src="poster.webp" alt="" className="absolute inset-0 h-full w-full object-cover" /></picture>
        <div className={`absolute inset-0 transition-opacity duration-700 ${ready ? 'opacity-100' : 'opacity-0'}`} aria-hidden="true">{engine && <CanvasSequence engine={engine} onReady={onReady} onFail={onFail} onStats={onStats} />}</div>
        <div className="scrim pointer-events-none absolute inset-0" />
        {engine && <><Markers /><StageCaptions engine={engine} /><StageNavigation engine={engine} /><PlaybackControls engine={engine} ready={ready} /></>}
        {showStats && <div ref={readout} className="absolute right-4 top-24 z-30 bg-navy px-3 py-2 text-xs tabular-nums text-white">Scroll to measure</div>}
      </div>
    </section>
  );
}
function StaticHero({ failed }: { failed: boolean }) {
  return (
    <section id="film" className="bg-white pt-24"><div className="wrap grid items-center gap-10 pb-16 lg:grid-cols-[1fr_1.35fr]">
      <div><p className="mb-3 font-bold text-navy">{business.name}</p><h1 className="cap">{stages[0].title}</h1><p className="mt-5 text-lg">{stages[0].text}</p><div className="mt-7 flex flex-wrap gap-3"><a className="btn" href="#contact">Get a Free Roof Inspection</a><a className="btn2" href="#services">Explore Our Services</a></div>{failed && <p className="mt-5 text-sm">The interactive version couldn’t run in this browser, so this is the finished house.</p>}</div>
      <img src="img/after.webp" width="1400" height="875" alt="A white two-story home with a new charcoal shingle roof, metal porch roof and gutters" className="w-full" />
    </div></section>
  );
}
