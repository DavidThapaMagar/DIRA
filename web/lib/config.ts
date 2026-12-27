/** ---------------------------------------------------------------
 *  Everything DiRa may want to edit: business details, copy, film timing.
 *  Anything written as [In brackets] is a placeholder and shows as one on the site.
 *  --------------------------------------------------------------- */
export const business = {
  name: 'DiRa Roofing and Constructions', short: 'DiRa', tagline: 'Roofing and Constructions',
  phone: '[Phone number]', email: '[Email address]', address: '[Business address]', hours: '[Business hours]', area: '[Service area]',
  story: '[Your story: who runs DiRa, how it started, and the towns you serve]',
  social: [{ label: 'Facebook', href: '' }, { label: 'Instagram', href: '' }, { label: 'Google reviews', href: '' }],
};
/** Where the inspection form is sent (any endpoint that accepts JSON by POST). Empty = the form says it isn't connected. */
export const formEndpoint = process.env.NEXT_PUBLIC_FORM_ENDPOINT ?? '';

export const nav = [{ label: 'Home', href: '#film' }, { label: 'Services', href: '#services' }, { label: 'About Us', href: '#about' }, { label: 'Our Work', href: '#work' }, { label: 'Contact', href: '#contact' }];

export type Stage = { id: string; label: string; from: number; to: number; show: [number, number]; jump: number; title: string; text?: string; list?: string[]; cta?: [string, string][] };
/** from/to: rail span. show: when the caption is on screen. jump: where the rail button lands. */
export const stages: Stage[] = [
  { id: 'intro', label: 'Your home', from: 0, to: 0.12, show: [-1, 0.1], jump: 0, title: 'Protection Starts at the Top.', text: 'Residential and commercial roofing built to protect what matters most.', cta: [['Get a Free Roof Inspection', '#contact'], ['Explore Our Services', '#services']] },
  { id: 'inspect', label: 'Inspection', from: 0.12, to: 0.25, show: [0.135, 0.233], jump: 0.2, title: 'Every Great Roof Starts With an Inspection.', list: ['Free Roof Inspections', 'Storm, Wind and Hail Damage Repair', 'Emergency and Leak Repair', 'Insurance Claim Assistance'] },
  { id: 'remove', label: 'Removal and repair', from: 0.25, to: 0.42, show: [0.268, 0.4], jump: 0.345, title: 'Built Right. From the First Layer.', text: 'From minor repairs to complete roof replacements, every layer matters.' },
  { id: 'install', label: 'Installation', from: 0.42, to: 0.6, show: [0.437, 0.58], jump: 0.505, title: 'Engineered for Every Roof.', list: ['Shingle Roofing', 'Metal Roofing', 'Flat Roofing', 'Residential Roofing', 'Commercial Roofing'] },
  { id: 'siding', label: 'Siding and gutters', from: 0.6, to: 0.75, show: [0.617, 0.735], jump: 0.68, title: 'Protection Beyond the Roof.', list: ['Siding Installation and Repair', 'Gutters and Downspouts', 'Exterior Improvements'] },
  { id: 'fence', label: 'Fencing', from: 0.75, to: 0.85, show: [0.765, 0.848], jump: 0.812, title: 'Complete Your Property.', text: 'Quality craftsmanship from your roofline to your property line.' },
  { id: 'final', label: 'Finished', from: 0.85, to: 1, show: [0.905, 2], jump: 1, title: 'Your Home. Our Craftsmanship.', text: 'Reliable roofing and exterior solutions, built to last.', cta: [['Schedule Your Free Roof Inspection', '#contact'], ['Contact Us Today', '#contact']] },
];
export const film = { dampingMs: 85, autoplaySeconds: 24 };
export const services: { group: string; image: string; alt: string; items: [string, string][] }[] = [
  { group: 'Roofing', image: 'img/shingles.webp', alt: 'A finished charcoal shingle roof around a stone chimney', items: [
    ['Residential Roofing', 'Replacements and new roofs for houses, garages and porches.'], ['Commercial Roofing', 'Roof systems for shops, offices and other commercial buildings.'], ['Shingle Roofing', 'Layered architectural shingles, installed from the deck up.'], ['Metal Roofing', 'Standing seam panels for whole roofs or porch accents.'], ['Flat Roofing', 'Sealed membranes for low-slope roofs and additions.']] },
  { group: 'Repair and storm response', image: 'img/damage.webp', alt: 'Worn, lifted and missing shingles and rusted flashing around a stone chimney', items: [
    ['Free Roof Inspections', 'We look over the roof and show you what we find.'], ['Roof Repair', 'Lifted shingles, worn flashing, soft decking and more.'], ['Emergency and Leak Repair', 'Help finding where water gets in, and stopping it.'], ['Storm, Wind and Hail Damage Repair', 'Checking and repairing roofs after severe weather.'], ['Insurance Claim Assistance', 'Photos and notes to support the claim you file.']] },
  { group: 'Exterior', image: 'img/siding.webp', alt: 'White lap siding, trim, windows and gutters on a two-story home', items: [
    ['Siding', 'New siding and repairs, finished with clean trim.'], ['Gutters', 'Seamless gutters and downspouts that carry water away.'], ['Fencing', 'Wood privacy fences and gates, set and finished.']] },
];
export const serviceNames = services.flatMap(s => s.items.map(i => i[0]));

export const steps: [string, string][] = [
  ['Schedule a Free Inspection', 'Tell us about the property and pick a time that suits you.'], ['Receive a Detailed Assessment', 'You see the photos and hear what needs attention, and what can wait.'], ['Review Your Options', 'Compare materials, repair or replacement, and written pricing.'], ['Professional Installation', 'The work goes in layer by layer, in the order you just scrolled through.'], ['Final Inspection and Cleanup', 'We walk the finished job with you and clear the site.']];

/** Add verified reviews here and they replace the placeholder: { quote, name, town } */
export const reviews: { quote: string; name: string; town?: string }[] = [];

export const faqs: [string, string][] = [
  ['Do I need a repair or a full replacement?', 'It depends on the roof’s age, how widespread the damage is and the condition of the decking underneath. An inspection answers that. If a repair is enough, that’s worth knowing before you spend more.'],
  ['What happens during a free roof inspection?', 'We check the shingles or membrane, flashing, valleys, vents, gutters and any signs of leaks. You then get a summary of what we found with photos.'],
  ['My roof is leaking right now. What should I do?', 'Move belongings away, catch the water in a bucket, and keep clear of any ceiling that is sagging or near electrical fixtures. Take photos if it’s safe, stay off the roof, and contact us.'],
  ['How can I tell if hail or wind damaged my roof?', 'From the ground, look for missing or creased shingles, dents in gutters and downspouts, and granules collecting at downspout outlets. Much of it can only be seen up close, so have it checked after a severe storm.'],
  ['Can you help with my insurance claim?', 'Yes. We document the damage and can explain our findings to your adjuster. You file the claim, and your insurer decides what your policy covers.'],
  ['Which roofing material is right for my building?', 'Architectural shingles suit most pitched residential roofs. Standing seam metal works for full roofs and accents. Low-slope and commercial roofs usually need a membrane, because water drains from them slowly.'],
  ['How long does a new roof take?', 'Size, pitch, weather and hidden decking damage all affect it. You’ll get an expected schedule with your written assessment.'],
];
