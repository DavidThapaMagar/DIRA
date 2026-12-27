'use client';
import { anchors } from '@/lib/anchors';
/** The film's own camera track moves these, so they stay fixed to the same spot on the house. */
export const Markers = () => <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">{anchors.map(a => <div key={a.id} ref={el => { a.el = el; a.on = undefined; a.flip = undefined; }} className={`pin ${a.minor ? 'minor' : ''}`}><span className="ring" /><span className="tag">{a.label}</span></div>)}</div>;
