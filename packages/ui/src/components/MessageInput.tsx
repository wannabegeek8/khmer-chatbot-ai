"use client";
import React from 'react';
import { Button } from './Button';

interface MessageInputContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
}

export const MessageInputContainer: React.FC<MessageInputContainerProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const containerStyles = {
    display: 'flex',
    alignItems: 'flex-end',
    padding: '16px',
    backgroundColor: '#ffffff',
    borderTop: '1px solid #e5e7eb',
    gap: '12px',
    ...style,
  };

  return (
    <div style={containerStyles} {...props}>
      {children}
    </div>
  );
};

interface MessageTextAreaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {}

export const MessageTextArea: React.FC<MessageTextAreaProps> = ({ 
  style, 
  ...props 
}) => {
  const textAreaStyles = {
    flex: 1,
    minHeight: '40px',
    maxHeight: '120px',
    paddingTop: '10px',
    paddingBottom: '10px',
    paddingLeft: '12px',
    paddingRight: '12px',
    borderRadius: '20px',
    border: '1px solid #e5e7eb',
    backgroundColor: '#f9fafb',
    fontSize: '16px',
    lineHeight: '20px',
    resize: 'none' as const,
    outline: 'none',
    fontFamily: 'inherit',
    ...style,
  };

  return (
    <textarea 
      style={textAreaStyles} 
      {...props}
      onFocus={(e) => {
        e.target.style.borderColor = '#3b82f6';
        props.onFocus?.(e);
      }}
      onBlur={(e) => {
        e.target.style.borderColor = '#e5e7eb';
        props.onBlur?.(e);
      }}
    />
  );
};

interface SendButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode;
}

export const SendButton: React.FC<SendButtonProps> = ({ 
  children, 
  style, 
  disabled,
  ...props 
}) => {
  const buttonStyles = {
    minWidth: '44px',
    height: '44px',
    borderRadius: '22px',
    padding: '0',
    opacity: disabled ? 0.5 : 1,
    backgroundColor: disabled ? '#9ca3af' : '#3b82f6',
    ...style,
  };

  return (
    <Button 
      style={buttonStyles} 
      disabled={disabled}
      {...props}
    >
      {children}
    </Button>
  );
};

interface LanguageToggleProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  active?: boolean;
  children: React.ReactNode;
}

export const LanguageToggle: React.FC<LanguageToggleProps> = ({ 
  active = false,
  children, 
  style, 
  ...props 
}) => {
  const toggleStyles = {
    minWidth: '60px',
    backgroundColor: active ? '#3b82f6' : '#e5e7eb',
    color: active ? 'white' : '#374151',
    ...style,
  };

  return (
    <Button 
      size="small"
      variant={active ? 'primary' : 'secondary'}
      style={toggleStyles}
      {...props}
    >
      {children}
    </Button>
  );
};
