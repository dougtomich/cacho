export default function Hero() {
  return (
    <section id="hero" className="relative min-h-screen flex items-center overflow-hidden bg-purple-950">

      {/* Background image placeholder — swap with real brand photography */}
      <div className="absolute inset-0">
        <img
          src="https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=1600&q=80"
          alt="Woman with beautiful defined curls"
          className="w-full h-full object-cover object-center opacity-30"
        />
        {/* Gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-r from-purple-950 via-purple-950/80 to-purple-800/40" />
        {/* Bottom fade */}
        <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-purple-950 to-transparent" />
      </div>

      {/* Decorative gold ring */}
      <div className="absolute top-1/4 right-8 md:right-24 w-64 h-64 md:w-96 md:h-96 rounded-full border border-gold-500/20 pointer-events-none" />
      <div className="absolute top-1/4 right-8 md:right-24 w-48 h-48 md:w-72 md:h-72 m-8 md:m-12 rounded-full border border-gold-500/10 pointer-events-none" />

      <div className="relative z-10 max-w-7xl mx-auto px-6 pt-28 pb-20">
        <div className="max-w-2xl">
          {/* Eyebrow */}
          <p className="section-label mb-5">
            Brazilian Hair Science · Est. São Paulo
          </p>

          {/* Headline */}
          <h1 className="heading-serif text-5xl md:text-6xl lg:text-7xl text-white mb-6 leading-[1.05]">
            The Brazilian Standard<br />
            <span className="text-gold-400 italic">for American Curls.</span>
          </h1>

          {/* Sub-headline */}
          <p className="text-lg md:text-xl text-white/75 leading-relaxed mb-10 max-w-xl font-light">
            Intensive lipid-rich nutrition designed for the unique needs of Type 3C hair.
            No crunch. No grease. Just defined, weighted shine.
          </p>

          {/* CTAs */}
          <div className="flex flex-col sm:flex-row gap-4">
            <a href="#shop" className="btn-primary text-center text-base">
              Shop Creme de Pentear
            </a>
            <a href="#curl-guide" className="btn-outline text-center text-base">
              Find Your Curl Type
            </a>
          </div>

          {/* Trust badges */}
          <div className="mt-14 flex flex-wrap gap-8">
            {[
              { value: '3C', label: 'Optimized For' },
              { value: 'R+', label: 'Amino Acid Complex' },
              { value: '100%', label: 'Sulfate-Free' },
              { value: 'BR', label: 'Babassu Oil' },
            ].map(b => (
              <div key={b.label} className="text-center">
                <p className="font-serif text-2xl font-bold text-gold-400">{b.value}</p>
                <p className="text-xs text-white/50 tracking-widest uppercase mt-0.5">{b.label}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Scroll indicator */}
      <div className="absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2 text-white/40">
        <span className="text-xs tracking-[0.2em] uppercase">Scroll</span>
        <div className="w-px h-12 bg-gradient-to-b from-white/40 to-transparent animate-pulse" />
      </div>
    </section>
  )
}
