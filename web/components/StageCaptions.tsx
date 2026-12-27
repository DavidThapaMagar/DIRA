'use client';
import { useLayoutEffect, useRef } from 'react';
import gsap from 'gsap';
import type { Engine } from '@/lib/engine';
import { business, stages } from '@/lib/config';
/** Captions are tweens on the same scrubbed timeline, so they reverse exactly with the build. */
export function StageCaptions({ engine }: { engine: Engine }) {
  const root = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const ctx = gsap.context(() => {
      stages.forEach((s, i) => {
        const box = root.current!.children[i], rest = box.querySelectorAll('.rest,.cap'), tl = engine.timeline, [a, b] = s.show; gsap.set(box, { autoAlpha: a < 0 ? 1 : 0 });
        if (a >= 0) { tl.set(box, { autoAlpha: 1 }, a); tl.fromTo(rest, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.013, stagger: 0.003, ease: 'power2.out', immediateRender: true }, a); }
        if (b <= 1) { tl.to(rest, { opacity: 0, y: -22, duration: 0.012, stagger: 0.0012, ease: 'power1.in' }, b); tl.set(box, { autoAlpha: 0 }, b + 0.018); }
      });
      const p = engine.current; engine.timeline.progress(0.5).progress(Math.max(p, 1e-5));
    }, root);
    return () => ctx.revert();
  }, [engine]);
  return (
    <div ref={root} className="absolute inset-0">
      {stages.map((s, i) => { const H = i === 0 ? 'h1' : 'h2'; return (
        <div key={s.id} className="caption absolute left-6 right-6 top-[5.5rem] md:bottom-32 md:left-10 md:right-auto md:top-auto md:max-w-[min(25.5rem,34vw)] portrait:md:top-28 portrait:md:bottom-auto portrait:md:max-w-xl">
          {i === 0 && <p className="rest mb-3 font-bold">{business.name}</p>}
          <H className="cap">{s.title}</H>
          {s.text && <p className="rest mt-4 max-w-sm text-base font-medium md:text-lg">{s.text}</p>}
          {s.list && <ul className="mt-4 text-base font-semibold md:mt-5 md:text-lg md:leading-8">{s.list.map(l => <li key={l} className="rest">{l}</li>)}</ul>}
          {s.cta && <div className="rest mt-5 flex flex-wrap gap-3 md:mt-7">{s.cta.map(([t, h], k) => <a key={t} href={h} className={k ? 'btn2' : 'btn'}>{t}</a>)}</div>}
        </div>); })}
    </div>
  );
}
