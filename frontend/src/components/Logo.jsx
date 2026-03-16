import logoMark from '../assets/favicon.jpeg';
import logoBanner from '../assets/bitmap.png';

/**
 * NutriPlot AI – Logo Component
 *
 * Props:
 *   variant   – 'mark' | 'banner'   (default: 'banner')
 *   className – applied to the <img> element
 *   alt       – alt text override
 */
const Logo = ({ variant = 'banner', className = '', alt, ...props }) => {
  if (variant === 'mark') {
    return (
      <img
        src={logoMark}
        alt={alt ?? 'NutriPlot AI icon'}
        className={className}
        {...props}
      />
    );
  }

  return (
    <img
      src={logoBanner}
      alt={alt ?? 'NutriPlot AI'}
      className={className}
      {...props}
    />
  );
};

export default Logo;
