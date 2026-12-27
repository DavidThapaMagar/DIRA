/** Loads the rendered film coarse to fine, nearest frames first, and keeps only a small window decoded. */
export type Sequence = { dir: string; count: number; w: number; h: number; points: number[][]; step?: number };
export type Manifest = { anchors: string[]; landscape: Sequence; portrait: Sequence; play?: { landscape: string; portrait: string } };

export class FrameLoader {
  private blobs: (Blob | undefined)[]; private images = new Map<number, ImageBitmap>(); private decoding = new Set<number>(); private queue: number[]; private active = 0; private tries: number[]; private focus = 0; private dir = 1; private dead = false;
  loaded = 0; failed = 0;
  constructor(private seq: Sequence, private window_: number, private lanes: number, private onChange: () => void) {
    this.blobs = new Array(seq.count); this.tries = new Array(seq.count).fill(0); const seen = new Set<number>(); this.queue = [];
    for (const step of [16, 8, 4, 2, 1]) for (let i = 0; i < seq.count; i += step) if (!seen.has(i)) { seen.add(i); this.queue.push(i); }
    this.coarse = Math.ceil(seq.count / 8) + 1; this.pump();
  }
  private coarse: number;
  private next() { // finish the coarse pass first, then favour whatever is closest to the viewer and ahead of them
    if (this.loaded < this.coarse) return this.queue.shift();
    let best = -1, score = Infinity; for (let q = 0; q < this.queue.length; q++) { const d = (this.queue[q] - this.focus) * this.dir, s = (d >= 0 ? d : -d * 1.8) + (Math.abs(d) > 14 ? q * 0.4 : 0); if (s < score) { score = s; best = q; } }
    return best < 0 ? undefined : this.queue.splice(best, 1)[0];
  }
  private pump() {
    while (!this.dead && this.active < this.lanes) {
      const i = this.next(); if (i === undefined) return; this.active++;
      fetch(`${this.seq.dir}/${String(i * (this.seq.step ?? 1)).padStart(3, '0')}.webp`).then(r => { if (!r.ok) throw new Error(String(r.status)); return r.blob(); })
        .then(b => { this.blobs[i] = b; this.loaded++; this.request(this.focus, this.dir); this.onChange(); })
        .catch(() => { if (++this.tries[i] < 3) setTimeout(() => { this.queue.push(i); this.pump(); }, 600 * this.tries[i]); else { this.failed++; this.onChange(); } })
        .finally(() => { this.active--; this.pump(); });
    }
  }
  /** say where the viewer is; decodes around that point and drops what is far away */
  request(at: number, dir: number) {
    this.focus = at; this.dir = dir || 1; const c = Math.round(at), n = this.window_; const want: number[] = [];
    for (let k = 0; k <= n; k++) for (const s of k ? [this.dir, -this.dir] : [1]) { const i = c + k * s; if (i >= 0 && i < this.seq.count && (s === this.dir || k <= n / 2)) want.push(i); }
    for (const [i, im] of this.images) if (Math.abs(i - c) > n + 3 && i !== this.shown) { im.close(); this.images.delete(i); }
    for (const i of want) { if (this.decoding.size >= 4) break; this.decode(i); }
    if (!this.nearest(at)) { let b = -1; for (let i = 0; i < this.seq.count; i++) if (this.blobs[i] && (b < 0 || Math.abs(i - c) < Math.abs(b - c))) b = i; if (b >= 0) this.decode(b); }
  }
  shown = -1;
  private decode(i: number) {
    const b = this.blobs[i]; if (!b || this.images.has(i) || this.decoding.has(i)) return; this.decoding.add(i);
    createImageBitmap(b).then(im => { if (this.dead) return im.close(); this.images.set(i, im); }).catch(() => { this.blobs[i] = undefined; }).finally(() => { this.decoding.delete(i); if (!this.dead) { this.onChange(); } });
  }
  get(i: number) { return this.images.get(i); }
  nearest(at: number): [number, ImageBitmap] | undefined { let r: [number, ImageBitmap] | undefined; for (const e of this.images) if (!r || Math.abs(e[0] - at) < Math.abs(r[0] - at)) r = e; return r; }
  destroy() { this.dead = true; this.images.forEach(i => i.close()); this.images.clear(); this.queue = []; }
}
