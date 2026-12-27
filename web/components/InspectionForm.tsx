'use client';
import { useEffect, useRef, useState } from 'react';
import { business, formEndpoint, serviceNames } from '@/lib/config';
import { Ph } from './Sections';
type V = { name: string; phone: string; email: string; address: string; service: string; details: string };
const blank: V = { name: '', phone: '', email: '', address: '', service: '', details: '' };
const check = (v: V) => { const e: Partial<V> = {}; if (v.name.trim().length < 2) e.name = 'Enter your full name'; if (v.phone.replace(/\D/g, '').length < 10) e.phone = 'Enter a phone number with area code'; if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email.trim())) e.email = 'Enter an email address like name@example.com'; if (v.address.trim().length < 5) e.address = 'Enter the property address'; if (!v.service) e.service = 'Choose a service'; return e; };
export function InspectionForm() {
  const [v, setV] = useState<V>(blank), [err, setErr] = useState<Partial<V>>({}), [state, setState] = useState<'idle' | 'sending' | 'sent' | 'failed' | 'offline'>('idle'); const form = useRef<HTMLFormElement>(null);
  useEffect(() => { const f = (e: Event) => setV(o => ({ ...o, service: (e as CustomEvent<string>).detail })); addEventListener('ask-about', f); return () => removeEventListener('ask-about', f); }, []);
  const set = (k: keyof V) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => { setV({ ...v, [k]: e.target.value }); if (err[k]) setErr({ ...err, [k]: undefined }); };
  async function send(e: React.FormEvent) {
    e.preventDefault(); const bad = check(v); setErr(bad); const first = Object.keys(bad)[0]; if (first) { form.current?.querySelector<HTMLElement>(`[name=${first}]`)?.focus(); return; }
    if (!formEndpoint) { setState('offline'); return; } setState('sending');
    try { const r = await fetch(formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(v) }); if (!r.ok) throw new Error(String(r.status)); setState('sent'); setV(blank); } catch { setState('failed'); }
  }
  const F = (k: keyof V, label: string, type = 'text', auto?: string) => <label className="block font-bold text-navy" key={k}>{label}<input id={`f-${k}`} name={k} type={type} autoComplete={auto} value={v[k]} onChange={set(k)} aria-invalid={!!err[k]} aria-describedby={`e-${k}`} className="field font-medium" /><span id={`e-${k}`} aria-live="polite" className="mt-1 block text-[.95rem] font-semibold text-[#b42318]">{err[k]}</span></label>;
  return (
    <section id="contact" className="bg-[#e9edf2] py-24 md:py-32"><div className="wrap grid gap-12 lg:grid-cols-[1fr_1.25fr] lg:gap-20">
      <div><h2 className="h2">Schedule your free roof inspection</h2><p className="mt-6 text-lg">Tell us where the property is and what you’ve noticed. If water is coming in now, calling is quicker.</p>
        <dl className="mt-10 space-y-4 text-lg">{[['Phone', business.phone], ['Email', business.email], ['Hours', business.hours], ['Service area', business.area]].map(([a, b]) => <div key={a} className="grid grid-cols-[7.5rem_1fr]"><dt className="font-bold text-navy">{a}</dt><dd><Ph>{b}</Ph></dd></div>)}</dl></div>
      {state === 'sent' ? <div role="status" className="self-start border-t-4 border-orange bg-white p-10"><h3 className="h3">Request sent</h3><p className="mt-3 text-lg">Thanks. We have your details and will contact you to arrange the inspection.</p></div> :
        <form ref={form} noValidate onSubmit={send} className="grid gap-x-6 gap-y-4 bg-white p-6 sm:grid-cols-2 md:p-10">
          {F('name', 'Full name', 'text', 'name')}{F('phone', 'Phone number', 'tel', 'tel')}{F('email', 'Email address', 'email', 'email')}{F('address', 'Property address', 'text', 'street-address')}
          <label className="block font-bold text-navy sm:col-span-2">Service required<select id="f-service" name="service" value={v.service} onChange={set('service')} aria-invalid={!!err.service} aria-describedby="e-service" className="field font-medium"><option value="">Choose a service</option>{serviceNames.map(s => <option key={s}>{s}</option>)}<option>Not sure yet</option></select><span id="e-service" aria-live="polite" className="mt-1 block text-[.95rem] font-semibold text-[#b42318]">{err.service}</span></label>
          <label className="block font-bold text-navy sm:col-span-2">Additional details (optional)<textarea id="f-details" name="details" rows={4} value={v.details} onChange={set('details')} className="field font-medium" /></label>
          <div className="sm:col-span-2"><button type="submit" disabled={state === 'sending'} className="btn w-full disabled:opacity-60 sm:w-auto">{state === 'sending' ? 'Sending' : 'Request my free inspection'}</button>
            <p role="status" className="mt-4 font-semibold text-navy">{state === 'offline' && 'Your request was not sent: this form isn’t connected to an inbox yet.'}{state === 'failed' && 'Your request didn’t go through. Check your connection and try again. Your details are still here.'}</p></div>
        </form>}
    </div></section>
  );
}
