import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  size?: 'small' | 'medium' | 'large';
  variant?: 'elevated' | 'outlined' | 'flat';
  children: React.ReactNode;
}

export const Card: React.FC<CardProps> = ({ 
  size = 'medium', 
  variant = 'elevated',
  children, 
  style,
  ...props 
}) => {
  const baseStyles = {
    backgroundColor: 'white',
    borderRadius: '10px',
    transition: 'all 0.2s ease',
  };

  const sizeStyles = {
    small: { padding: '12px' },
    medium: { padding: '16px' },
    large: { padding: '24px' },
  };

  const variantStyles = {
    elevated: {
      boxShadow: '0 2px 10px rgba(0, 0, 0, 0.1)',
    },
    outlined: {
      backgroundColor: 'transparent',
      border: '1px solid #e5e7eb',
      boxShadow: 'none',
    },
    flat: {
      boxShadow: 'none',
    },
  };

  const combinedStyles = {
    ...baseStyles,
    ...sizeStyles[size],
    ...variantStyles[variant],
    ...style,
  };

  return (
    <div style={combinedStyles} {...props}>
      {children}
    </div>
  );
};