import { useState, useEffect } from 'react'

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  const links = [
    { label: 'Our Story', href: '#story' },
    { label: 'Curl Guide', href: '#curl-guide' },
    { label: 'The Science', href: '#science' },
    { label: 'Shop', href: '#shop' },
  ]

  return (
    <header className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
      scrolled ? 'bg-purple-950/95 backdrop-blur-sm shadow-lg' : 'bg-transparent'
    }`}>
      <nav className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        {/* Logo */}
        <a href="#hero" className="flex items-center gap-2 group">
          <div className="w-8 h-8 rounded-full bg-gold-500 flex items-center justify-center">
            <span className="text-purple-950 font-serif font-bold text-sm">C</span>
          </div>
          <span className="font-serif text-xl font-semibold text-white tracking-wide">Cacho</span>
        </a>

        {/* Desktop links */}
        <ul className="hidden md:flex items-center gap-8">
          {links.map(l => (
            <li key={l.href}>
              <a href={l.href} className="text-sm font-medium text-white/80 hover:text-gold-400 transition-colors tracking-wide">
                {l.label}
              </a>
            </li>
          ))}
        </ul>

        <a href="#shop" className="hidden md:inline-block bg-gold-500 hover:bg-gold-400 text-purple-950 font-semibold text-sm px-5 py-2 rounded-full transition-colors">
          Shop Now
        </a>

        {/* Mobile burger */}
        <button
          className="md:hidden text-white p-1"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle menu"
        >
          <div className="space-y-1.5">
            <span className={`block h-0.5 w-6 bg-white transition-all ${menuOpen ? 'rotate-45 translate-y-2' : ''}`} />
            <span className={`block h-0.5 w-6 bg-white transition-all ${menuOpen ? 'opacity-0' : ''}`} />
            <span className={`block h-0.5 w-6 bg-white transition-all ${menuOpen ? '-rotate-45 -translate-y-2' : ''}`} />
          </div>
        </button>
      </nav>

      {/* Mobile menu */}
      {menuOpen && (
        <div className="md:hidden bg-purple-950 border-t border-purple-800 px-6 py-4 space-y-3">
          {links.map(l => (
            <a key={l.href} href={l.href} onClick={() => setMenuOpen(false)}
              className="block text-white/80 hover:text-gold-400 font-medium py-1 transition-colors">
              {l.label}
            </a>
          ))}
          <a href="#shop" onClick={() => setMenuOpen(false)}
            className="block mt-2 bg-gold-500 text-purple-950 font-semibold text-center py-2 rounded-full">
            Shop Now
          </a>
        </div>
      )}
    </header>
  )
}
