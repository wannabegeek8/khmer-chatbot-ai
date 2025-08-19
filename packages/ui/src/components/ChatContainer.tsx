"use client";
import React from 'react';

interface ChatContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
}

export const ChatContainer: React.FC<ChatContainerProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const containerStyles = {
    display: 'flex',
    flexDirection: 'column' as const,
    height: '100vh',
    backgroundColor: '#ffffff',
    ...style,
  };

  return (
    <div style={containerStyles} {...props}>
      {children}
    </div>
  );
};

interface ChatHeaderProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
}

export const ChatHeader: React.FC<ChatHeaderProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const headerStyles = {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '16px',
    backgroundColor: '#f9fafb',
    borderBottom: '1px solid #e5e7eb',
    ...style,
  };

  return (
    <div style={headerStyles} {...props}>
      {children}
    </div>
  );
};

interface ChatTitleProps extends React.HTMLAttributes<HTMLHeadingElement> {
  children: React.ReactNode;
}

export const ChatTitle: React.FC<ChatTitleProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const titleStyles = {
    fontSize: '20px',
    fontWeight: 'bold',
    color: '#1f2937',
    margin: 0,
    ...style,
  };

  return (
    <h1 style={titleStyles} {...props}>
      {children}
    </h1>
  );
};

interface ChatMessagesContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
}

export const ChatMessagesContainer: React.FC<ChatMessagesContainerProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const messagesStyles = {
    flex: 1,
    overflowY: 'auto' as const,
    paddingTop: '8px',
    paddingBottom: '8px',
    ...style,
  };

  return (
    <div style={messagesStyles} {...props}>
      {children}
    </div>
  );
};

interface ChatLoadingIndicatorProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
}

export const ChatLoadingIndicator: React.FC<ChatLoadingIndicatorProps> = ({ 
  children, 
  style, 
  ...props 
}) => {
  const loadingStyles = {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '16px',
    gap: '8px',
    ...style,
  };

  return (
    <div style={loadingStyles} {...props}>
      {children}
    </div>
  );
};

interface TypingIndicatorProps extends React.HTMLAttributes<HTMLDivElement> {}

export const TypingIndicator: React.FC<TypingIndicatorProps> = ({ 
  style, 
  ...props 
}) => {
  const indicatorStyles = {
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
    padding: '16px',
    ...style,
  };

  const dotStyles = {
    width: '8px',
    height: '8px',
    borderRadius: '4px',
    backgroundColor: '#9ca3af',
  };

  // Simple pulsing animation using opacity instead of complex keyframes
  const dot1Styles = {
    ...dotStyles,
    animation: 'pulse 1.4s infinite ease-in-out',
    animationDelay: '0s',
  };

  const dot2Styles = {
    ...dotStyles,
    animation: 'pulse 1.4s infinite ease-in-out',
    animationDelay: '0.2s',
  };

  const dot3Styles = {
    ...dotStyles,
    animation: 'pulse 1.4s infinite ease-in-out',
    animationDelay: '0.4s',
  };

  React.useEffect(() => {
    // Inject CSS animation keyframes into document head
    const styleId = 'typing-indicator-animation';
    if (!document.getElementById(styleId)) {
      const style = document.createElement('style');
      style.id = styleId;
      style.textContent = `
        @keyframes pulse {
          0%, 60%, 100% {
            opacity: 0.3;
            transform: scale(0.8);
          }
          30% {
            opacity: 1;
            transform: scale(1);
          }
        }
      `;
      document.head.appendChild(style);
    }
  }, []);

  return (
    <div style={indicatorStyles} {...props}>
      <div style={dot1Styles} />
      <div style={dot2Styles} />
      <div style={dot3Styles} />
    </div>
  );
};
