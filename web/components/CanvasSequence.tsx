'use client';
import { useEffect, useRef } from 'react';
import type { Engine } from '@/lib/engine';
import { FrameLoader, type Manifest } from '@/lib/frames';
import { anchors } from '@/lib/anchors';

export type Stats = { fps: number; worst: number; loaded: number; count: number; size: string };
type Props = { engine: Engine; onReady: () => void; onFail: (m: string) => void; onStats: (s: Stats) => void };

/** Draws the Cycles film to a canvas. Most of the time that is one clean frame; only halfway between two does it blend briefly, so moving never looks double. */
export function CanvasSequence({ engine, onReady, onFail, onStats }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null), video = useRef<HTMLVideoElement>(null);
  useEffect(() => {
    const cv = canvas.current!, ctx = cv.getContext('2d', { alpha: false }); if (!ctx) { onFail('no canvas'); return; }
    let man: Manifest, load: FrameLoader | undefined, portrait: boolean | undefined, dead = false, ready = false, shown = -1, key = '', W = 0, H = 0, prev = 0, dir = 1, n = 0, sum = 0, worst = 0;
    const small = Math.min(innerWidth, innerHeight) < 700 || (navigator.hardwareConcurrency ?? 8) <= 4;
    const pick = () => { const p = innerWidth / innerHeight < 0.95; if (p === portrait) return; portrait = p; load?.destroy(); shown = -1; key = ''; const v = video.current!, src = p ? man.play?.portrait : man.play?.landscape; if (src) { v.preload = 'none'; v.src = src; v.style.objectPosition = p ? '50% 50%' : '62% 50%'; engine.video = v; } const s = p ? man.portrait : man.landscape; load = new FrameLoader(s, small ? 4 : 7, 6, () => { if (load && load.failed > s.count / 3) onFail('frames missing'); engine.wake(); }); };
    const size = () => { const r = cv.parentElement!.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, small ? 1.5 : 2); W = Math.round(r.width * d); H = Math.round(r.height * d); key = ''; if (man) { pick(); engine.wake(); } };
    const ro = new ResizeObserver(size); ro.observe(cv.parentElement!);
    const paint = (im: ImageBitmap, a: number) => { const s = Math.max(W / im.width, H / im.height), w = im.width * s, h = im.height * s; ctx.globalAlpha = a; ctx.drawImage(im, (W - w) * (portrait ? 0.5 : 0.62), (H - h) * 0.5, w, h); };
    const pins = (f: number) => {
      const s = portrait ? man.portrait : man.landscape, i = Math.min(Math.floor(f), s.count - 2), t = f - i, p = engine.current, a0 = s.points[i], a1 = s.points[i + 1], k = Math.max(W / s.w, H / s.h), dpr = W / cv.clientWidth, w = s.w * k / dpr, h = s.h * k / dpr, vw = W / dpr, vh = H / dpr;
      for (const a of anchors) { if (!a.el) continue; const on = p > a.show[0] && p < a.show[1]; if (on !== a.on) { a.on = on; a.el.toggleAttribute('data-on', on); } if (p < a.show[0] - 0.03 || p > a.show[1] + 0.03) continue; const j = man.anchors.indexOf(a.id) * 2; if (j < 0) continue;
        const x = (vw - w) * (portrait ? 0.5 : 0.62) + (a0[j] + (a1[j] - a0[j]) * t) * w, y = (vh - h) * 0.5 + (a0[j + 1] + (a1[j + 1] - a0[j + 1]) * t) * h, flip = a.side === 'left' || x > vw - (vw < 768 ? 125 : 260); if (flip !== a.flip) { a.flip = flip; a.el.classList.toggle('left', flip); } a.el.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`; }
    };
    const render = (p: number, moving: boolean, dt: number) => {
      if (!load || !W) return false; const s = portrait ? man.portrait : man.landscape; let f = p * (s.count - 1);
      if (engine.videoOn && engine.autoplaying) { shown = f; prev = p; load.request(f, 1); pins(f); return false; }
      if (moving) { if (p !== prev) dir = p > prev ? 1 : -1; if (dt) { n++; sum += dt; worst = Math.max(worst, dt); if (n >= 30) { onStats({ fps: 1000 * n / sum, worst, loaded: load.loaded, count: s.count, size: `${s.w}×${s.h}` }); n = sum = worst = 0; } } } prev = p;
      // ease the last fraction onto a whole frame, so a stopped picture is always one sharp render
      const goal = moving ? f : Math.round(f); if (shown < 0) shown = goal; shown += (goal - shown) * (moving ? 1 : 1 - Math.exp(-dt / 70)); if (Math.abs(goal - shown) < 0.004) shown = goal; f = shown;
      load.request(f, dir); const i = Math.floor(f), t = f - i, A = load.get(i), B = t ? load.get(Math.min(i + 1, s.count - 1)) : undefined, near = load.nearest(f); let k: string, base: ImageBitmap | undefined = A, top = B;
      if (!A && !B) { base = near?.[1]; k = 'n' + near?.[0]; load.shown = near?.[0] ?? -1; } else if (!A) { base = B; top = undefined; k = 'b' + i; load.shown = i + 1; } else { k = `${i}:${B ? t.toFixed(3) : 0}`; load.shown = i; }
      if (base && k !== key) { if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; ctx.imageSmoothingQuality = 'high'; } key = k; paint(base, 1); if (top) { const c = Math.min(1, Math.max(0, (t - 0.38) / 0.24)), q = c * c * (3 - 2 * c); if (q) paint(top, q); } if (!ready) { ready = true; onReady(); } }
      engine.exact = shown === goal && !!load.get(Math.round(f)); pins(f); return shown !== goal;
    };
    fetch('film/film.json').then(r => { if (!r.ok) throw new Error('film.json ' + r.status); return r.json(); }).then((m: Manifest) => { if (dead) return; man = m; size(); engine.setRenderer(render); }).catch(e => { if (!dead) onFail(String(e)); });
    return () => { dead = true; ro.disconnect(); load?.destroy(); engine.setRenderer(() => false); };
  }, [engine, onReady, onFail, onStats]);
  return <><canvas ref={canvas} className="h-full w-full" /><video ref={video} muted playsInline preload="none" className="absolute inset-0 h-full w-full object-cover" style={{ opacity: 0 }} /></>;
}
