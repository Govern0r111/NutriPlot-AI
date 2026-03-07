import { Link, useLocation } from 'react-router-dom';
import { Home, Map, Camera, FileText, User } from 'lucide-react';

const BottomNav = () => {
  const location = useLocation();

  const menuItems = [
    { icon: Home, label: 'Home', path: '/dashboard' },
    { icon: Map, label: 'Fields', path: '/fields' },
    { icon: Camera, label: 'Scan', path: '/scans' },
    { icon: FileText, label: 'Reports', path: '/prescriptions' },
    { icon: User, label: 'Profile', path: '/profile' },
  ];

  return (
    <nav
      className="lg:hidden"
      style={{
        position: 'fixed',
        bottom: 0,
        left: 0,
        right: 0,
        background: '#080808',
        borderTop: '1px solid rgba(255,255,255,0.07)',
        zIndex: 50,
        display: 'grid',
        gridTemplateColumns: 'repeat(5, 1fr)',
        height: '60px',
      }}
    >
      {menuItems.map((item) => {
        const Icon = item.icon;
        const isActive = location.pathname === item.path;
        return (
          <Link
            key={item.path}
            to={item.path}
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '3px',
              textDecoration: 'none',
              fontFamily: "'Space Grotesk', sans-serif",
              fontSize: '0.6rem',
              letterSpacing: '0.04em',
              fontWeight: 500,
              color: isActive ? '#10b981' : 'rgba(235,235,235,0.3)',
              transition: 'color 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
            }}
          >
            <Icon size={18} />
            <span>{item.label}</span>
          </Link>
        );
      })}
    </nav>
  );
};

export default BottomNav;
