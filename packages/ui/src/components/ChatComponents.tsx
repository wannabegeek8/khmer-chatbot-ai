import React from 'react';
import { View, Text, TextInput, TouchableOpacity, ScrollView } from './CrossPlatform';

interface ChatContainerProps {
  style?: any;
  children: React.ReactNode;
}

export const ChatContainer: React.FC<ChatContainerProps> = ({ children, style }) => (
  <View style={[{
    flex: 1,
    backgroundColor: '#ffffff',
  }, style]}>
    {children}
  </View>
);

interface ChatHeaderProps {
  style?: any;
  children: React.ReactNode;
}

export const ChatHeader: React.FC<ChatHeaderProps> = ({ children, style }) => (
  <View style={[{
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 16,
    backgroundColor: '#f9fafb',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  }, style]}>
    {children}
  </View>
);

interface ChatTitleProps {
  style?: any;
  children: React.ReactNode;
}

export const ChatTitle: React.FC<ChatTitleProps> = ({ children, style }) => (
  <Text style={[{
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
  }, style]}>
    {children}
  </Text>
);

interface ChatMessagesContainerProps {
  style?: any;
  children: React.ReactNode;
}

export const ChatMessagesContainer: React.FC<ChatMessagesContainerProps> = ({ children, style }) => (
  <ScrollView style={[{
    flex: 1,
    paddingTop: 8,
    paddingBottom: 8,
  }, style]}>
    {children}
  </ScrollView>
);

interface ChatBubbleContainerProps {
  role: 'user' | 'assistant';
  style?: any;
  children: React.ReactNode;
}

export const ChatBubbleContainer: React.FC<ChatBubbleContainerProps> = ({ role, children, style }) => (
  <View style={[{
    flexDirection: 'row',
    marginTop: 8,
    marginBottom: 8,
    paddingLeft: 16,
    paddingRight: 16,
    justifyContent: role === 'user' ? 'flex-end' : 'flex-start',
  }, style]}>
    {children}
  </View>
);

interface ChatBubbleProps {
  role: 'user' | 'assistant';
  style?: any;
  children: React.ReactNode;
}

export const ChatBubble: React.FC<ChatBubbleProps> = ({ role, children, style }) => (
  <View style={[{
    maxWidth: '70%',
    paddingTop: 12,
    paddingBottom: 12,
    paddingLeft: 16,
    paddingRight: 16,
    borderRadius: 18,
    backgroundColor: role === 'user' ? '#3b82f6' : '#f3f4f6',
    borderBottomRightRadius: role === 'user' ? 4 : 18,
    borderBottomLeftRadius: role === 'assistant' ? 4 : 18,
  }, style]}>
    {children}
  </View>
);

interface ChatMessageProps {
  role: 'user' | 'assistant';
  style?: any;
  children: React.ReactNode;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ role, children, style }) => (
  <Text style={[{
    lineHeight: 20,
    color: role === 'user' ? 'white' : '#1f2937',
    fontSize: 16,
  }, style]}>
    {children}
  </Text>
);

interface MessageInputContainerProps {
  style?: any;
  children: React.ReactNode;
}

export const MessageInputContainer: React.FC<MessageInputContainerProps> = ({ children, style }) => (
  <View style={[{
    flexDirection: 'row',
    alignItems: 'flex-end',
    padding: 16,
    backgroundColor: '#ffffff',
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
    gap: 12,
  }, style]}>
    {children}
  </View>
);

interface MessageTextAreaProps {
  style?: any;
  value?: string;
  onChangeText?: (text: string) => void;
  onChange?: (e: any) => void;
  placeholder?: string;
  editable?: boolean;
  disabled?: boolean;
  multiline?: boolean;
  onKeyPress?: (e: any) => void;
}

export const MessageTextArea: React.FC<MessageTextAreaProps> = ({ 
  style, 
  value,
  onChangeText,
  onChange,
  placeholder,
  editable = true,
  disabled = false,
  multiline = true,
  onKeyPress,
  ...props
}) => (
  <TextInput
    style={[{
      flex: 1,
      minHeight: 40,
      maxHeight: 120,
      paddingTop: 10,
      paddingBottom: 10,
      paddingLeft: 12,
      paddingRight: 12,
      borderRadius: 20,
      borderWidth: 1,
      borderColor: '#e5e7eb',
      backgroundColor: '#f9fafb',
      fontSize: 16,
      fontFamily: 'inherit',
    }, style]}
    value={value}
    onChangeText={onChangeText}
    onChange={onChange}
    placeholder={placeholder}
    editable={editable && !disabled}
    multiline={multiline}
    onKeyPress={onKeyPress}
    {...props}
  />
);

interface SendButtonProps {
  style?: any;
  onPress?: () => void;
  onClick?: () => void;
  disabled?: boolean;
  children: React.ReactNode;
}

export const SendButton: React.FC<SendButtonProps> = ({ 
  style, 
  onPress,
  onClick,
  disabled = false,
  children
}) => (
  <TouchableOpacity
    style={[{
      minWidth: 44,
      height: 44,
      borderRadius: 22,
      backgroundColor: disabled ? '#9ca3af' : '#3b82f6',
      justifyContent: 'center',
      alignItems: 'center',
      opacity: disabled ? 0.5 : 1,
    }, style]}
    onPress={onPress || onClick}
    disabled={disabled}
  >
    <Text style={{
      color: 'white',
      fontWeight: 'bold',
      fontSize: 16,
    }}>
      {children}
    </Text>
  </TouchableOpacity>
);

interface LanguageToggleProps {
  style?: any;
  onPress?: () => void;
  onClick?: () => void;
  active?: boolean;
  children: React.ReactNode;
}

export const LanguageToggle: React.FC<LanguageToggleProps> = ({ 
  style,
  onPress,
  onClick,
  active = false,
  children
}) => (
  <TouchableOpacity
    style={[{
      minWidth: 60,
      paddingHorizontal: 12,
      paddingVertical: 8,
      borderRadius: 8,
      backgroundColor: active ? '#3b82f6' : '#e5e7eb',
      justifyContent: 'center',
      alignItems: 'center',
    }, style]}
    onPress={onPress || onClick}
  >
    <Text style={{
      color: active ? 'white' : '#374151',
      fontWeight: active ? 'bold' : 'normal',
      fontSize: 14,
    }}>
      {children}
    </Text>
  </TouchableOpacity>
);
