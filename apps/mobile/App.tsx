import React, { useState, useEffect } from 'react';
import { View, StyleSheet, SafeAreaView, StatusBar } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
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
  LanguageToggle 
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

const Stack = createNativeStackNavigator();

function ChatScreen() {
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

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="dark-content" backgroundColor="#f8fafc" />
      
      <ChatContainer style={styles.chatContainer}>
        <ChatHeader style={styles.chatHeader}>
          <ChatTitle style={styles.chatTitle}>
            {language === 'km' ? 'ជំនួយការ AI ខ្មែរ' : 'Khmer AI Assistant'}
          </ChatTitle>
          <View style={styles.languageToggleContainer}>
            <LanguageToggle 
              active={language === 'km'}
              onPress={() => setLanguage('km')}
              style={[styles.languageToggle, language === 'km' && styles.activeToggle]}
            >
              ខ្មែរ
            </LanguageToggle>
            <LanguageToggle 
              active={language === 'en'}
              onPress={() => setLanguage('en')}
              style={[styles.languageToggle, language === 'en' && styles.activeToggle]}
            >
              EN
            </LanguageToggle>
          </View>
        </ChatHeader>

        <ChatMessagesContainer style={styles.messagesContainer}>
          {messages.map((message) => (
            <ChatBubbleContainer key={message.id} role={message.role} style={styles.bubbleContainer}>
              <ChatBubble role={message.role} style={[
                styles.bubble,
                message.role === 'user' ? styles.userBubble : styles.assistantBubble
              ]}>
                <ChatMessage role={message.role} style={[
                  styles.message,
                  message.role === 'user' ? styles.userMessage : styles.assistantMessage
                ]}>
                  {message.content}
                </ChatMessage>
              </ChatBubble>
            </ChatBubbleContainer>
          ))}
          {isLoading && (
            <ChatBubbleContainer role="assistant" style={styles.bubbleContainer}>
              <ChatBubble role="assistant" style={[styles.bubble, styles.assistantBubble]}>
                <ChatMessage role="assistant" style={[styles.message, styles.assistantMessage]}>
                  {language === 'km' ? KHMER_RESPONSES.thinking : 'Thinking...'}
                </ChatMessage>
              </ChatBubble>
            </ChatBubbleContainer>
          )}
        </ChatMessagesContainer>

        <MessageInputContainer style={styles.inputContainer}>
          <MessageTextArea
            value={inputValue}
            onChangeText={setInputValue}
            placeholder={
              language === 'km' 
                ? 'សរសេរសាររបស់អ្នកនៅទីនេះ...' 
                : 'Type your message here...'
            }
            editable={!isLoading}
            style={styles.textInput}
            multiline
          />
          <SendButton 
            onPress={handleSendMessage}
            disabled={!inputValue.trim() || isLoading}
            style={[
              styles.sendButton,
              (!inputValue.trim() || isLoading) && styles.disabledButton
            ]}
          >
            {language === 'km' ? 'ផ្ញើ' : 'Send'}
          </SendButton>
        </MessageInputContainer>
      </ChatContainer>
    </SafeAreaView>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        <Stack.Screen name="Chat" component={ChatScreen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  chatContainer: {
    flex: 1,
    margin: 16,
    backgroundColor: '#ffffff',
    borderRadius: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 4,
  },
  chatHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
    backgroundColor: '#f8fafc',
  },
  chatTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
  },
  languageToggleContainer: {
    flexDirection: 'row',
    gap: 8,
  },
  languageToggle: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
    backgroundColor: '#f3f4f6',
    borderWidth: 1,
    borderColor: '#d1d5db',
  },
  activeToggle: {
    backgroundColor: '#3b82f6',
    borderColor: '#3b82f6',
  },
  messagesContainer: {
    flex: 1,
    padding: 12,
  },
  bubbleContainer: {
    marginVertical: 4,
  },
  bubble: {
    maxWidth: '80%',
    padding: 12,
    borderRadius: 16,
  },
  userBubble: {
    backgroundColor: '#3b82f6',
    alignSelf: 'flex-end',
    borderBottomRightRadius: 4,
  },
  assistantBubble: {
    backgroundColor: '#f3f4f6',
    alignSelf: 'flex-start',
    borderBottomLeftRadius: 4,
  },
  message: {
    fontSize: 16,
    lineHeight: 22,
  },
  userMessage: {
    color: '#ffffff',
  },
  assistantMessage: {
    color: '#111827',
  },
  inputContainer: {
    flexDirection: 'row',
    padding: 12,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
    alignItems: 'flex-end',
    gap: 8,
  },
  textInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#d1d5db',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 8,
    fontSize: 16,
    maxHeight: 100,
    backgroundColor: '#ffffff',
  },
  sendButton: {
    backgroundColor: '#3b82f6',
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  disabledButton: {
    backgroundColor: '#9ca3af',
  },
});
