"use client";
import React from 'react';

interface TextProps extends React.HTMLAttributes<HTMLSpanElement> {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl' | '3xl';
  weight?: 'normal' | 'medium' | 'bold';
  align?: 'left' | 'center' | 'right';
  children: React.ReactNode;
  as?: 'span' | 'p' | 'div' | 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';
}

export const Text: React.FC<TextProps> = ({ 
  size = 'md', 
  weight = 'normal', 
  align = 'left',
  as: Component = 'span',
  children, 
  style,
  ...props 
}) => {
  const sizeStyles = {
    xs: { fontSize: '12px' },
    sm: { fontSize: '14px' },
    md: { fontSize: '16px' },
    lg: { fontSize: '20px' },
    xl: { fontSize: '24px' },
    '2xl': { fontSize: '30px' },
    '3xl': { fontSize: '36px' },
  };

  const weightStyles = {
    normal: { fontWeight: 'normal' },
    medium: { fontWeight: '500' },
    bold: { fontWeight: 'bold' },
  };

  const alignStyles = {
    left: { textAlign: 'left' as const },
    center: { textAlign: 'center' as const },
    right: { textAlign: 'right' as const },
  };

  const combinedStyles = {
    color: '#1f2937',
    ...sizeStyles[size],
    ...weightStyles[weight],
    ...alignStyles[align],
    ...style,
  };

  return (
    <Component style={combinedStyles} {...props}>
      {children}
    </Component>
  );
};