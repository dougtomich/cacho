export default function Footer() {
  return (
    <footer className="bg-purple-950 border-t border-purple-800 pt-16 pb-8 px-6">
      <div className="max-w-7xl mx-auto">

        <div className="grid md:grid-cols-4 gap-10 mb-12">

          {/* Brand */}
          <div className="md:col-span-2">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-full bg-gold-500 flex items-center justify-center">
                <span className="text-purple-950 font-serif font-bold text-sm">C</span>
              </div>
              <span className="font-serif text-2xl font-semibold text-white">Cacho</span>
            </div>
            <p className="text-white/50 text-sm leading-relaxed max-w-xs mb-6">
              The Brazilian Standard for American Curls. Engineered in São Paulo.
              Designed for Type 3C hair — and every texture brave enough to demand more.
            </p>
            <div className="flex gap-3">
              {['Instagram', 'TikTok', 'Pinterest'].map(s => (
                <a
                  key={s}
                  href="#"
                  className="bg-white/10 hover:bg-white/20 text-white/60 hover:text-white text-xs font-medium px-4 py-2 rounded-full transition-colors"
                >
                  {s}
                </a>
              ))}
            </div>
          </div>

          {/* Links */}
          <div>
            <p className="text-xs font-semibold tracking-widest uppercase text-white/30 mb-4">Explore</p>
            <ul className="space-y-2.5">
              {['Our Story', 'Curl Guide', 'The Science', 'Shop', 'Wholesale Inquiries'].map(l => (
                <li key={l}>
                  <a href="#" className="text-white/60 hover:text-gold-400 text-sm transition-colors">
                    {l}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Contact */}
          <div>
            <p className="text-xs font-semibold tracking-widest uppercase text-white/30 mb-4">Connect</p>
            <ul className="space-y-2.5">
              {['Contact Us', 'Press & Media', 'Salon Partnership', 'Affiliate Program', 'FAQs'].map(l => (
                <li key={l}>
                  <a href="#" className="text-white/60 hover:text-gold-400 text-sm transition-colors">
                    {l}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Newsletter */}
        <div className="border-t border-purple-800 pt-10 pb-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <p className="text-white font-semibold mb-1">Get the Curl Report</p>
              <p className="text-white/40 text-sm">Science-backed curl tips, new drops, and insider access.</p>
            </div>
            <div className="flex gap-2 w-full md:w-auto">
              <input
                type="email"
                placeholder="your@email.com"
                className="flex-1 md:w-64 bg-white/10 border border-white/20 text-white placeholder-white/30 text-sm px-4 py-2.5 rounded-full focus:outline-none focus:border-gold-500 transition-colors"
              />
              <button className="bg-gold-500 hover:bg-gold-400 text-purple-950 font-semibold text-sm px-6 py-2.5 rounded-full transition-colors whitespace-nowrap">
                Subscribe
              </button>
            </div>
          </div>
        </div>

        {/* Bottom bar */}
        <div className="border-t border-purple-800 pt-6 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-white/30">
          <p>© 2025 Cacho Hair. All rights reserved. Formulated in Brazil.</p>
          <div className="flex gap-4">
            {['Privacy Policy', 'Terms of Use', 'Accessibility', 'Do Not Sell My Info'].map(l => (
              <a key={l} href="#" className="hover:text-white/60 transition-colors">{l}</a>
            ))}
          </div>
        </div>
      </div>
    </footer>
  )
}
