import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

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

const labelBase = {
  display: 'block',
  fontFamily: "'Space Grotesk', sans-serif",
  fontSize: '0.7rem',
  letterSpacing: '0.1em',
  textTransform: 'uppercase',
  color: 'rgba(235,235,235,0.4)',
  marginBottom: '0.5rem',
};

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);
  const navigate = useNavigate();
  const { login, loginWithGoogle } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(email, password);
      navigate('/prescriptions', { replace: true });
    } catch (err) {
      setError(err.message || err.response?.data?.detail || 'Failed to login. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSignIn = async () => {
    setError('');
    setGoogleLoading(true);
    try {
      await loginWithGoogle();
    } catch (err) {
      setError(err.message || 'Failed to sign in with Google. Please try again.');
      setGoogleLoading(false);
    }
  };

  return (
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
      {/* Background blobs */}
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

        {/* Glass card */}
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
              Welcome back
            </h1>
            <p style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.875rem', color: 'rgba(235,235,235,0.4)', margin: 0 }}>
              Sign in to your NutriPlot AI account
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

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {/* Email */}
            <div>
              <label htmlFor="email" style={labelBase}>Email address</label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                style={inputBase}
                onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.09)')}
              />
            </div>

            {/* Password */}
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                <label htmlFor="password" style={{ ...labelBase, marginBottom: 0 }}>Password</label>
                <Link
                  to="/forgot-password"
                  style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.75rem', color: 'rgba(16,185,129,0.7)', textDecoration: 'none' }}
                  onMouseEnter={(e) => (e.target.style.color = '#10b981')}
                  onMouseLeave={(e) => (e.target.style.color = 'rgba(16,185,129,0.7)')}
                >
                  Forgot password?
                </Link>
              </div>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                style={inputBase}
                onFocus={(e) => (e.target.style.borderColor = 'rgba(16,185,129,0.5)')}
                onBlur={(e) => (e.target.style.borderColor = 'rgba(255,255,255,0.09)')}
              />
            </div>

            {/* Submit */}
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
                marginTop: '0.5rem',
              }}
              onMouseEnter={(e) => { if (!loading) e.currentTarget.style.transform = 'translateY(-1px)'; }}
              onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; }}
            >
              {loading ? 'Signing in…' : 'Sign in'}
            </button>
          </form>

          {/* Divider */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', margin: '1.5rem 0' }}>
            <div style={{ flex: 1, height: '1px', background: 'rgba(255,255,255,0.08)' }} />
            <span style={{ fontFamily: 'Inter, sans-serif', fontSize: '0.75rem', color: 'rgba(235,235,235,0.3)', whiteSpace: 'nowrap' }}>
              or continue with
            </span>
            <div style={{ flex: 1, height: '1px', background: 'rgba(255,255,255,0.08)' }} />
          </div>

          {/* Google */}
          <button
            type="button"
            onClick={handleGoogleSignIn}
            disabled={googleLoading || loading}
            style={{
              width: '100%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.75rem',
              padding: '0.75rem 1rem',
              background: 'rgba(255,255,255,0.04)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '10px',
              color: '#EBEBEB',
              fontFamily: 'Inter, sans-serif',
              fontSize: '0.875rem',
              cursor: googleLoading || loading ? 'not-allowed' : 'pointer',
              transition: 'background 0.3s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.3s',
              opacity: googleLoading || loading ? 0.6 : 1,
            }}
            onMouseEnter={(e) => {
              if (!googleLoading && !loading) {
                e.currentTarget.style.background = 'rgba(255,255,255,0.07)';
                e.currentTarget.style.borderColor = 'rgba(255,255,255,0.2)';
              }
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'rgba(255,255,255,0.04)';
              e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)';
            }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24">
              <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
              <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
              <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
              <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
            </svg>
            {googleLoading ? 'Connecting…' : 'Sign in with Google'}
          </button>

          {/* Footer link */}
          <p
            style={{
              textAlign: 'center',
              marginTop: '1.5rem',
              fontFamily: 'Inter, sans-serif',
              fontSize: '0.875rem',
              color: 'rgba(235,235,235,0.4)',
            }}
          >
            Don&apos;t have an account?{' '}
            <Link
              to="/register"
              style={{ color: '#10b981', textDecoration: 'none', fontWeight: 500 }}
              onMouseEnter={(e) => (e.target.style.opacity = '0.75')}
              onMouseLeave={(e) => (e.target.style.opacity = '1')}
            >
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;
