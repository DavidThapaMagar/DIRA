'use client';
import { useEffect, useRef, useState } from 'react';
import type { Engine } from '@/lib/engine';

export function PlaybackControls({ engine, ready }: { engine: Engine; ready: boolean }) {
  const [on, setOn] = useState(false), [done, setDone] = useState(false); const hint = useRef<HTMLSpanElement>(null);
  useEffect(() => { engine.onAutoplay = setOn; let was = false; return engine.listen(p => { const d = p > 0.992; if (d !== was) { was = d; setDone(d); } if (hint.current) hint.current.style.opacity = p < 0.02 ? '1' : '0'; }); }, [engine]);
  // the button's own pointerdown would cancel autoplay first, so remember what it was showing
  const wasOn = useRef(false);
  return (
    <>
      <div className="absolute bottom-[calc(1rem+env(safe-area-inset-bottom))] left-6 flex items-center gap-6 md:bottom-8 md:left-10">
        <button type="button" className="ctl" onPointerEnter={() => { const v = engine.video; if (v && v.preload === 'none') v.preload = 'auto'; }} onPointerDownCapture={() => { wasOn.current = on; }} onClick={() => { if (wasOn.current || engine.autoplaying) engine.stop(); else engine.play(); wasOn.current = false; }}>{on ? 'Pause' : done ? 'Replay' : 'Play the build'}</button>
        <button type="button" className="ctl" onClick={() => engine.skip()}>Skip</button>
        <span role="status" className={`text-sm font-semibold text-white transition-opacity ${ready ? 'opacity-0' : ''}`}>{ready ? '' : 'Loading the film'}</span>
      </div>
      <span ref={hint} aria-hidden="true" className="absolute bottom-10 right-28 hidden rounded-[3px] bg-navy px-3 py-1.5 text-sm font-bold text-white transition-opacity duration-300 md:block">Scroll to start the project</span>
    </>
  );
}
