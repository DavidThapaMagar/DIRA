import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { film as cfg } from './config';

type Listener = (p: number, moving: boolean) => void;

/** One clock for everything: Lenis eases the wheel, ScrollTrigger maps the page to 0..1, a time-based damper
 *  (frame-rate independent) smooths that value, and the GSAP timeline and film canvas both read the result. */
export class Engine {
  target = 0; current = 0; visible = true; autoplaying = false; lenis: Lenis;
  timeline = gsap.timeline({ paused: true });
  private raf = 0; private last = 0; private trigger: ScrollTrigger; private listeners = new Set<Listener>(); private io: IntersectionObserver;
  private render: (p: number, moving: boolean, dt: number) => boolean = () => false; private autoFrom = 0; private dead = false; private ticking = false; private again = false;
  onAutoplay: (on: boolean) => void = () => {};
  /** the 24-per-second film used by "Play the build"; scrolling uses the still frames */
  video?: HTMLVideoElement; videoOn = false; exact = false; private stoppedAt = 0;

  constructor(private section: HTMLElement) {
    gsap.registerPlugin(ScrollTrigger);
    this.timeline.to({}, { duration: 1 }, 0);
    this.lenis = new Lenis({ lerp: 0.16, smoothWheel: true, syncTouch: false, autoRaf: false, anchors: { offset: -72 } }); // touch scrolling stays native
    this.lenis.on('scroll', () => { ScrollTrigger.update(); this.wake(); });
    this.trigger = ScrollTrigger.create({ trigger: section, start: 'top top', end: 'bottom bottom', onUpdate: s => { this.target = s.progress; this.wake(); }, onRefresh: s => { this.target = s.progress; this.wake(); } });
    this.io = new IntersectionObserver(([e]) => { this.visible = e.isIntersecting; if (this.visible) this.wake(); }, { rootMargin: '10% 0px' }); this.io.observe(section);
    for (const e of ['wheel', 'keydown', 'touchstart'] as const) window.addEventListener(e, this.wake, { passive: true });
    document.addEventListener('visibilitychange', this.wake);
    this.target = this.current = this.trigger.progress; this.wake();
  }
  listen(fn: Listener) { this.listeners.add(fn); fn(this.current, false); return () => { this.listeners.delete(fn); }; }
  setRenderer(fn: typeof this.render) { this.render = fn; this.wake(); }
  wake = () => { if (this.ticking) { this.again = true; return; } if (!this.raf && !this.dead && !document.hidden) { this.last = performance.now(); this.raf = requestAnimationFrame(this.tick); } };

  private tick = (now: number) => {
    this.raf = 0; this.ticking = true; this.again = false; const dt = Math.min(Math.max(now - this.last, 0), 100); this.last = now;
    this.lenis.raf(now); if (this.autoplaying) this.stepAutoplay(dt);
    const gap = this.target - this.current, moving = Math.abs(gap) > 4e-5;
    this.current = moving ? this.current + gap * (1 - Math.exp(-dt / cfg.dampingMs)) : this.target;
    if (moving || gap) { this.timeline.progress(this.current); this.listeners.forEach(l => l(this.current, moving)); }
    const busy = this.visible && this.render(this.current, moving, dt); // the canvas reports whether it still has settling to do
    // hand back to the still frames only once the matching one is on the canvas, so nothing jumps
    if (this.videoOn && !this.autoplaying && ((this.exact && !busy && !moving) || Math.abs(this.current - this.stoppedAt) > 0.012)) this.showVideo(false);
    this.ticking = false; // exactly one next frame is ever scheduled
    if (this.again || moving || busy || this.autoplaying || this.lenis.isScrolling) this.raf = requestAnimationFrame(this.tick); // otherwise fully idle
  };

  scrollFor(p: number) { return this.trigger.start + (this.trigger.end - this.trigger.start) * p; }
  go(p: number) { this.stop(); this.lenis.scrollTo(this.scrollFor(p), { duration: 1.6, easing: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2) }); this.wake(); }
  skip() { this.stop(); this.lenis.scrollTo(this.section.offsetTop + this.section.offsetHeight - 60, { duration: 1.2 }); this.wake(); }
  play() {
    if (this.target > 0.995) { this.lenis.scrollTo(this.scrollFor(0), { immediate: true, force: true }); this.target = this.current = 0; this.timeline.progress(0); this.listeners.forEach(l => l(0, false)); this.autoFrom = 0; }
    else this.autoFrom = Math.max(0, this.target);
    this.autoplaying = true; this.onAutoplay(true); this.startVideo();
    for (const e of ['wheel', 'touchstart', 'keydown', 'pointerdown'] as const) window.addEventListener(e, this.stop, { passive: true });
    this.wake();
  }
  stop = () => {
    if (!this.autoplaying) return; this.autoplaying = false; this.onAutoplay(false); this.video?.pause(); this.stoppedAt = this.target; this.wake();
    for (const e of ['wheel', 'touchstart', 'keydown', 'pointerdown'] as const) window.removeEventListener(e, this.stop);
  };
  private usingVideo = false;
  private startVideo() {
    const v = this.video; this.usingVideo = !!v && !v.error && !!v.src; if (!v || !this.usingVideo) return;
    const begin = () => { if (!this.autoplaying) return; v.currentTime = this.autoFrom * v.duration; v.play().catch(() => { this.usingVideo = false; }); };
    if (v.readyState >= 1) begin(); else { v.addEventListener('loadedmetadata', begin, { once: true }); v.addEventListener('error', () => { this.usingVideo = false; this.wake(); }, { once: true }); v.preload = 'auto'; v.load(); }
  }
  private showVideo(on: boolean) { if (on === this.videoOn || !this.video) return; this.videoOn = on; this.video.style.opacity = on ? '1' : '0'; }
  private stepAutoplay(dt: number) {
    const v = this.video;
    if (this.usingVideo && v) { // the video keeps the time; page position, captions and labels follow it
      if (v.readyState >= 2 && !v.seeking && !v.paused) this.showVideo(true);
      if (this.videoOn) { const p = v.ended ? 1 : Math.min(1, v.currentTime / v.duration); this.lenis.scrollTo(this.scrollFor(p), { immediate: true, force: true }); this.target = this.current = p; this.timeline.progress(p); this.listeners.forEach(l => l(p, true)); if (v.ended) this.stop(); }
      return;
    } // counts drawn time, so a stalled browser pauses instead of jumping ahead
    const p = this.autoFrom = Math.min(1, this.autoFrom + dt / (cfg.autoplaySeconds * 1000));
    this.lenis.scrollTo(this.scrollFor(p), { immediate: true, force: true }); if (p >= 1) this.stop();
  }
  destroy() {
    this.dead = true; cancelAnimationFrame(this.raf); this.stop(); this.lenis.destroy(); this.trigger.kill(); this.timeline.kill(); this.io.disconnect();
    for (const e of ['wheel', 'keydown', 'touchstart'] as const) window.removeEventListener(e, this.wake); document.removeEventListener('visibilitychange', this.wake);
  }
}
