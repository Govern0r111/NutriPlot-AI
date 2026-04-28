import { useState } from 'react';
import { Link } from 'react-router-dom';
import { supabase } from '../lib/supabaseClient';

const AUTH_REDIRECT_BASE = (
  import.meta.env.VITE_AUTH_REDIRECT_URL || window.location.origin
).replace(/\/$/, '');

const inputBase = {
  width: '100%',
  background: 'rgba(255,255,255,0.04)',
  border: '1px solid rgba(255,255,255,0.09)',
  borderRadius: '10px',
  padding: '0.75rem 1rem',
  color: '#EBEBEB',
  fontSize: '0.9rem',
  fontFamily: 'Inter, sans-serif',
  outline: 'none',
  transition: 'border-color 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
  boxSizing: 'border-box',
};

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const { error } = await supabase.auth.resetPasswordForEmail(email, {
        redirectTo: `${AUTH_REDIRECT_BASE}/reset-password`,
      });

      if (error) throw error;

      setSent(true);
    } catch (err) {
      setError(err.message || 'Failed to send reset email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const pageShell = (children) => (
    <div
      style={{
        background: '#050505',
        minHeight: '100vh',
        fontFamily: 'Inter, sans-serif',
        position: 'relative',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '2rem 1rem',
      }}
    >
      <div className="cs-blob cs-blob-1" />
      <div className="cs-blob cs-blob-2" />
      <div style={{ position: 'relative', zIndex: 10, width: '100%', maxWidth: '420px' }}>
        {/* Wordmark */}
        <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
          <Link
            to="/"
            style={{ display: 'inline-flex', alignItems: 'center', gap: '10px', textDecoration: 'none' }}
          >
            <span className="cs-pulse-dot" style={{ width: '10px', height: '10px' }} />
            <span
              style={{
                fontFamily: "'Space Grotesk', sans-serif",
                fontSize: '0.875rem',
                letterSpacing: '0.15em',
                textTransform: 'uppercase',
                color: 'rgba(235,235,235,0.45)',
                fontWeight: 500,
              }}
            >
              NutriPlot AI
            </span>
          </Link>
        </div>
        {children}
      </div>
    </div>
  );

  if (sent) {
    return pageShell(
      <div
        className="glass-card"
        style={{
          borderRadius: '24px',
          padding: '2.5rem',
          border: '1px solid rgba(255,255,255,0.08)',
          textAlign: 'center',
        }}
      >
        {/* Envelope icon */}
        <div
          className="cs-check-pulse"
          style={{
            width: '64px',
            height: '64px',
            borderRadius: '50%',
            background: 'rgba(16,185,129,0.1)',
            border: '1px solid rgba(16,185,129,0.3)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 1.75rem',
          }}
        >
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
          </svg>
        </div>

        <h1
          style={{
            fontFamily: "'Newsreader', Georgia, serif",
            fontSize: '2rem',
            fontWeight: 400,
            color: '#EBEBEB',
            lineHeight: 1.2,
            margin: '0 0 0.75rem',
            letterSpacing: '-0.02em',
          }}
        >
          Check your email
        </h1>
        <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.9rem', color: 'rgba(235,235,235,0.5)', margin: '0 0 0.5rem', lineHeight: 1.6 }}>
          We sent reset instructions to{' '}
          <span style={{ color: '#EBEBEB', fontWeight: 500 }}>{email}</span>
        </p>
        <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.8rem', color: 'rgba(235,235,235,0.3)', margin: '0 0 2rem', lineHeight: 1.6 }}>
          Didn&apos;t receive it? Check your spam folder.
        </p>

        <Link
          to="/login"
          className="cs-pill-emerald"
          style={{
            display: 'block',
            width: '100%',
            padding: '0.875rem 1rem',
            background: '#10b981',
            color: '#050505',
            fontFamily: "'Space Grotesk', sans-serif",
            fontSize: '0.875rem',
            fontWeight: 600,
            letterSpacing: '0.05em',
            textTransform: 'uppercase',
            borderRadius: '10px',
            textDecoration: 'none',
            boxSizing: 'border-box',
          }}
        >
          Back to sign in
        </Link>
      </div>
    );
  }

  return pageShell(
    <div
      className="glass-card"
      style={{ borderRadius: '24px', padding: '2.5rem', border: '1px solid rgba(255,255,255,0.08)' }}
    >
      <div style={{ marginBottom: '2rem' }}>
        <h1
          style={{
            fontFamily: "'Newsreader', Georgia, serif",
            fontSize: '2.25rem',
            fontWeight: 400,
            color: '#EBEBEB',
            lineHeight: 1.15,
            margin: '0 0 0.5rem',
            letterSpacing: '-0.02em',
          }}
        >
          Forgot password?
        </h1>
        <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.875rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
          Enter your email and we&apos;ll send you a reset link
        </p>
      </div>

      {error && (
        <div
          style={{
            background: 'rgba(239,68,68,0.1)',
            border: '1px solid rgba(239,68,68,0.25)',
            borderRadius: '10px',
            padding: '0.75rem 1rem',
            marginBottom: '1.25rem',
          }}
        >
          <p style={{ color: '#fca5a5', fontSize: '0.875rem', margin: 0 }}>{error}</p>
        </div>
      )}

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        <div>
          <label
            htmlFor="email"
            style={{
              display: 'block',
              fontFamily: "'Space Grotesk', sans-serif",
              fontSize: '0.7rem',
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              color: 'rgba(235,235,235,0.4)',
              marginBottom: '0.5rem',
            }}
          >
            Email address
          </label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            required
            autoFocus
            style={inputBase}
            onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
            onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.09)')}
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className={loading ? '' : 'cs-pill-emerald'}
          style={{
            width: '100%',
            padding: '0.875rem 1rem',
            background: loading ? 'rgba(16,185,129,0.45)' : '#10b981',
            color: '#050505',
            fontFamily: "'Space Grotesk', sans-serif",
            fontSize: '0.875rem',
            fontWeight: 600,
            letterSpacing: '0.05em',
            textTransform: 'uppercase',
            border: 'none',
            borderRadius: '10px',
            cursor: loading ? 'not-allowed' : 'pointer',
            transition: 'transform 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
          }}
          onMouseEnter={(e) => { if (!loading) e.currentTarget.style.transform = 'translateY(-1px)'; }}
          onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; }}
        >
          {loading ? 'Sending…' : 'Send reset link'}
        </button>
      </form>

      <p style={{ textAlign: 'center', marginTop: '1.5rem', fontFamily: 'Inter, sans-serif', fontSize: '0.875rem', color: 'rgba(235,235,235,0.4)' }}>
        <Link
          to="/login"
          style={{ color: '#10b981', textDecoration: 'none', fontWeight: 500 }}
          onMouseEnter={(e) => (e.target.style.opacity = '0.75')}
          onMouseLeave={(e) => (e.target.style.opacity = '1')}
        >
          ← Back to sign in
        </Link>
      </p>
    </div>
  );
};

export default ForgotPassword;
