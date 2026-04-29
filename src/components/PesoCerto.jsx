export default function PesoCerto() {
  return (
    <section id="science" className="bg-purple-950 py-24 px-6 overflow-hidden">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <div className="text-center mb-16">
          <p className="section-label mb-3">The Technology</p>
          <h2 className="heading-serif text-4xl md:text-5xl text-white mb-5">
            Peso Certo.<br />
            <span className="text-gold-400 italic text-3xl md:text-4xl">The Right Weight.</span>
          </h2>
          <p className="text-white/60 max-w-xl mx-auto text-lg">
            Physics over marketing. Understanding why 3C hair "poofs" is the first step to solving it permanently.
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-12 items-start">

          {/* Left — concept explanation */}
          <div className="space-y-8">

            {/* Cationic Emulsion explainer */}
            <div className="bg-purple-900/50 border border-purple-700 rounded-2xl p-7">
              <div className="flex items-center gap-3 mb-5">
                <div className="w-10 h-10 rounded-full bg-gold-500 flex items-center justify-center flex-shrink-0">
                  <span className="text-purple-950 font-bold text-sm">⚗</span>
                </div>
                <div>
                  <p className="text-xs tracking-widest uppercase text-gold-500 font-semibold">Core Technology</p>
                  <p className="text-white font-semibold text-lg">Cationic Lipid Emulsion</p>
                </div>
              </div>
              <p className="text-white/70 leading-relaxed mb-5">
                Most curl creams are anionic (negatively charged) — meaning they sit on top of the hair shaft
                and are easily washed away by sweat or humidity. Cacho's formula is built on a
                <strong className="text-white"> cationic (positively charged) carrier</strong> that creates an
                electrostatic bond with the negatively charged keratin in your hair.
              </p>
              <p className="text-white/70 leading-relaxed">
                The result: lipids are <em>driven into</em> the cortex rather than sitting on the surface.
                You get nutrition that lasts through sweat, sleep, and second-day wear — not just
                the first hour post-styling.
              </p>
            </div>

            {/* Weight science */}
            <div className="bg-purple-900/50 border border-purple-700 rounded-2xl p-7">
              <p className="text-xs tracking-widest uppercase text-gold-500 font-semibold mb-3">Why Weight Matters</p>
              <h3 className="text-white font-serif text-xl font-semibold mb-4">
                "Lightweight" is the wrong goal for 3C hair.
              </h3>
              <p className="text-white/70 leading-relaxed mb-4">
                The physics of a coiled strand means the spiral acts like a compressed spring. When
                lipid-deficient, the cuticle scale swells unevenly in humidity, creating the
                familiar "poof" or "triangle" shape. Counterintuitively, you don't want a
                lighter product — you want the <em>precisely right</em> weight to anchor each
                coil and prevent swelling without collapsing the spiral.
              </p>
              <div className="grid grid-cols-2 gap-4 mt-4">
                {[
                  { label: 'Too Light', desc: 'Evaporates. Coil springs open in humidity.', icon: '↑' },
                  { label: 'Too Heavy', desc: 'Coil collapses. Limp, greasy, undefined.', icon: '↓' },
                  { label: 'Peso Certo', desc: 'Coil anchored. Defined, weighted shine.', icon: '◆', highlight: true },
                  { label: 'Hold Duration', desc: '48-hour definition on properly nourished 3C hair.', icon: '⏱' },
                ].map(item => (
                  <div key={item.label} className={`rounded-xl p-4 ${item.highlight ? 'bg-gold-500/20 border border-gold-500/50' : 'bg-purple-800/50 border border-purple-600/30'}`}>
                    <p className={`text-xl mb-1 ${item.highlight ? 'text-gold-400' : 'text-white/40'}`}>{item.icon}</p>
                    <p className={`font-semibold text-sm mb-1 ${item.highlight ? 'text-gold-300' : 'text-white/80'}`}>{item.label}</p>
                    <p className="text-xs text-white/50 leading-relaxed">{item.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right — Technical Highlight boxes */}
          <div className="space-y-6">

            {/* Babassu Oil Feature */}
            <div className="relative bg-gradient-to-br from-gold-500/20 to-gold-500/5 border border-gold-500/40 rounded-2xl p-7 overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-gold-500/10 rounded-full -translate-y-8 translate-x-8 pointer-events-none" />
              <div className="relative z-10">
                <div className="flex items-center gap-3 mb-5">
                  <div className="w-12 h-12 rounded-xl bg-gold-500/30 border border-gold-500/50 flex items-center justify-center">
                    <span className="text-2xl">🌴</span>
                  </div>
                  <div>
                    <p className="text-xs tracking-widest uppercase text-gold-400 font-semibold">Signature Ingredient</p>
                    <p className="text-white font-serif text-xl font-semibold">Babassu Oil</p>
                    <p className="text-white/50 text-xs italic">Orbignya oleifera — Amazonian Palm</p>
                  </div>
                </div>
                <p className="text-white/75 leading-relaxed mb-5">
                  Cold-pressed from the Babassu palm of the Brazilian Cerrado, this oil has a
                  uniquely small molecular weight that allows it to penetrate the hair cortex
                  rather than merely coating the shaft. Unlike coconut oil (which can cause hygral
                  fatigue), Babassu's high lauric acid content creates a semi-permeable moisture
                  barrier — letting water in, then sealing it.
                </p>
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { label: 'Lauric Acid', value: '50%', desc: 'Cortex penetration' },
                    { label: 'Myristic Acid', value: '20%', desc: 'Cuticle sealing' },
                    { label: 'Oleic Acid', value: '15%', desc: 'Emolliency' },
                    { label: 'Linoleic Acid', value: '10%', desc: 'Lipid restoration' },
                  ].map(item => (
                    <div key={item.label} className="bg-white/10 rounded-lg p-3">
                      <p className="text-gold-400 font-bold text-lg leading-none">{item.value}</p>
                      <p className="text-white/80 text-xs font-semibold mt-0.5">{item.label}</p>
                      <p className="text-white/40 text-xs">{item.desc}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Amino Acid Complex */}
            <div className="bg-purple-900/60 border border-purple-600 rounded-2xl p-7">
              <div className="flex items-center gap-3 mb-5">
                <div className="w-12 h-12 rounded-xl bg-purple-700 border border-purple-500 flex items-center justify-center">
                  <span className="text-2xl">🧬</span>
                </div>
                <div>
                  <p className="text-xs tracking-widest uppercase text-purple-400 font-semibold">Reconstruction Complex</p>
                  <p className="text-white font-serif text-xl font-semibold">Full Amino Acid Complex</p>
                </div>
              </div>
              <p className="text-white/70 leading-relaxed mb-5">
                Hair is ~91% protein (keratin). When the disulfide bonds in keratin are compromised
                by heat, chemical processing, or mechanical stress, the curl pattern degrades.
                Our 18-amino acid complex provides the exact building blocks to reconstruct those
                bonds — restoring natural spring, elasticity, and definition.
              </p>
              <div className="space-y-3">
                {[
                  { amino: 'Arginine', role: 'Strengthens ionic bonds in the cortex', color: 'bg-purple-500' },
                  { amino: 'Glutamic Acid', role: 'Moisture-binding humectant activity', color: 'bg-purple-600' },
                  { amino: 'Serine', role: 'Surface smoothing and cuticle repair', color: 'bg-purple-700' },
                  { amino: 'Cystine', role: 'Disulfide bond reconstruction', color: 'bg-gold-500' },
                  { amino: '+14 additional amino acids', role: 'Full-spectrum keratin support', color: 'bg-purple-800' },
                ].map(a => (
                  <div key={a.amino} className="flex items-center gap-3">
                    <div className={`w-2 h-2 rounded-full flex-shrink-0 ${a.color}`} />
                    <p className="text-white/90 text-sm font-medium min-w-[140px]">{a.amino}</p>
                    <p className="text-white/45 text-sm">{a.role}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Free-from badge */}
            <div className="bg-white/5 border border-white/10 rounded-xl p-5">
              <p className="text-xs tracking-widest uppercase text-white/30 font-semibold mb-4">Always Free From</p>
              <div className="flex flex-wrap gap-2">
                {['Sulfates', 'Parabens', 'Mineral Oil', 'Silicones', 'Formaldehyde', 'Phthalates', 'Artificial Dyes'].map(item => (
                  <span key={item} className="bg-white/10 text-white/70 text-xs px-3 py-1.5 rounded-full font-medium">
                    ✕ {item}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
