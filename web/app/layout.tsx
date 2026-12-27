import type { Metadata, Viewport } from 'next';
import './fonts.css';
import './globals.css';
export const metadata: Metadata = { title: 'DiRa Roofing and Constructions', description: 'Residential and commercial roofing, siding, gutters, fencing, storm damage repair and free roof inspections. Scroll to watch a whole exterior rebuilt.', other: { 'claude:search': 'Website for DiRa Roofing and Constructions. It opens with a scroll-controlled 3D film: a two-story home in daylight is inspected, its roof removed and rebuilt layer by layer, then siding, gutters and a fence go on. Below are services, process, storm help, a before and after slider, questions and a free inspection form. Bright white, navy and orange look.' } };
export const viewport: Viewport = { width: 'device-width', initialScale: 1, themeColor: '#F8F8F6' };
export default function Layout({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
