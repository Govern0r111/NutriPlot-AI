import { cn } from '../../lib/utils';

const Spinner = ({ size = 'md', className }) => {
  const sizeClasses = {
    sm: 'w-4 h-4 border-2',
    md: 'w-8 h-8 border-3',
    lg: 'w-12 h-12 border-4',
    xl: 'w-16 h-16 border-4',
  };

  return (
    <div
      className={cn(
        'inline-block rounded-full border-solid border-green-600',
        'border-t-transparent animate-spin',
        sizeClasses[size],
        className
      )}
      role="status"
      aria-label="Loading"
    >
      <span className="sr-only">Loading...</span>
    </div>
  );
};

const LoadingOverlay = ({ message = 'Loading...', fullScreen = false }) => {
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center gap-4',
        fullScreen ? 'fixed inset-0 bg-white/90 backdrop-blur-sm z-50' : 'py-12'
      )}
    >
      <Spinner size="lg" />
      {message && <p className="text-gray-600 text-sm">{message}</p>}
    </div>
  );
};

export { Spinner, LoadingOverlay };
export default Spinner;
