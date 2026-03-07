import { Link, useLocation } from 'react-router-dom';
import { Home, Map, Camera, FileText, User, LogOut } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import Logo from '../Logo';

const Sidebar = () => {
  const location = useLocation();
  const { logout, user } = useAuth();

  const menuItems = [
    { icon: Home, label: 'Dashboard', path: '/dashboard' },
    { icon: Map, label: 'Fields', path: '/fields' },
    { icon: Camera, label: 'Scans', path: '/scans' },
    { icon: FileText, label: 'Prescriptions', path: '/prescriptions' },
    { icon: User, label: 'Profile', path: '/profile' },
  ];

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  return (
    <aside
      className="hidden lg:flex lg:flex-col"
      style={{
        width: '240px',
        flexShrink: 0,
        height: '100vh',
        position: 'sticky',
        top: 0,
        background: '#080808',
        borderRight: '1px solid rgba(255,255,255,0.06)',
        overflowY: 'auto',
      }}
    >
      {/* Logo */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        height: '64px',
        padding: '0 1.25rem',
        borderBottom: '1px solid rgba(255,255,255,0.06)',
        flexShrink: 0,
      }}>
        <Logo variant="banner" style={{ height: '36px', width: 'auto' }} />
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
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                padding: '0.625rem 0.875rem',
                borderRadius: '10px',
                textDecoration: 'none',
                fontFamily: 'Inter, sans-serif',
                fontSize: '0.875rem',
                fontWeight: isActive ? 500 : 400,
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
      <div style={{
        borderTop: '1px solid rgba(255,255,255,0.06)',
        padding: '1rem 0.75rem',
        flexShrink: 0,
      }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          padding: '0.5rem 0.875rem',
          marginBottom: '0.25rem',
        }}>
          <div style={{
            width: '34px',
            height: '34px',
            borderRadius: '50%',
            background: 'rgba(16,185,129,0.12)',
            border: '1px solid rgba(16,185,129,0.2)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}>
            <span style={{
              fontFamily: "'Space Grotesk', sans-serif",
              fontSize: '0.8rem',
              fontWeight: 600,
              color: '#10b981',
            }}>
              {user?.email?.[0]?.toUpperCase() || 'U'}
            </span>
          </div>
          <p style={{
            fontFamily: 'Inter, sans-serif',
            fontSize: '0.8rem',
            color: 'rgba(235,235,235,0.5)',
            margin: 0,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
            minWidth: 0,
          }}>
            {user?.email || 'User'}
          </p>
        </div>
        <button
          onClick={handleLogout}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.75rem',
            padding: '0.625rem 0.875rem',
            width: '100%',
            background: 'transparent',
            border: 'none',
            borderRadius: '10px',
            cursor: 'pointer',
            fontFamily: 'Inter, sans-serif',
            fontSize: '0.875rem',
            color: 'rgba(239,68,68,0.6)',
            transition: 'color 0.2s, background 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.color = '#ef4444';
            e.currentTarget.style.background = 'rgba(239,68,68,0.07)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.color = 'rgba(239,68,68,0.6)';
            e.currentTarget.style.background = 'transparent';
          }}
        >
          <LogOut size={17} />
          <span>Log out</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
