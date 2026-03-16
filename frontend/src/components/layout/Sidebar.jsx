import { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Home, Map, FileText, User, LogOut } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import Logo from '../Logo';

const Sidebar = () => {
  const location = useLocation();
  const { logout, user } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  // Lock body scroll while drawer is open
  useEffect(() => {
    document.body.style.overflow = mobileOpen ? 'hidden' : '';
    return () => { document.body.style.overflow = ''; };
  }, [mobileOpen]);

  const menuItems = [
    { icon: Home,     label: 'Dashboard',    path: '/dashboard' },
    { icon: Map,      label: 'Fields',       path: '/fields' },
    { icon: FileText, label: 'Prescriptions',path: '/prescriptions' },
    { icon: User,     label: 'Profile',      path: '/profile' },
  ];

  const handleLogout = async () => {
    if (mobileOpen) {
      setMobileOpen(false);
    }

    try { await logout(); } catch (e) { console.error('Logout failed:', e); }
  };

  /* ── shared inner content (used in both desktop and mobile drawer) ── */
  const navContent = (showClose = false) => (
    <>
      {/* Logo row */}
      <div style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        height: '64px', padding: '0 1.25rem',
        borderBottom: '1px solid rgba(255,255,255,0.06)', flexShrink: 0,
      }}>
        <Logo variant="banner" style={{ height: '36px', width: 'auto' }} />
        {showClose && (
          <button
            onClick={() => setMobileOpen(false)}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              padding: '6px', borderRadius: '8px',
              color: 'rgba(235,235,235,0.4)',
              display: 'flex', alignItems: 'center',
              transition: 'color 0.2s',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.color = '#EBEBEB'; }}
            onMouseLeave={(e) => { e.currentTarget.style.color = 'rgba(235,235,235,0.4)'; }}
            aria-label="Close menu"
          >
            {/* Inline X icon */}
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        )}
      </div>

      {/* Navigation */}
      <nav style={{ flex: 1, padding: '1.25rem 0.75rem', display: 'flex', flexDirection: 'column', gap: '2px' }}>
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              onClick={() => {
                if (showClose) {
                  setMobileOpen(false);
                }
              }}
              style={{
                display: 'flex', alignItems: 'center', gap: '0.75rem',
                padding: '0.625rem 0.875rem', borderRadius: '10px',
                textDecoration: 'none', fontFamily: 'Inter, sans-serif',
                fontSize: '0.875rem', fontWeight: isActive ? 500 : 400,
                color: isActive ? '#10b981' : 'rgba(235,235,235,0.45)',
                background: isActive ? 'rgba(16,185,129,0.08)' : 'transparent',
                borderLeft: isActive ? '2px solid #10b981' : '2px solid transparent',
                transition: 'all 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
              }}
              onMouseEnter={(e) => {
                if (!isActive) {
                  e.currentTarget.style.color = 'rgba(235,235,235,0.8)';
                  e.currentTarget.style.background = 'rgba(255,255,255,0.04)';
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive) {
                  e.currentTarget.style.color = 'rgba(235,235,235,0.45)';
                  e.currentTarget.style.background = 'transparent';
                }
              }}
            >
              <Icon size={17} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* User / Logout */}
      <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', padding: '1rem 0.75rem', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.5rem 0.875rem', marginBottom: '0.25rem' }}>
          <div style={{
            width: '34px', height: '34px', borderRadius: '50%',
            background: 'rgba(16,185,129,0.12)', border: '1px solid rgba(16,185,129,0.2)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
          }}>
            <span style={{ fontFamily: "'Space Grotesk', sans-serif", fontSize: '0.8rem', fontWeight: 600, color: '#10b981' }}>
              {(user?.user_metadata?.display_name || user?.email)?.[0]?.toUpperCase() || 'U'}
            </span>
          </div>
          <p style={{
            fontFamily: 'Inter, sans-serif', fontSize: '0.8rem',
            color: 'rgba(235,235,235,0.5)', margin: 0,
            overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', minWidth: 0,
          }}>
            {user?.user_metadata?.display_name || user?.email || 'User'}
          </p>
        </div>
        <button
          onClick={handleLogout}
          style={{
            display: 'flex', alignItems: 'center', gap: '0.75rem',
            padding: '0.625rem 0.875rem', width: '100%',
            background: 'transparent', border: 'none', borderRadius: '10px',
            cursor: 'pointer', fontFamily: 'Inter, sans-serif',
            fontSize: '0.875rem', color: 'rgba(239,68,68,0.6)',
            transition: 'color 0.2s, background 0.2s',
          }}
          onMouseEnter={(e) => { e.currentTarget.style.color = '#ef4444'; e.currentTarget.style.background = 'rgba(239,68,68,0.07)'; }}
          onMouseLeave={(e) => { e.currentTarget.style.color = 'rgba(239,68,68,0.6)'; e.currentTarget.style.background = 'transparent'; }}
        >
          <LogOut size={17} />
          <span>Log out</span>
        </button>
      </div>
    </>
  );

  return (
    <>
      {/* ── Desktop sidebar (lg+) ── */}
      <aside
        className="hidden lg:flex lg:flex-col"
        style={{
          width: '240px', flexShrink: 0,
          height: '100vh', position: 'sticky', top: 0,
          background: '#080808',
          borderRight: '1px solid rgba(255,255,255,0.06)',
          overflowY: 'auto',
        }}
      >
        {navContent(false)}
      </aside>

      {/* ── Mobile: animated hamburger button (< lg) ── */}
      <button
        className="flex flex-col items-center justify-center lg:hidden"
        onClick={() => setMobileOpen((o) => !o)}
        aria-label={mobileOpen ? 'Close menu' : 'Open menu'}
        style={{
          position: 'fixed', top: '14px', left: '14px', zIndex: 60,
          width: '40px', height: '40px', borderRadius: '10px',
          background: 'rgba(8,8,8,0.85)',
          border: '1px solid rgba(255,255,255,0.1)',
          backdropFilter: 'blur(8px)',
          cursor: 'pointer',
          gap: '5px',
          transition: 'border-color 0.2s, background 0.2s',
        }}
        onMouseEnter={(e) => { e.currentTarget.style.borderColor = 'rgba(16,185,129,0.4)'; }}
        onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'; }}
      >
        {/* Line 1 */}
        <span style={{
          display: 'block', width: '18px', height: '1.5px',
          background: mobileOpen ? '#10b981' : '#EBEBEB',
          borderRadius: '2px',
          transformOrigin: 'center',
          transform: mobileOpen ? 'translateY(6.5px) rotate(45deg)' : 'none',
          transition: 'transform 0.35s cubic-bezier(0.16,1,0.3,1), background 0.2s',
        }} />
        {/* Line 2 */}
        <span style={{
          display: 'block', width: '18px', height: '1.5px',
          background: '#EBEBEB', borderRadius: '2px',
          opacity: mobileOpen ? 0 : 1,
          transform: mobileOpen ? 'scaleX(0)' : 'scaleX(1)',
          transition: 'opacity 0.25s ease, transform 0.25s ease',
        }} />
        {/* Line 3 */}
        <span style={{
          display: 'block', width: '18px', height: '1.5px',
          background: mobileOpen ? '#10b981' : '#EBEBEB',
          borderRadius: '2px',
          transformOrigin: 'center',
          transform: mobileOpen ? 'translateY(-6.5px) rotate(-45deg)' : 'none',
          transition: 'transform 0.35s cubic-bezier(0.16,1,0.3,1), background 0.2s',
        }} />
      </button>

      {/* ── Mobile: backdrop ── */}
      <div
        className="lg:hidden"
        onClick={() => setMobileOpen(false)}
        style={{
          position: 'fixed', inset: 0, zIndex: 49,
          background: 'rgba(0,0,0,0.65)',
          backdropFilter: 'blur(4px)',
          WebkitBackdropFilter: 'blur(4px)',
          opacity: mobileOpen ? 1 : 0,
          pointerEvents: mobileOpen ? 'auto' : 'none',
          transition: 'opacity 0.35s cubic-bezier(0.16,1,0.3,1)',
        }}
      />

      {/* ── Mobile: slide-in drawer ── */}
      <aside
        className="lg:hidden"
        style={{
          position: 'fixed', top: 0, left: 0, bottom: 0,
          width: '260px', zIndex: 50,
          display: 'flex', flexDirection: 'column',
          background: '#080808',
          borderRight: '1px solid rgba(255,255,255,0.06)',
          overflowY: 'auto',
          transform: mobileOpen ? 'translateX(0)' : 'translateX(-110%)',
          transition: 'transform 0.45s cubic-bezier(0.16,1,0.3,1)',
          willChange: 'transform',
          boxShadow: mobileOpen ? '8px 0 40px rgba(0,0,0,0.6)' : 'none',
        }}
      >
        {navContent(true)}
      </aside>
    </>
  );
};

export default Sidebar;
