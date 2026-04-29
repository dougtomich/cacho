import { useState } from 'react'

const CURL_TYPES = [
  {
    id: '3A',
    label: '3A',
    name: 'Wide Loops',
    badge: 'Loose Curls',
    color: 'from-purple-300 to-purple-200',
    ringColor: 'border-purple-300',
    tagColor: 'bg-purple-100 text-purple-700',
    diameter: 'Wide — ~¾ inch diameter',
    characteristics: [
      'Large S-shaped loops with visible shine',
      'Lightweight and prone to frizz in humidity',
      'Responds well to lighter hold products',
      'Loses definition easily when over-moisturized',
    ],
    porosity: 'Low to Normal',
    thirst: 'Moderate',
    cachoUse: 'Use Cacho as a lightweight leave-in. Apply to soaking-wet hair, rake through, and diffuse for added volume and bounce without crunch.',
    recommended: false,
    matchLabel: 'Effective as Weighted Leave-In',
    matchStrength: 3,
    detail: 'The wide curl pattern of 3A hair means the cuticle has relatively fewer bends per inch — making it more prone to shine but less prone to moisture retention. Cacho\'s cationic emulsion deposits a light lipid seal that holds the loop pattern without collapsing the curl.'
  },
  {
    id: '3B',
    label: '3B',
    name: 'Springy Spirals',
    badge: 'Medium Curls',
    color: 'from-purple-400 to-purple-300',
    ringColor: 'border-purple-400',
    tagColor: 'bg-purple-100 text-purple-800',
    diameter: 'Medium — ~½ inch diameter',
    characteristics: [
      'Tight spirals with significant volume',
      'Higher frizz risk than 3A, needs more moisture',
      'Benefits from layering leave-in + styling cream',
      'Prone to tangling without slip',
    ],
    porosity: 'Normal to High',
    thirst: 'Moderate–High',
    cachoUse: 'Use Cacho as both conditioner and styler on wash days. The added weight helps elongate the spiral and define individual coils.',
    recommended: false,
    matchLabel: 'Highly Effective for Control',
    matchStrength: 4,
    detail: '3B spirals have more cuticle complexity per strand — meaning more surface area exposed to humidity. Cacho\'s Amino Acid Complex binds to micro-fractures in the cuticle, rebuilding the lipid layer that keeps moisture in and humidity out.'
  },
  {
    id: '3C',
    label: '3C',
    name: 'Pencil Corkscrews',
    badge: 'Hero Type',
    color: 'from-gold-500 to-gold-400',
    ringColor: 'border-gold-500',
    tagColor: 'bg-gold-100 text-gold-700',
    diameter: 'Tight — ~¼ inch (pencil-width)',
    characteristics: [
      'Dense, tightly packed corkscrew coils',
      'Highest surface area of any Type 3 strand',
      'Prone to rapid moisture evaporation (hygral fatigue)',
      'Requires the strongest lipid seal to prevent poof',
      'Appears shorter than actual length due to coil contraction',
    ],
    porosity: 'High',
    thirst: 'Very High — "The Hungriest Hair Type"',
    cachoUse: 'Cacho is engineered for 3C. Apply generously to soaking-wet hair, scrunch upward, and air-dry or diffuse on low. The cationic emulsion anchors each coil with precise weight — defining without collapsing.',
    recommended: true,
    matchLabel: 'Primary Optimized Type',
    matchStrength: 5,
    detail: '3C hair has a significantly higher surface-area-to-volume ratio than looser curl types. Each additional coil bend exposes more cuticle to the environment, accelerating moisture evaporation and vulnerability to humidity-driven frizz. Cacho\'s lipid-rich formula creates a continuous film over the cuticle — mimicking the natural sebum distribution that straight hair achieves effortlessly but tight coils cannot.'
  },
  {
    id: '4A',
    label: '4A',
    name: 'Tight Coils',
    badge: 'Type 4',
    color: 'from-purple-600 to-purple-500',
    ringColor: 'border-purple-600',
    tagColor: 'bg-purple-100 text-purple-900',
    diameter: 'Very Tight — ~⅛ inch diameter',
    characteristics: [
      'Defined S-coil pattern, tightly wound',
      'Significant shrinkage (40–60% of actual length)',
      'Highly prone to single-strand knots',
      'Requires intensive moisture and sealing',
    ],
    porosity: 'High to Very High',
    thirst: 'High',
    cachoUse: 'Cacho works as a pre-styler or mixing agent for 4A hair — blend with a styling butter to layer the lipid seal before twisting or braid-outs.',
    recommended: false,
    matchLabel: 'Effective as a Pre-Styler',
    matchStrength: 3,
    detail: 'While Cacho is optimized for Type 3C, its high lipid concentration makes it a valuable layering product for 4A coils. We recommend pairing Cacho with a heavier sealing butter for best results.'
  },
  {
    id: '4B',
    label: '4B',
    name: 'Z-Pattern Coils',
    badge: 'Type 4',
    color: 'from-purple-800 to-purple-700',
    ringColor: 'border-purple-700',
    tagColor: 'bg-purple-100 text-purple-900',
    diameter: 'Ultra Tight — Z-angle bends',
    characteristics: [
      'Z or angular coil pattern, very dense',
      'Maximum shrinkage (50–70%)',
      'Very fragile strands despite appearing thick',
      'Requires maximum moisture and protective styling',
    ],
    porosity: 'Very High',
    thirst: 'Maximum',
    cachoUse: 'Cacho can be used as a detangling leave-in or pre-poo treatment for 4B hair. For styling, layer under a heavy butter or cream for a protective style.',
    recommended: false,
    matchLabel: 'Best as Pre-Poo / Leave-In',
    matchStrength: 2,
    detail: 'Type 4B hair requires a heavier product ecosystem than Cacho alone provides for full styling. However, its amino acid reconstruction complex makes Cacho excellent for strengthening fragile 4B strands as a deep treatment or leave-in base.'
  },
]

