/** Markers pinned to points on the house. Positions are tracked in Blender (film/anchors.json) and arrive in film.json. show = scroll range. */
export type Anchor = { id: string; label: string; show: [number, number]; side?: 'left' | 'right'; kind: 'inspect' | 'system'; el?: HTMLElement | null; on?: boolean; flip?: boolean; minor?: boolean };
export const anchors: Anchor[] = [
  { id: 'flash', label: 'Worn flashing', show: [0.142, 0.243], kind: 'inspect', side: 'left' },
  { id: 'missing', label: 'Missing shingle', show: [0.152, 0.243], kind: 'inspect' },
  { id: 'lifted', label: 'Lifted edges', show: [0.162, 0.243], kind: 'inspect', minor: true },
  { id: 'hail', label: 'Hail marks', side: 'left', show: [0.172, 0.243], kind: 'inspect', minor: true },
  { id: 'leak', label: 'Possible leak', show: [0.182, 0.243], kind: 'inspect' },
  { id: 'shingle', label: 'Shingle roofing', show: [0.492, 0.592], kind: 'system' },
  { id: 'metal', label: 'Metal roofing', show: [0.542, 0.592], kind: 'system' },
  { id: 'flat', label: 'Flat roofing', show: [0.55, 0.592], kind: 'system' },
];
