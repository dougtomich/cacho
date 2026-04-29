export default function SensoryExperience() {
  const notes = [
    {
      tier: 'Top Notes',
      color: 'text-purple-300',
      borderColor: 'border-purple-600',
      items: [
        { name: 'Passiflora', origin: 'Cerrado, Brazil', desc: 'Bright, tropical opening with crisp green facets — the first breath of the Amazon rainforest at dawn.' },
        { name: 'Green Fig Leaf', origin: 'São Paulo', desc: 'Clean botanical freshness that signals luxury without sweetness.' },
      ]
    },
    {
      tier: 'Heart Notes',
      color: 'text-gold-400',
      borderColor: 'border-gold-500',
      items: [
        { name: 'White Orchid', origin: 'Atlantic Forest, Brazil', desc: 'The signature note. Soft, powdery, and distinctly feminine — the international hallmark of Brazilian beauty culture.' },
        { name: 'Jasmine Sambac', origin: 'Blended', desc: 'Warm floral depth that grounds the orchid and adds a touch of sensuality.' },
      ]
    },
    {
      tier: 'Base Notes',
      color: 'text-purple-200',
      borderColor: 'border-purple-400',
      items: [
        { name: 'Warm Musk', origin: 'Blended', desc: 'Clean skin-like warmth that anchors the fragrance for hours of wear.' },
        { name: 'Sandalwood', origin: 'Blended', desc: 'Creamy, slightly spicy dry-down that lingers beautifully on damp hair.' },
      ]
    },
  ]

  return (
    <section id="sensory" className="bg-purple-900 py-24 px-6 overflow-hidden">
      <div className="max-w-7xl mx-auto">

        <div className="grid lg:grid-cols-2 gap-16 items-center">

          {/* Left — content */}
          <div>
            <p className="section-label mb-3">The Sensory Experience</p>
            <h2 className="heading-serif text-4xl md:text-5xl text-white mb-5">
              Smell the science.
            </h2>
            <p className="text-white/60 text-lg leading-relaxed mb-10">
              Brazilian women believe your fragrance is your signature. Cacho's scent profile
              was developed in partnership with a São Paulo fragrance house, drawing from the
              biodiversity of Brazil's Atlantic Forest and Cerrado biomes.
            </p>

            {/* Fragrance pyramid */}
            <div className="space-y-6">
              {notes.map(tier => (
                <div key={tier.tier} className={`border-l-2 ${tier.borderColor} pl-5`}>
                  <p className={`text-xs font-bold tracking-widest uppercase mb-3 ${tier.color}`}>
                    {tier.tier}
                  </p>
                  <div className="space-y-4">
                    {tier.items.map(item => (
                      <div key={item.name}>
                        <div className="flex items-baseline gap-2 mb-1">
                          <p className="text-white font-semibold">{item.name}</p>
                          <span className="text-white/30 text-xs italic">{item.origin}</span>
                        </div>
                        <p className="text-white/55 text-sm leading-relaxed">{item.desc}</p>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Fragrance character tags */}
            <div className="mt-8 flex flex-wrap gap-2">
              {['Brazilian Floral', 'Clean Musk', 'Botanical', 'Gender-Inclusive', 'Sophisticated', 'Long-Lasting'].map(tag => (
                <span key={tag} className="bg-white/10 border border-white/20 text-white/70 text-xs px-4 py-1.5 rounded-full">
                  {tag}
                </span>
              ))}
            </div>
          </div>

          {/* Right — image & sensory card */}
          <div className="space-y-6">
            {/* Image placeholder */}
            <div className="aspect-[3/4] rounded-2xl overflow-hidden bg-purple-800">
              <img
                src="https://images.unsplash.com/photo-1556760544-74068565f05c?w=800&q=80"
                alt="Tropical botanical ingredients — Passiflora and Orchid"
                className="w-full h-full object-cover opacity-80 mix-blend-luminosity"
              />
            </div>

            {/* Sensory descriptor card */}
            <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-2xl p-6">
              <p className="text-xs tracking-widest uppercase text-gold-400 font-semibold mb-3">
                Perfumer's Note
              </p>
              <p className="text-white/80 text-sm leading-relaxed italic">
                "We wanted Cacho to smell like the memory of a Brazilian summer — not a tropical
                resort. The Passiflora opens with purpose, the Orchid holds the middle with
                confidence, and the musk asks the question: what <em>is</em> that in her hair?"
              </p>
              <div className="mt-4 pt-4 border-t border-white/10 flex items-center justify-between">
                <div>
                  <p className="text-white/40 text-xs">Concentration</p>
                  <p className="text-white font-semibold text-sm">Eau de Parfum Intensity</p>
                </div>
                <div className="text-right">
                  <p className="text-white/40 text-xs">Longevity</p>
                  <p className="text-white font-semibold text-sm">6–8 Hours on Hair</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
