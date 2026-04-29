import Navbar from './components/Navbar'
import Hero from './components/Hero'
import GapStory from './components/GapStory'
import CurlEducation from './components/CurlEducation'
import PesoCerto from './components/PesoCerto'
import SensoryExperience from './components/SensoryExperience'
import ProductShowcase from './components/ProductShowcase'
import Footer from './components/Footer'

export default function App() {
  return (
    <div className="min-h-screen">
      <Navbar />
      <Hero />
      <GapStory />
      <CurlEducation />
      <PesoCerto />
      <SensoryExperience />
      <ProductShowcase />
      <Footer />
    </div>
  )
}
