'use client';

import React, { useState, useEffect } from 'react';
import { 
  ChatContainer, 
  ChatHeader, 
  ChatTitle, 
  ChatMessagesContainer,
  ChatBubbleContainer,
  ChatBubble,
  ChatMessage,
  MessageInputContainer,
  MessageTextArea,
  SendButton,
  LanguageToggle,
  TypingIndicator
} from 'ui';
import { 
  createChatApiClient, 
  getLanguageFromText, 
  getGreeting, 
  KHMER_RESPONSES 
} from 'lib';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  language: 'km' | 'en';
}

export default function HomePage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [language, setLanguage] = useState<'km' | 'en'>('km');
  
  const chatApi = createChatApiClient();

  useEffect(() => {
    // Add welcome message
    const welcomeMessage: Message = {
      id: '1',
      content: getGreeting(language),
      role: 'assistant',
      timestamp: new Date(),
      language,
    };
    setMessages([welcomeMessage]);
  }, [language]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      role: 'user',
      timestamp: new Date(),
      language: getLanguageFromText(inputValue),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await chatApi.sendMessage({
        message: inputValue,
        language: userMessage.language,
      });

      if (response.success && response.data) {
        const assistantMessage: Message = {
          id: response.data.messageId,
          content: response.data.message,
          role: 'assistant',
          timestamp: new Date(response.data.timestamp),
          language,
        };
        setMessages(prev => [...prev, assistantMessage]);
      } else {
        throw new Error(response.error || 'Failed to send message');
      }
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: language === 'km' ? KHMER_RESPONSES.error : 'Sorry, there was an error. Please try again.',
        role: 'assistant',
        timestamp: new Date(),
        language,
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="chat-shell">
      <div className="chat-card">
        <ChatHeader className="chat-header">
          <ChatTitle className="chat-title">
            {language === 'km' ? 'ជំនួយការ AI ខ្មែរ' : 'Khmer AI Assistant'}
          </ChatTitle>
          <div style={{ display: 'flex', gap: 8 }}>
            <LanguageToggle 
              active={language === 'km'}
              onClick={() => setLanguage('km')}
            >
              ខ្មែរ
            </LanguageToggle>
            <LanguageToggle 
              active={language === 'en'}
              onClick={() => setLanguage('en')}
            >
              EN
            </LanguageToggle>
          </div>
        </ChatHeader>

        <ChatMessagesContainer className="chat-body">
          {messages.map((message, index) => (
            <ChatBubbleContainer key={message.id} role={message.role} style={{
              animation: `slideIn 0.3s ease-out ${index * 0.1}s both`,
            }}>
              <ChatBubble role={message.role}>
                <ChatMessage role={message.role}>
                  {message.content}
                </ChatMessage>
              </ChatBubble>
            </ChatBubbleContainer>
          ))}
          {isLoading && (
            <ChatBubbleContainer role="assistant" style={{
              animation: 'fadeIn 0.3s ease-in-out',
            }}>
              <ChatBubble role="assistant">
                <ChatMessage role="assistant">
                  {language === 'km' ? KHMER_RESPONSES.thinking : 'Thinking...'}
                </ChatMessage>
              </ChatBubble>
            </ChatBubbleContainer>
          )}
        </ChatMessagesContainer>

        <MessageInputContainer className="chat-footer">
          <MessageTextArea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={
              language === 'km' 
                ? 'សរសេរសាររបស់អ្នកនៅទីនេះ...' 
                : 'Type your message here...'
            }
            disabled={isLoading}
          />
          <SendButton 
            onClick={handleSendMessage}
            disabled={!inputValue.trim() || isLoading}
          >
            {language === 'km' ? 'ផ្ញើ' : 'Send'}
          </SendButton>
        </MessageInputContainer>
      </div>
    </div>
  );
}
