import { Link, useLocation } from 'react-router-dom';
import { Home, Map, Camera, FileText, User } from 'lucide-react';
import { cn } from '../../lib/utils';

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
    <nav className="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-50">
      <div className="grid grid-cols-5 h-16">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;

          return (
            <Link
              key={item.path}
              to={item.path}
              className={cn(
                'flex flex-col items-center justify-center gap-1',
                'text-xs font-medium transition-colors',
                isActive
                  ? 'text-green-600'
                  : 'text-gray-600 hover:text-gray-900'
              )}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
};

export default BottomNav;
