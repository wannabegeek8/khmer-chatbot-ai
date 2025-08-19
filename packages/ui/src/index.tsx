// Export basic components
export * from './components/Button';
export * from './components/Text';
export * from './components/Card';

// Export cross-platform chat components (default)
export * from './components/ChatComponents';

// Export animated components
export * from './components/AnimatedComponents';

// Export legacy web-only components with Web prefix to avoid conflicts
export {
  ChatContainer as WebChatContainer,
  ChatHeader as WebChatHeader,
  ChatTitle as WebChatTitle,
  ChatMessagesContainer as WebChatMessagesContainer,
  ChatLoadingIndicator,
  TypingIndicator
} from './components/ChatContainer';

export {
  ChatBubbleContainer as WebChatBubbleContainer,
  ChatBubble as WebChatBubble,
  ChatMessage as WebChatMessage,
  ChatTimestamp
} from './components/ChatBubble';

export {
  MessageInputContainer as WebMessageInputContainer,
  MessageTextArea as WebMessageTextArea,
  SendButton as WebSendButton,
  LanguageToggle as WebLanguageToggle
} from './components/MessageInput';
