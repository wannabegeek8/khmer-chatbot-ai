"use client";
import React from 'react';
import { Text } from './Text';

interface ChatBubbleContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  role: 'user' | 'assistant';
  children: React.ReactNode;
}

export const ChatBubbleContainer: React.FC<ChatBubbleContainerProps> = ({ 
  role, 
  children, 
  style, 
  ...props 
}) => {
  const containerStyles = {
    display: 'flex',
    marginTop: '8px',
    marginBottom: '8px',
    paddingLeft: '16px',
    paddingRight: '16px',
    justifyContent: role === 'user' ? 'flex-end' : 'flex-start',
    ...style,
  };

  return (
    <div style={containerStyles} {...props}>
      {children}
    </div>
  );
};

interface ChatBubbleProps extends React.HTMLAttributes<HTMLDivElement> {
  role: 'user' | 'assistant';
  children: React.ReactNode;
}

export const ChatBubble: React.FC<ChatBubbleProps> = ({ 
  role, 
  children, 
  style, 
  ...props 
}) => {
  const bubbleStyles = {
    maxWidth: '70%',
    paddingTop: '12px',
    paddingBottom: '12px',
    paddingLeft: '16px',
    paddingRight: '16px',
    borderRadius: '18px',
    backgroundColor: role === 'user' ? '#3b82f6' : '#f3f4f6',
    borderBottomRightRadius: role === 'user' ? '4px' : '18px',
    borderBottomLeftRadius: role === 'assistant' ? '4px' : '18px',
    ...style,
  };

  return (
    <div style={bubbleStyles} {...props}>
      {children}
    </div>
  );
};

interface ChatMessageProps {
  role: 'user' | 'assistant';
  children: React.ReactNode;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ role, children }) => {
  return (
    <Text 
      style={{
        lineHeight: '20px',
        color: role === 'user' ? 'white' : '#1f2937',
      }}
    >
      {children}
    </Text>
  );
};

interface ChatTimestampProps {
  role: 'user' | 'assistant';
  children: React.ReactNode;
}

export const ChatTimestamp: React.FC<ChatTimestampProps> = ({ role, children }) => {
  return (
    <Text 
      size="xs"
      style={{
        color: '#6b7280',
        marginTop: '4px',
        textAlign: role === 'user' ? 'right' : 'left',
      }}
    >
      {children}
    </Text>
  );
};
