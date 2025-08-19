import React, { useState, useEffect } from 'react';
import { View, Text } from './CrossPlatform';

// Typing indicator with animated dots
interface TypingIndicatorProps {
  style?: any;
}

export const TypingIndicator: React.FC<TypingIndicatorProps> = ({ style }) => {
  const [dotCount, setDotCount] = useState(1);

  useEffect(() => {
    const interval = setInterval(() => {
      setDotCount(prev => (prev >= 3 ? 1 : prev + 1));
    }, 500);

    return () => clearInterval(interval);
  }, []);

  const dots = '.'.repeat(dotCount);

  return (
    <View style={[{
      flexDirection: 'row',
      alignItems: 'center',
      paddingHorizontal: 16,
      paddingVertical: 8,
    }, style]}>
      <Text style={{
        color: '#6b7280',
        fontSize: 14,
        fontStyle: 'italic',
      }}>
        AI is typing{dots}
      </Text>
    </View>
  );
};

// Fade-in animation for messages
interface FadeInViewProps {
  children: React.ReactNode;
  style?: any;
  delay?: number;
}

export const FadeInView: React.FC<FadeInViewProps> = ({ 
  children, 
  style, 
  delay = 0 
}) => {
  const [opacity, setOpacity] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      setOpacity(1);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <View style={[{
      opacity,
      transition: 'opacity 0.3s ease-in-out',
    }, style]}>
      {children}
    </View>
  );
};

// Pulse animation for send button
interface PulseButtonProps {
  children: React.ReactNode;
  onPress?: () => void;
  disabled?: boolean;
  style?: any;
}

export const PulseButton: React.FC<PulseButtonProps> = ({ 
  children, 
  onPress, 
  disabled, 
  style 
}) => {
  const [isPressed, setIsPressed] = useState(false);

  const handlePress = () => {
    if (!disabled && onPress) {
      setIsPressed(true);
      setTimeout(() => setIsPressed(false), 150);
      onPress();
    }
  };

  return (
    <View
      style={[{
        minWidth: 44,
        height: 44,
        borderRadius: 22,
        backgroundColor: disabled ? '#9ca3af' : '#3b82f6',
        justifyContent: 'center',
        alignItems: 'center',
        opacity: disabled ? 0.5 : 1,
        transform: isPressed ? 'scale(0.95)' : 'scale(1)',
        transition: 'all 0.15s ease-in-out',
        cursor: disabled ? 'not-allowed' : 'pointer',
      }, style]}
      onClick={handlePress}
    >
      <Text style={{
        color: 'white',
        fontWeight: 'bold',
        fontSize: 16,
      }}>
        {children}
      </Text>
    </View>
  );
};

// Smooth slide-in animation for chat bubbles
interface SlideInBubbleProps {
  children: React.ReactNode;
  role: 'user' | 'assistant';
  style?: any;
}

export const SlideInBubble: React.FC<SlideInBubbleProps> = ({ 
  children, 
  role, 
  style 
}) => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(true);
    }, 50);

    return () => clearTimeout(timer);
  }, []);

  return (
    <View style={[{
      transform: isVisible 
        ? 'translateX(0)' 
        : role === 'user' 
          ? 'translateX(20px)' 
          : 'translateX(-20px)',
      opacity: isVisible ? 1 : 0,
      transition: 'all 0.3s ease-out',
    }, style]}>
      {children}
    </View>
  );
};

// Loading spinner
interface LoadingSpinnerProps {
  size?: number;
  color?: string;
  style?: any;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ 
  size = 20, 
  color = '#3b82f6',
  style 
}) => {
  return (
    <View style={[{
      width: size,
      height: size,
      borderWidth: 2,
      borderColor: `${color}20`,
      borderTopColor: color,
      borderRadius: size / 2,
      animation: 'spin 1s linear infinite',
    }, style]} />
  );
};

// Enhanced chat input with focus animations
interface AnimatedTextInputProps {
  style?: any;
  value?: string;
  onChangeText?: (text: string) => void;
  placeholder?: string;
  editable?: boolean;
  multiline?: boolean;
  onFocus?: () => void;
  onBlur?: () => void;
}

export const AnimatedTextInput: React.FC<AnimatedTextInputProps> = ({ 
  style,
  onFocus,
  onBlur,
  ...props
}) => {
  const [isFocused, setIsFocused] = useState(false);

  const handleFocus = () => {
    setIsFocused(true);
    onFocus?.();
  };

  const handleBlur = () => {
    setIsFocused(false);
    onBlur?.();
  };

  return (
    <View style={[{
      flex: 1,
      minHeight: 40,
      maxHeight: 120,
      paddingTop: 10,
      paddingBottom: 10,
      paddingLeft: 12,
      paddingRight: 12,
      borderRadius: 20,
      borderWidth: 2,
      borderColor: isFocused ? '#3b82f6' : '#e5e7eb',
      backgroundColor: isFocused ? '#ffffff' : '#f9fafb',
      fontSize: 16,
      transition: 'all 0.2s ease-in-out',
      boxShadow: isFocused ? '0 0 0 3px rgba(59, 130, 246, 0.1)' : 'none',
    }, style]}>
      <input
        style={{
          width: '100%',
          height: '100%',
          border: 'none',
          outline: 'none',
          backgroundColor: 'transparent',
          fontSize: 'inherit',
          fontFamily: 'inherit',
          resize: 'none',
        }}
        onFocus={handleFocus}
        onBlur={handleBlur}
        {...props}
      />
    </View>
  );
};
