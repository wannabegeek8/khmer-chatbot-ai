import React from 'react';

// Platform detection
const isWeb = typeof window !== 'undefined' && typeof document !== 'undefined';

// Cross-platform components that work on both web and mobile
interface CrossPlatformViewProps {
  style?: any;
  children: React.ReactNode;
  [key: string]: any;
}

interface CrossPlatformTextProps {
  style?: any;
  children: React.ReactNode;
  [key: string]: any;
}

interface CrossPlatformTextInputProps {
  style?: any;
  value?: string;
  onChangeText?: (text: string) => void;
  onChange?: (e: any) => void;
  placeholder?: string;
  multiline?: boolean;
  editable?: boolean;
  disabled?: boolean;
  onKeyPress?: (e: any) => void;
  onFocus?: (e: any) => void;
  onBlur?: (e: any) => void;
  [key: string]: any;
}

interface CrossPlatformTouchableProps {
  style?: any;
  onPress?: () => void;
  onClick?: () => void;
  disabled?: boolean;
  children: React.ReactNode;
  [key: string]: any;
}

// Platform-specific imports
let View: React.ComponentType<any>;
let Text: React.ComponentType<any>;
let TextInput: React.ComponentType<any>;
let TouchableOpacity: React.ComponentType<any>;
let ScrollView: React.ComponentType<any>;

if (isWeb) {
  // Web implementations using HTML elements
  View = ({ style, children, ...props }: CrossPlatformViewProps) => (
    <div style={style} {...props}>{children}</div>
  );
  
  Text = ({ style, children, ...props }: CrossPlatformTextProps) => (
    <span style={style} {...props}>{children}</span>
  );
  
  TextInput = ({ 
    style, 
    value, 
    onChangeText, 
    onChange,
    placeholder, 
    multiline, 
    disabled,
    onKeyPress,
    onFocus,
    onBlur,
    ...props 
  }: CrossPlatformTextInputProps) => {
    const Element = multiline ? 'textarea' : 'input';
    return React.createElement(Element, {
      style,
      value,
      onChange: (e: any) => {
        onChangeText?.(e.target.value);
        onChange?.(e);
      },
      placeholder,
      disabled,
      onKeyPress,
      onFocus,
      onBlur,
      ...props
    });
  };
  
  TouchableOpacity = ({ 
    style, 
    onPress, 
    onClick, 
    disabled, 
    children, 
    ...props 
  }: CrossPlatformTouchableProps) => (
    <button 
      style={{
        border: 'none',
        background: 'transparent',
        cursor: disabled ? 'not-allowed' : 'pointer',
        ...style
      }}
      onClick={onPress || onClick}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
  
  ScrollView = ({ style, children, ...props }: CrossPlatformViewProps) => (
    <div style={{ ...style, overflow: 'auto' }} {...props}>{children}</div>
  );
} else {
  // React Native implementations
  const RN = require('react-native');
  View = RN.View;
  Text = RN.Text;
  TextInput = RN.TextInput;
  TouchableOpacity = RN.TouchableOpacity;
  ScrollView = RN.ScrollView;
}

export {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView
};
