export default function GapStory() {
  return (
    <section id="story" className="bg-purple-50 py-24 px-6">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <div className="text-center mb-16">
          <p className="section-label mb-3">The Origin Story</p>
          <h2 className="heading-serif text-4xl md:text-5xl text-purple-900 mb-6">
            The Missing Middle.
          </h2>
          <p className="text-gray-500 max-w-xl mx-auto text-lg">
            Why we built Cacho — and why it took Brazilian science to solve an American problem.
          </p>
        </div>

        {/* Two-column layout */}
        <div className="grid md:grid-cols-2 gap-12 items-center">

          {/* Image placeholder */}
          <div className="relative">
            <div className="aspect-[4/5] rounded-2xl overflow-hidden bg-purple-200">
              <img
                src="https://images.unsplash.com/photo-1560869713-7d0a29430803?w=800&q=80"
                alt="Brazilian botanical ingredients — Babassu and Passiflora"
                className="w-full h-full object-cover"
              />
            </div>
            {/* Floating card */}
            <div className="absolute -bottom-6 -right-6 bg-white rounded-xl p-5 shadow-xl border border-purple-100 max-w-xs">
              <p className="text-xs font-semibold tracking-widest uppercase text-gold-600 mb-1">Founded on a Frustration</p>
              <p className="text-sm text-gray-600 leading-relaxed">
                "Every product was either too watery or too waxy. 3C hair deserves a third option."
              </p>
              <p className="text-xs text-gray-400 mt-2 italic">— Cacho Founding Team, São Paulo</p>
            </div>
          </div>

          {/* Content */}
          <div className="space-y-8">
            <div>
              <h3 className="font-serif text-2xl font-semibold text-purple-900 mb-3">
                Too watery. Too waxy. Nothing in between.
              </h3>
              <p className="text-gray-600 leading-relaxed text-lg">
                Walk down any U.S. beauty aisle and you'll find two kinds of curl products: watery
                gels that evaporate before they define, and heavy butters that coat without
                nourishing. For 3C and tightly-coiled textures — the market's most underserved
                customer — neither option works.
              </p>
            </div>

            <div className="bg-white rounded-2xl p-6 border border-purple-100 shadow-sm">
              <p className="section-label mb-4">The Gap Explained</p>
              <div className="space-y-4">
                {[
                  {
                    icon: '💧',
                    title: 'Watery Gels',
                    desc: 'High water content evaporates quickly, leaving hair dry and undefined within hours. Surface hold, zero nutrition.'
                  },
                  {
                    icon: '🫙',
                    title: 'Heavy Butters & Waxes',
                    desc: 'Coat the cuticle without penetrating. Creates buildup, weighs down fine 3A/3B types, and looks greasy by day two.'
                  },
                  {
                    icon: '✨',
                    title: 'Cacho — Peso Certo',
                    desc: 'A cationic lipid emulsion that penetrates the cortex, seals the cuticle, and delivers exactly the right weight for lasting definition.'
                  },
                ].map(item => (
                  <div key={item.title} className="flex gap-4 items-start">
                    <span className="text-2xl flex-shrink-0 mt-0.5">{item.icon}</span>
                    <div>
                      <p className="font-semibold text-purple-900 mb-0.5">{item.title}</p>
                      <p className="text-sm text-gray-500 leading-relaxed">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <p className="text-gray-600 leading-relaxed">
              Cacho was engineered in São Paulo — home to the world's most sophisticated curl-care
              market — with one mandate: solve the Missing Middle. The result is a formula that
              behaves more like skincare than haircare, delivering lipid-rich nutrition where
              thirsty hair needs it most.
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}
