const PRODUCTS = [
  {
    id: 'pump-16',
    name: 'Creme de Pentear',
    subtitle: 'Curl Activator Cream',
    size: '16 oz / 500 ml',
    format: 'Pump-Top Bottle',
    formatIcon: '🧴',
    price: '$28',
    badge: 'Best Seller',
    badgeColor: 'bg-gold-500 text-purple-950',
    desc: 'The salon-favorite format. The ergonomic pump delivers a precise dose with every press — no guessing, no mess. Ideal for daily styling and wash-day routines.',
    perks: ['Mess-free pump dispenser', 'Precise 2-pump dose per section', 'Recyclable HDPE bottle', 'Travel bag friendly'],
    image: null,
    highlight: true,
  },
  {
    id: 'tub-32',
    name: 'Creme de Pentear',
    subtitle: 'Curl Activator Cream',
    size: '32 oz / 950 ml',
    format: 'Power Tub',
    formatIcon: '🫙',
    price: '$48',
    badge: 'Best Value',
    badgeColor: 'bg-purple-700 text-white',
    desc: 'For the curl enthusiast who never runs out. The wide-mouth tub gives you access to every last gram of product — perfect for thick, dense hair or multi-member households.',
    perks: ['Wide-mouth access to full product', 'Heavy-duty application for 4C blending', 'Refill-and-recycle friendly', '60-day supply for 3C hair'],
    image: null,
    highlight: false,
  },
]

export default function ProductShowcase() {
  return (
    <section id="shop" className="bg-white py-24 px-6">
      <div className="max-w-7xl mx-auto">

        {/* Header */}
        <div className="text-center mb-16">
          <p className="section-label mb-3">Shop Cacho</p>
          <h2 className="heading-serif text-4xl md:text-5xl text-purple-900 mb-5">
            One Formula. Two Formats.
          </h2>
          <p className="text-gray-500 max-w-xl mx-auto text-lg">
            The same Peso Certo formula — engineered for your styling ritual.
          </p>
        </div>

        {/* Product cards */}
        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {PRODUCTS.map(p => (
            <div
              key={p.id}
              className={`relative rounded-2xl overflow-hidden border transition-shadow hover:shadow-xl ${
                p.highlight
                  ? 'border-gold-400 shadow-lg shadow-gold-500/10'
                  : 'border-gray-200'
              }`}
            >
              {/* Badge */}
              <div className={`absolute top-5 right-5 text-xs font-bold tracking-wider uppercase px-3 py-1 rounded-full ${p.badgeColor}`}>
                {p.badge}
              </div>

              {/* Product image placeholder */}
              <div className={`aspect-[4/3] flex items-center justify-center ${p.highlight ? 'bg-gradient-to-br from-purple-50 to-gold-100' : 'bg-gradient-to-br from-purple-100 to-purple-50'}`}>
                <div className="text-center">
                  <div className="text-7xl mb-3">{p.formatIcon}</div>
                  <p className="text-purple-300 text-sm font-medium tracking-wide uppercase">
                    Product Photography
                  </p>
                  <p className="text-purple-200 text-xs">Placeholder</p>
                </div>
              </div>

              {/* Content */}
              <div className="p-7">
                <div className="flex items-start justify-between mb-1">
                  <div>
                    <p className="font-serif text-xl font-semibold text-purple-900">{p.name}</p>
                    <p className="text-gray-400 text-sm">{p.subtitle}</p>
                  </div>
                  <p className="font-serif text-2xl font-bold text-purple-900">{p.price}</p>
                </div>

                {/* Format tag */}
                <div className="flex gap-2 my-4">
                  <span className="bg-purple-50 text-purple-700 text-xs font-semibold px-3 py-1 rounded-full">
                    {p.size}
                  </span>
                  <span className="bg-gray-100 text-gray-600 text-xs font-semibold px-3 py-1 rounded-full">
                    {p.format}
                  </span>
                </div>

                <p className="text-gray-500 text-sm leading-relaxed mb-5">{p.desc}</p>

                {/* Perks */}
                <ul className="space-y-2 mb-6">
                  {p.perks.map(perk => (
                    <li key={perk} className="flex items-center gap-2 text-sm text-gray-600">
                      <span className="text-gold-500 font-bold">✓</span>
                      {perk}
                    </li>
                  ))}
                </ul>

                {/* CTA */}
                <button className={`w-full py-3.5 rounded-full font-semibold text-sm transition-all duration-200 ${
                  p.highlight
                    ? 'bg-gold-500 hover:bg-gold-600 text-purple-950'
                    : 'bg-purple-800 hover:bg-purple-700 text-white'
                }`}>
                  Add to Cart — {p.price}
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Guarantee & Shipping */}
        <div className="mt-14 grid grid-cols-2 md:grid-cols-4 gap-6 max-w-4xl mx-auto">
          {[
            { icon: '🚚', title: 'Free Shipping', desc: 'On orders over $35' },
            { icon: '🔁', title: '30-Day Returns', desc: 'Satisfaction guaranteed' },
            { icon: '🌿', title: 'Clean Formula', desc: 'Sulfate & paraben free' },
            { icon: '🇧🇷', title: 'Made in Brazil', desc: 'São Paulo formulated' },
          ].map(g => (
            <div key={g.title} className="text-center p-4">
              <div className="text-3xl mb-2">{g.icon}</div>
              <p className="font-semibold text-purple-900 text-sm">{g.title}</p>
              <p className="text-gray-400 text-xs mt-0.5">{g.desc}</p>
            </div>
          ))}
        </div>

        {/* Bundle hint */}
        <div className="mt-10 bg-purple-50 border border-purple-100 rounded-2xl p-8 max-w-4xl mx-auto text-center">
          <p className="section-label mb-2">Coming Soon</p>
          <h3 className="font-serif text-2xl text-purple-900 font-semibold mb-2">
            The Cacho Ritual Kit
          </h3>
          <p className="text-gray-500 max-w-md mx-auto text-sm">
            Creme de Pentear + Deep Conditioning Mask + Sealing Gloss.
            A complete three-step system for 3C transformation. Join the waitlist.
          </p>
          <button className="mt-5 border-2 border-purple-800 text-purple-800 hover:bg-purple-800 hover:text-white font-semibold px-8 py-2.5 rounded-full transition-colors text-sm">
            Join the Waitlist
          </button>
        </div>
      </div>
    </section>
  )
}
