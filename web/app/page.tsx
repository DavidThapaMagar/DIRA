import { CinematicHero } from '@/components/CinematicHero';
import { Navigation } from '@/components/Navigation';
import { About, BeforeAfter, Faq, Footer, Process, Reviews, Services, Storm, Systems } from '@/components/Sections';
import { InspectionForm } from '@/components/InspectionForm';
export default function Page() {
  return <><Navigation /><main><CinematicHero /><Services /><Systems /><About /><Process /><Storm /><BeforeAfter /><Reviews /><Faq /><InspectionForm /></main><Footer /></>;
}