function StrengthDots({ value, max = 5 }) {
  return (
    <div className="flex gap-1.5 items-center">
      {Array.from({ length: max }).map((_, i) => (
        <div
          key={i}
          className={`w-2.5 h-2.5 rounded-full transition-colors ${
            i < value ? 'bg-gold-500' : 'bg-gray-200'
          }`}
        />
      ))}
    </div>
  )
}

export default function CurlEducation() {
  const [active, setActive] = useState('3C')
  const curl = CURL_TYPES.find(c => c.id === active)

  return (
    <section id="curl-guide" className="bg-white py-24 px-6">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <div className="text-center mb-14">
          <p className="section-label mb-3">Curl Education</p>
          <h2 className="heading-serif text-4xl md:text-5xl text-purple-900 mb-5">
            Know Your Texture.
          </h2>
          <p className="text-gray-500 max-w-xl mx-auto text-lg">
            Before you can feed your hair, you need to know what it's hungry for. Select your curl type below.
          </p>
        </div>

        {/* Tabs */}
        <div className="flex gap-2 md:gap-3 justify-center mb-10 flex-wrap">
          {CURL_TYPES.map(c => (
            <button
              key={c.id}
              onClick={() => setActive(c.id)}
              className={`relative px-5 py-2.5 rounded-full font-semibold text-sm transition-all duration-200 ${
                active === c.id
                  ? 'bg-purple-800 text-white shadow-lg shadow-purple-800/30'
                  : 'bg-gray-100 text-gray-600 hover:bg-purple-50 hover:text-purple-800'
              }`}
            >
              {c.id}
              {c.recommended && (
                <span className="absolute -top-2 -right-2 bg-gold-500 text-purple-950 text-[9px] font-bold px-1.5 py-0.5 rounded-full leading-tight">
                  HERO
                </span>
              )}
            </button>
          ))}
        </div>

        {/* Detail card */}
        <div className="grid lg:grid-cols-5 gap-8">

          {/* Left — visual */}
          <div className="lg:col-span-2">
            <div className={`relative rounded-2xl overflow-hidden aspect-square bg-gradient-to-br ${curl.color} flex items-center justify-center`}>

              {/* Curl pattern illustration */}
              <div className="absolute inset-0 flex items-center justify-center opacity-20">
                <svg viewBox="0 0 200 200" className="w-64 h-64">
                  {curl.id === '3A' && (
                    <path d="M40,100 C40,60 160,60 160,100 C160,140 40,140 40,100" fill="none" stroke="white" strokeWidth="8" strokeLinecap="round"/>
                  )}
                  {curl.id === '3B' && <>
                    <path d="M60,60 C20,80 20,120 60,140 C100,160 140,140 140,100 C140,60 100,40 60,60" fill="none" stroke="white" strokeWidth="7" strokeLinecap="round"/>
                  </>}
                  {curl.id === '3C' && <>
                    <path d="M100,20 C130,20 150,40 150,70 C150,100 130,120 100,120 C70,120 50,100 50,70 C50,40 70,20 100,20" fill="none" stroke="white" strokeWidth="7" strokeLinecap="round"/>
                    <path d="M100,120 C130,120 150,140 150,160" fill="none" stroke="white" strokeWidth="7" strokeLinecap="round"/>
                    <path d="M100,120 C70,120 50,140 50,160" fill="none" stroke="white" strokeWidth="7" strokeLinecap="round"/>
                  </>}
                  {curl.id === '4A' && <>
                    {[0,1,2].map(i => (
                      <circle key={i} cx={60 + i * 40} cy={100} r={20} fill="none" stroke="white" strokeWidth="6"/>
                    ))}
                  </>}
                  {curl.id === '4B' && <>
                    <path d="M30,80 L70,80 L70,120 L110,120 L110,80 L150,80 L150,120" fill="none" stroke="white" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round"/>
                  </>}
                </svg>
              </div>

              <div className="relative z-10 text-center p-8">
                <p className="font-serif text-8xl font-bold text-white/90 leading-none">{curl.id}</p>
                <p className="text-white/80 font-semibold mt-2 text-lg">{curl.name}</p>
                <span className={`inline-block mt-4 text-xs font-bold tracking-widest uppercase px-4 py-1.5 rounded-full ${curl.tagColor} bg-white/90`}>
                  {curl.badge}
                </span>
              </div>

              {curl.recommended && (
                <div className="absolute top-4 right-4 bg-white/20 backdrop-blur-sm border border-white/40 text-white text-xs font-bold px-3 py-1.5 rounded-full">
                  ★ Hero Type
                </div>
              )}
            </div>

            {/* Cacho match */}
            <div className="mt-5 bg-purple-50 rounded-xl p-5 border border-purple-100">
              <p className="text-xs font-semibold tracking-widest uppercase text-purple-400 mb-2">Cacho Match</p>
              <p className="font-semibold text-purple-900 mb-2">{curl.matchLabel}</p>
              <StrengthDots value={curl.matchStrength} />
            </div>
          </div>

          {/* Right — info */}
          <div className="lg:col-span-3 space-y-6">

            {/* Stats row */}
            <div className="grid grid-cols-3 gap-4">
              {[
                { label: 'Diameter', value: curl.diameter.split('—')[0].trim(), sub: curl.diameter.split('—')[1]?.trim() },
                { label: 'Porosity', value: curl.porosity },
                { label: 'Moisture Need', value: curl.thirst.split('—')[0].trim(), sub: curl.thirst.split('—')[1]?.trim() },
              ].map(s => (
                <div key={s.label} className="bg-gray-50 rounded-xl p-4 border border-gray-100">
                  <p className="text-xs font-semibold tracking-wider uppercase text-gray-400 mb-1">{s.label}</p>
                  <p className="font-semibold text-purple-900 text-sm">{s.value}</p>
                  {s.sub && <p className="text-xs text-gray-400 mt-0.5">{s.sub}</p>}
                </div>
              ))}
            </div>

            {/* Characteristics */}
            <div className="bg-white rounded-xl border border-gray-100 p-5">
              <p className="font-semibold text-purple-900 mb-3">Characteristics</p>
              <ul className="space-y-2">
                {curl.characteristics.map(c => (
                  <li key={c} className="flex gap-2.5 items-start text-sm text-gray-600">
                    <span className="text-gold-500 mt-0.5 flex-shrink-0">◆</span>
                    {c}
                  </li>
                ))}
              </ul>
            </div>

            {/* Technical detail */}
            <div className="bg-purple-50 rounded-xl border border-purple-100 p-5">
              <p className="text-xs font-semibold tracking-widest uppercase text-purple-400 mb-2">The Science</p>
              <p className="text-sm text-gray-600 leading-relaxed">{curl.detail}</p>
            </div>

            {/* Cacho use */}
            <div className={`rounded-xl p-5 border ${curl.recommended ? 'bg-gold-100 border-gold-300' : 'bg-purple-800 border-purple-700'}`}>
              <p className={`text-xs font-semibold tracking-widest uppercase mb-2 ${curl.recommended ? 'text-gold-600' : 'text-white/60'}`}>
                How to Use Cacho for {curl.id}
              </p>
              <p className={`text-sm leading-relaxed ${curl.recommended ? 'text-purple-900' : 'text-white/90'}`}>
                {curl.cachoUse}
              </p>
            </div>
          </div>
        </div>

        {/* Bottom note */}
        <p className="text-center text-sm text-gray-400 mt-10 max-w-lg mx-auto">
          Don't know your type? Start with 3C — if it feels too heavy after day one, you're likely a 3A or 3B. Use less product next wash.
        </p>
      </div>
    </section>
  )
}
