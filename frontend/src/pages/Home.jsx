// eslint-disable-next-line no-unused-vars -- motion used in JSX member expressions (<motion.div>)
import { motion } from 'framer-motion';
import { useEffect, useRef, useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { ArrowRight, Camera, Map, BarChart2, Zap, Shield, Check, Leaf } from 'lucide-react';
import { Scene3D } from '@/components/3d/Scene3D';
import { BackgroundScene } from '@/components/3d/BackgroundScene';
import { FeaturesScene } from '@/components/3d/FeaturesScene';
import { useAuth } from '../context/AuthContext';

const EASE = [0.16, 1, 0.3, 1];

/* â”€â”€ Spotlight + shimmer wrapper â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */
function SpotlightCard({ children, className = '', style = {} }) {
  const ref = useRef(null);
  const onMouseMove = (e) => {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    ref.current.style.setProperty('--mouse-x', `${e.clientX - rect.left}px`);
    ref.current.style.setProperty('--mouse-y', `${e.clientY - rect.top}px`);
  };
  return (
    <div ref={ref} onMouseMove={onMouseMove} className={`spotlight-card shimmer-card ${className}`} style={style}>
      {children}
    </div>
  );
}

/* â”€â”€ Space Grotesk label helper â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */
function Label({ children, className = '', style = {} }) {
  return (
    <span
      className={className}
      style={{
        fontFamily: "'Space Grotesk', sans-serif",
        fontSize: '11px',
        letterSpacing: '0.2em',
        textTransform: 'uppercase',
        color: 'rgba(255,255,255,0.4)',
        ...style,
      }}
    >
      {children}
    </span>
  );
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
   HOME PAGE
â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
const Home = () => {
  const [scrolled, setScrolled] = useState(false);
  const { isAuthenticated, loading } = useAuth();

  useEffect(() => {
    const handler = () => setScrolled(window.scrollY > 30);
    window.addEventListener('scroll', handler, { passive: true });
    return () => window.removeEventListener('scroll', handler);
  }, []);

  if (!loading && isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div
      className="relative min-h-screen overflow-x-hidden"
      style={{ background: '#050505', color: '#EBEBEB', fontFamily: "'Inter', sans-serif" }}
    >
      {/* â”€â”€ Fixed morphing blobs â”€â”€ */}
      <div className="fixed inset-0 pointer-events-none" style={{ zIndex: 0, overflow: 'hidden' }}>
        <div className="cs-blob cs-blob-1" />
        <div className="cs-blob cs-blob-2" />
      </div>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          NAVIGATION
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <nav
        className="fixed top-0 left-0 right-0 z-50"
        style={{
          height: scrolled ? '64px' : '96px',
          background: scrolled ? 'rgba(5,5,5,0.85)' : 'transparent',
          backdropFilter: scrolled ? 'blur(12px)' : 'none',
          WebkitBackdropFilter: scrolled ? 'blur(12px)' : 'none',
          borderBottom: scrolled ? '1px solid rgba(255,255,255,0.07)' : 'none',
          transition: 'all 0.7s cubic-bezier(0.16, 1, 0.3, 1)',
        }}
      >
        <div className="max-w-7xl mx-auto px-6 h-full flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group" style={{ textDecoration: 'none' }}>
            <div
              className="w-10 h-10 rounded-xl bg-white flex items-center justify-center group-hover:[transform:rotate(360deg)]"
              style={{ transition: 'transform 0.7s cubic-bezier(0.16,1,0.3,1)', flexShrink: 0 }}
            >
              <Leaf className="w-5 h-5" style={{ color: '#10b981' }} />
            </div>
            <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '13px', letterSpacing: '0.12em', fontWeight: 600 }}>
              NUTRIPLOT AI
            </span>
          </Link>

          {/* Centre links */}
          <div className="hidden md:flex items-center gap-10">
            {[
              { label: 'Features',    href: '#features'   },
              { label: 'Benchmarks', href: '#benchmarks' },
              { label: 'Pricing',    href: '#pricing'    },
            ].map(({ label, href }) => (
              <a
                key={label}
                href={href}
                className="cs-nav-link"
                style={{
                  fontFamily: "'Space Grotesk', sans-serif",
                  fontSize: '11px',
                  letterSpacing: '0.2em',
                  textTransform: 'uppercase',
                  color: 'rgba(255,255,255,0.5)',
                  textDecoration: 'none',
                }}
              >
                {label}
              </a>
            ))}
          </div>

          {/* Right actions */}
          <div className="flex items-center gap-5">
            <Link
              to="/login"
              style={{
                fontFamily: "'Space Grotesk', sans-serif",
                fontSize: '11px',
                letterSpacing: '0.15em',
                textTransform: 'uppercase',
                color: 'rgba(255,255,255,0.45)',
                textDecoration: 'none',
              }}
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="cs-pill-emerald flex items-center gap-2"
              style={{
                fontFamily: "'Space Grotesk', sans-serif",
                fontSize: '11px',
                letterSpacing: '0.12em',
                textTransform: 'uppercase',
                fontWeight: 700,
                background: '#10b981',
                color: '#050505',
                padding: '10px 22px',
                borderRadius: '9999px',
                textDecoration: 'none',
              }}
            >
              Get Started <ArrowRight size={13} />
            </Link>
          </div>
        </div>
      </nav>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          HERO â€” 100vh split
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <section className="relative flex items-center" style={{ minHeight: '100vh', zIndex: 1 }}>
        {/* 3D background â€” preserved unchanged */}
        <BackgroundScene />

        <div className="max-w-7xl mx-auto px-6 w-full pt-24 pb-16">
          <div className="grid lg:grid-cols-2 gap-16 items-center">

            {/* Left â€” copy */}
            <motion.div
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 1, ease: EASE }}
            >
              {/* Pulse label */}
              <div className="flex items-center gap-2 mb-8">
                <span className="cs-pulse-dot" />
                <Label>AI-Powered Precision Agriculture</Label>
              </div>

              {/* Newsreader headline */}
              <h1
                style={{
                  fontFamily: "'Newsreader', serif",
                  fontSize: 'clamp(52px, 7vw, 100px)',
                  fontWeight: 300,
                  lineHeight: 0.92,
                  letterSpacing: '-0.025em',
                  marginBottom: '32px',
                }}
              >
                Grow Smarter<br />
                with{' '}
                <em style={{ color: '#10b981', fontStyle: 'italic', fontWeight: 500 }}>
                  Intelligent
                </em>
                <br />Analysis
              </h1>

              <p
                style={{
                  fontSize: '18px',
                  fontWeight: 300,
                  lineHeight: 1.75,
                  color: 'rgba(255,255,255,0.5)',
                  marginBottom: '44px',
                  maxWidth: '460px',
                }}
              >
                Detect crop deficiencies in seconds, get precise fertilizer
                recommendations, and maximize yield with cutting-edge ML.
              </p>

              {/* Dual pill CTAs */}
              <div className="flex flex-wrap gap-4">
                <Link
                  to="/register"
                  className="flex items-center gap-2"
                  style={{
                    fontFamily: "'Space Grotesk', sans-serif",
                    fontSize: '12px',
                    letterSpacing: '0.12em',
                    textTransform: 'uppercase',
                    fontWeight: 600,
                    background: '#EBEBEB',
                    color: '#050505',
                    padding: '15px 34px',
                    borderRadius: '9999px',
                    textDecoration: 'none',
                    transition: 'all 0.5s cubic-bezier(0.16,1,0.3,1)',
                  }}
                >
                  Start Free Trial <ArrowRight size={15} />
                </Link>
                <button
                  style={{
                    fontFamily: "'Space Grotesk', sans-serif",
                    fontSize: '12px',
                    letterSpacing: '0.12em',
                    textTransform: 'uppercase',
                    fontWeight: 400,
                    background: 'transparent',
                    color: '#EBEBEB',
                    border: '1px solid rgba(255,255,255,0.2)',
                    padding: '15px 34px',
                    borderRadius: '9999px',
                    cursor: 'pointer',
                    transition: 'all 0.5s cubic-bezier(0.16,1,0.3,1)',
                  }}
                >
                  Watch Demo
                </button>
              </div>
            </motion.div>

            {/* Right â€” 3D scene + glass data cards */}
            <motion.div
              initial={{ opacity: 0, scale: 0.88 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 1.2, delay: 0.2, ease: EASE }}
              className="relative hidden lg:block"
              style={{ height: '580px' }}
            >
              {/* 3D Scene â€” preserved */}
              <Scene3D className="w-full h-full" />

              {/* Nitrogen card */}
              <div className="glass-card absolute top-10 right-0 rounded-2xl p-5" style={{ width: '190px' }}>
                <Label style={{ display: 'block', marginBottom: '10px' }}>Nitrogen Level</Label>
                <div className="flex items-baseline gap-1">
                  <span style={{ fontFamily: "'Newsreader', serif", fontSize: '44px', fontWeight: 500, color: '#10b981', lineHeight: 1 }}>78</span>
                  <span style={{ fontSize: '13px', color: 'rgba(255,255,255,0.35)' }}>&nbsp;/ 100</span>
                </div>
                <div className="mt-3 h-1 rounded-full" style={{ background: 'rgba(255,255,255,0.08)' }}>
                  <div className="h-full rounded-full cs-data-bar" style={{ width: '78%', background: '#10b981' }} />
                </div>
              </div>

              {/* Accuracy card */}
              <div className="glass-card absolute bottom-16 left-0 rounded-2xl p-5" style={{ width: '170px' }}>
                <Label style={{ display: 'block', marginBottom: '10px' }}>Accuracy</Label>
                <span style={{ fontFamily: "'Newsreader', serif", fontSize: '44px', fontWeight: 400, lineHeight: 1 }}>
                  95<span style={{ color: '#10b981' }}>%</span>
                </span>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          STATS STRIP
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <section
        className="relative py-16"
        style={{ zIndex: 1, borderTop: '1px solid rgba(255,255,255,0.05)', borderBottom: '1px solid rgba(255,255,255,0.05)' }}
      >
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((s, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 24 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.08, ease: EASE }}
                viewport={{ once: true }}
                className="text-center"
              >
                <div style={{ fontFamily: "'Newsreader', serif", fontSize: '52px', fontWeight: 400, color: '#10b981', lineHeight: 1 }}>
                  {s.value}
                </div>
                <Label style={{ display: 'block', marginTop: '10px' }}>{s.label}</Label>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          FEATURES GRID
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <section id="features" className="relative py-32" style={{ zIndex: 1 }}>
        <div className="max-w-7xl mx-auto px-6">

          <motion.div
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ ease: EASE }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <Label style={{ display: 'block', marginBottom: '20px' }}>Platform Capabilities</Label>
            <h2 style={{ fontFamily: "'Newsreader', serif", fontSize: 'clamp(38px, 5vw, 64px)', fontWeight: 300, letterSpacing: '-0.02em', lineHeight: 1.1 }}>
              Everything for<br />
              <em style={{ color: '#10b981', fontStyle: 'italic' }}>Smart Farming</em>
            </h2>
          </motion.div>

          {/* 3D FeaturesScene â€” preserved */}
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="rounded-[40px] overflow-hidden mb-16"
            style={{ height: '420px', background: 'rgba(255,255,255,0.015)' }}
          >
            <FeaturesScene />
          </motion.div>

          {/* Bento feature grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {features.map((f, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 35 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.07, ease: EASE }}
                viewport={{ once: true }}
                className="group"
              >
                <SpotlightCard
                  className="rounded-[40px] p-10 h-full"
                  style={{ background: 'rgba(255,255,255,0.02)', minHeight: '260px' }}
                >
                  <div
                    className="relative z-10 w-12 h-12 rounded-2xl flex items-center justify-center mb-7 group-hover:[transform:rotate(15deg)]"
                    style={{ background: 'rgba(16,185,129,0.1)', border: '1px solid rgba(16,185,129,0.2)', transition: 'transform 0.5s cubic-bezier(0.16,1,0.3,1)' }}
                  >
                    <f.icon size={20} style={{ color: '#10b981' }} />
                  </div>
                  <h3 className="relative z-10" style={{ fontFamily: "'Newsreader', serif", fontSize: '24px', fontWeight: 400, marginBottom: '12px' }}>
                    {f.title}
                  </h3>
                  <p className="relative z-10" style={{ fontSize: '15px', fontWeight: 300, lineHeight: 1.75, color: 'rgba(255,255,255,0.42)' }}>
                    {f.description}
                  </p>
                </SpotlightCard>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          BENCHMARK TABLE
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <section id="benchmarks" className="relative py-32" style={{ zIndex: 1 }}>
        <div className="max-w-7xl mx-auto px-6">

          <motion.div
            initial={{ opacity: 0, y: 24 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ ease: EASE }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <Label style={{ display: 'block', marginBottom: '20px' }}>Technical Benchmarks</Label>
            <h2 style={{ fontFamily: "'Newsreader', serif", fontSize: 'clamp(38px, 5vw, 64px)', fontWeight: 300, letterSpacing: '-0.02em' }}>
              Why NutriPlot{' '}
              <em style={{ color: '#10b981', fontStyle: 'italic' }}>Wins</em>
            </h2>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ ease: EASE }}
            viewport={{ once: true }}
          >
            <div
              className="rounded-[40px] overflow-x-auto"
              style={{ background: 'rgba(255,255,255,0.02)', backdropFilter: 'blur(12px)', WebkitBackdropFilter: 'blur(12px)' }}
            >
              {/* Header row */}
              <div className="grid grid-cols-4 px-8 py-5 min-w-[600px]" style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                {['Parameter', 'Traditional', 'NutriPlot AI', 'Status'].map((h, i) => (
                  <Label key={h} style={{ display: 'block', textAlign: i > 0 ? 'center' : 'left' }}>{h}</Label>
                ))}
              </div>

              {/* Data rows */}
              {benchmarks.map((row, i) => (
                <div
                  key={i}
                  className="grid grid-cols-4 px-8 py-5 items-center min-w-[600px] transition-colors duration-300"
                  style={{
                    borderBottom: i < benchmarks.length - 1 ? '1px solid rgba(255,255,255,0.05)' : 'none',
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(255,255,255,0.02)')}
                  onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                >
                  <span style={{ color: 'rgba(255,255,255,0.8)', fontSize: '15px' }}>{row.param}</span>
                  <span style={{ textAlign: 'center', color: 'rgba(255,255,255,0.35)', fontSize: '14px' }}>{row.baseline}</span>
                  <span style={{ textAlign: 'center', color: '#10b981', fontFamily: "'Space Grotesk', sans-serif", fontSize: '14px', fontWeight: 700, letterSpacing: '0.03em', display: 'block' }}>
                    {row.nutriplot}
                  </span>
                  <div className="flex justify-center">
                    <span className="cs-check-pulse w-7 h-7 rounded-full flex items-center justify-center" style={{ background: 'rgba(16,185,129,0.12)' }}>
                      <Check size={13} style={{ color: '#10b981' }} />
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          CTA SECTION
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <section id="pricing" className="relative py-40 text-center" style={{ zIndex: 1 }}>
        <div className="max-w-4xl mx-auto px-6">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ ease: EASE }}
            viewport={{ once: true }}
          >
            <Label style={{ display: 'block', marginBottom: '24px' }}>Start Today</Label>

            <h2
              className="cs-gradient-text"
              style={{
                fontFamily: "'Newsreader', serif",
                fontSize: 'clamp(44px, 6vw, 80px)',
                fontWeight: 300,
                letterSpacing: '-0.024em',
                lineHeight: 1.1,
                marginBottom: '24px',
              }}
            >
              Ready to Transform<br />Your Farm?
            </h2>

            <p style={{ fontSize: '20px', fontWeight: 300, color: 'rgba(255,255,255,0.42)', marginBottom: '52px' }}>
              Join thousands of farmers already growing smarter with NutriPlot AI.
            </p>

            {/* Glowing pill CTA */}
            <div className="relative inline-flex items-center justify-center">
              <div
                className="cs-glow-pulse absolute inset-0 rounded-full"
                style={{ background: '#10b981', filter: 'blur(24px)', transform: 'scale(1.4)' }}
              />
              <Link
                to="/register"
                className="cs-pill-emerald relative flex items-center gap-3"
                style={{
                  fontFamily: "'Space Grotesk', sans-serif",
                  fontSize: '13px',
                  letterSpacing: '0.12em',
                  textTransform: 'uppercase',
                  fontWeight: 700,
                  background: '#10b981',
                  color: '#050505',
                  padding: '18px 52px',
                  borderRadius: '9999px',
                  textDecoration: 'none',
                  transition: 'transform 0.4s cubic-bezier(0.16,1,0.3,1)',
                }}
              >
                Start Free Trial <ArrowRight size={17} />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
          FOOTER
      â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */}
      <footer className="relative py-16" style={{ zIndex: 1, borderTop: '1px solid rgba(255,255,255,0.06)' }}>
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-10 mb-14">
            {footerLinks.map((col) => (
              <div key={col.heading}>
                <Label style={{ display: 'block', marginBottom: '18px' }}>{col.heading}</Label>
                <ul className="space-y-3">
                  {col.links.map((link) => (
                    <li key={link}>
                      <a
                        href="#"
                        style={{ fontSize: '15px', color: 'rgba(255,255,255,0.45)', textDecoration: 'none', transition: 'color 0.3s cubic-bezier(0.16,1,0.3,1)' }}
                        onMouseEnter={(e) => (e.target.style.color = '#EBEBEB')}
                        onMouseLeave={(e) => (e.target.style.color = 'rgba(255,255,255,0.45)')}
                      >
                        {link}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          <div className="flex flex-col md:flex-row justify-between items-center pt-8" style={{ borderTop: '1px solid rgba(255,255,255,0.06)' }}>
            <div className="flex items-center gap-3 mb-4 md:mb-0">
              <div className="w-8 h-8 rounded-lg bg-white flex items-center justify-center">
                <Leaf size={15} style={{ color: '#10b981' }} />
              </div>
              <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '13px', letterSpacing: '0.1em', fontWeight: 600 }}>
                NUTRIPLOT AI
              </span>
            </div>
            <p style={{ fontSize: '13px', color: 'rgba(255,255,255,0.28)' }}>
              Â© 2026 NutriPlot AI. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

/* â”€â”€ Data â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */

const stats = [
  { value: '10K+', label: 'Active Farmers'     },
  { value: '95%',  label: 'Detection Accuracy' },
  { value: '50K+', label: 'Scans Processed'    },
  { value: '4.9â˜…', label: 'User Rating'        },
];

const features = [
  {
    icon: Camera,
    title: 'Instant Leaf Scanning',
    description: 'Capture leaf images and get AI-powered nutrient deficiency analysis in under 3 seconds.',
  },
  {
    icon: Map,
    title: 'Interactive Field Mapping',
    description: 'Draw and manage field boundaries with precise GPS coordinates on interactive satellite maps.',
  },
  {
    icon: Leaf,
    title: 'Smart Prescriptions',
    description: 'Receive customized fertilizer recommendations based on deficiency type, field size, and soil.',
  },
  {
    icon: BarChart2,
    title: 'Analytics Dashboard',
    description: 'Track field health over time with detailed analytics, trend forecasting, and historical data.',
  },
  {
    icon: Zap,
    title: 'Real-time Alerts',
    description: 'Get instant notifications when new deficiencies are detected or field conditions change.',
  },
  {
    icon: Shield,
    title: 'Enterprise Security',
    description: 'AES-256 encryption and role-based access ensure your farm data stays private and protected.',
  },
];

const benchmarks = [
  { param: 'Detection Speed',       baseline: '~48 hours', nutriplot: '< 3 seconds'  },
  { param: 'Deficiency Accuracy',   baseline: '65â€“70%',    nutriplot: '95.2%'         },
  { param: 'Crop Types Supported',  baseline: '5â€“10',      nutriplot: '200+'          },
  { param: 'Mobile Support',        baseline: 'None',      nutriplot: 'Native App'   },
  { param: 'Works Offline',         baseline: 'No',        nutriplot: 'Full Offline'  },
];

const footerLinks = [
  { heading: 'Product',   links: ['Features', 'Pricing', 'FAQ']          },
  { heading: 'Company',   links: ['About', 'Blog', 'Contact']            },
  { heading: 'Resources', links: ['Documentation', 'Support', 'API']     },
  { heading: 'Legal',     links: ['Privacy', 'Terms', 'Security']        },
];

export default Home;
