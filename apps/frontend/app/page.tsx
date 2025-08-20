'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Globe, Zap, Mic, MicOff } from 'lucide-react'
import axios from 'axios'
import { useVoiceRecording } from './hooks/useVoiceRecording'

interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: Date
  provider?: string
  model?: string
  tokens_used?: number
  response_time_ms?: number
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [language, setLanguage] = useState<'km' | 'en'>('km')
  const [provider, setProvider] = useState<'openai' | 'gemini' | 'mock'>('mock')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  
  const voiceRecording = useVoiceRecording()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async (messageText?: string) => {
    const textToSend = messageText || inputMessage
    if (!textToSend.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      content: textToSend,
      role: 'user',
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsLoading(true)

    try {
      const response = await axios.post('/api/v1/chat/message', {
        message: textToSend,
        language: language,
        provider: provider
      })

      const assistantMessage: Message = {
        id: response.data.id,
        content: response.data.content,
        role: 'assistant',
        timestamp: new Date(),
        provider: response.data.provider,
        model: response.data.model,
        tokens_used: response.data.tokens_used,
        response_time_ms: response.data.response_time_ms
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage: Message = {
        id: Date.now().toString(),
        content: language === 'km' 
          ? 'សុំទោស! មានបញ្ហាបច្ចេកទេស។ សូមព្យាយាមម្តងទៀត។'
          : 'Sorry! There was a technical issue. Please try again.',
        role: 'assistant',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const sendVoiceMessage = async () => {
    if (!voiceRecording.audioBlob) return

    setIsLoading(true)
    try {
      // Convert audio to text using Google Speech-to-Text
      const formData = new FormData()
      formData.append('audio', voiceRecording.audioBlob, 'audio.webm')
      formData.append('language', language)

      const transcriptionResponse = await axios.post('/api/v1/speech/transcribe', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const transcribedText = transcriptionResponse.data.text
      
      // Clear the recording
      voiceRecording.clearRecording()
      
      // Send the transcribed text as a regular message
      await sendMessage(transcribedText)
    } catch (error) {
      console.error('Error processing voice message:', error)
      const errorMessage: Message = {
        id: Date.now().toString(),
        content: language === 'km' 
          ? 'សុំទោស! មិនអាចដំណើរការសំឡេងបាន។ សូមព្យាយាមម្តងទៀត។'
          : 'Sorry! Could not process voice message. Please try again.',
        role: 'assistant',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleVoiceRecording = async () => {
    if (voiceRecording.isRecording) {
      voiceRecording.stopRecording()
    } else {
      try {
        await voiceRecording.startRecording()
      } catch (error) {
        console.error('Error starting voice recording:', error)
        alert(language === 'km' 
          ? 'មិនអាចចាប់ផ្តើមថតសំឡេងបាន។ សូមពិនិត្យមីក្រូហ្វូន។'
          : 'Could not start voice recording. Please check microphone permissions.'
        )
      }
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const clearChat = () => {
    setMessages([])
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
                <Bot className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">
                  {language === 'km' ? 'ជំនួយការ AI ខ្មែរ' : 'Khmer AI Chatbot'}
                </h1>
                <p className="text-sm text-gray-500">
                  {language === 'km' ? 'ជួយអ្នកគ្រប់ពេលវេលា' : 'Your AI assistant'}
                </p>
              </div>
            </div>
            
            {/* Controls */}
            <div className="flex items-center gap-4">
              <select 
                value={language} 
                onChange={(e) => setLanguage(e.target.value as 'km' | 'en')}
                className="px-3 py-1 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="km">🇰🇭 ខ្មែរ</option>
                <option value="en">🇺🇸 English</option>
              </select>
              
              <select 
                value={provider} 
                onChange={(e) => setProvider(e.target.value as 'openai' | 'gemini' | 'mock')}
                className="px-3 py-1 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="mock">🎭 Demo</option>
                <option value="openai">🤖 OpenAI</option>
                <option value="gemini">✨ Gemini</option>
              </select>

              
              <button
                onClick={clearChat}
                className="px-3 py-1 text-sm text-gray-600 hover:text-gray-800 border rounded-lg hover:bg-gray-50"
              >
                {language === 'km' ? 'សម្អាត' : 'Clear'}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Chat Container */}
      <div className="max-w-4xl mx-auto px-4 py-6">
        <div className="bg-white rounded-xl shadow-lg chat-container flex flex-col">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.length === 0 && (
              <div className="text-center py-12">
                <Bot className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  {language === 'km' ? 'សួស្តី! ខ្ញុំជាជំនួយការ AI' : 'Hello! I\'m your AI assistant'}
                </h3>
                <p className="text-gray-500 max-w-md mx-auto">
                  {language === 'km' 
                    ? 'សូមសួរសំណួរអ្វីមួយ ឬចាប់ផ្តើមការសន្ទនា។ ខ្ញុំអាចជួយអ្នកជាភាសាខ្មែរ និងអង់គ្លេស។'
                    : 'Ask me anything or start a conversation. I can help you in both Khmer and English.'
                  }
                </p>
              </div>
            )}
            
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`message-bubble flex items-start gap-3 ${
                  message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
                }`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                    message.role === 'user' 
                      ? 'bg-blue-500 text-white' 
                      : 'bg-gray-200 text-gray-600'
                  }`}>
                    {message.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                  </div>
                  
                  <div className={`px-4 py-3 rounded-2xl ${
                    message.role === 'user'
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}>
                    <p className={`${language === 'km' ? 'khmer-text' : ''} leading-relaxed`}>
                      {message.content}
                    </p>
                    
                    {message.role === 'assistant' && message.provider && (
                      <div className="mt-2 pt-2 border-t border-gray-200 text-xs text-gray-500 flex items-center gap-2">
                        <span className="flex items-center gap-1">
                          <Zap className="w-3 h-3" />
                          {message.provider} • {message.model}
                        </span>
                        {message.response_time_ms && (
                          <span>{message.response_time_ms}ms</span>
                        )}
                        {message.tokens_used && (
                          <span>{message.tokens_used} tokens</span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
            
            {isLoading && (
              <div className="flex justify-start">
                <div className="message-bubble flex items-start gap-3">
                  <div className="w-8 h-8 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center flex-shrink-0">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="px-4 py-3 rounded-2xl bg-gray-100">
                    <div className="typing-indicator">
                      <div className="typing-dot"></div>
                      <div className="typing-dot"></div>
                      <div className="typing-dot"></div>
                    </div>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="border-t p-4">
            {/* Voice recording status */}
            {voiceRecording.isRecording && (
              <div className="mb-3 flex items-center gap-2 text-red-500 text-sm">
                <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
                {language === 'km' ? 'កំពុងថតសំឡេង...' : 'Recording...'}
              </div>
            )}
            
            {/* Audio ready for send */}
            {voiceRecording.audioBlob && !voiceRecording.isRecording && (
              <div className="mb-3 flex items-center gap-2 text-green-500 text-sm">
                <Mic className="w-4 h-4" />
                {language === 'km' ? 'សំឡេងត្រៀមសម្រាប់ផ្ញើ' : 'Audio ready to send'}
                <button
                  onClick={voiceRecording.clearRecording}
                  className="text-red-500 hover:text-red-700 ml-2"
                >
                  ✕
                </button>
              </div>
            )}

            <div className="flex gap-3">
              <div className="flex-1 relative">
                <textarea
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder={language === 'km' ? 'វាយសារ...' : 'Type a message...'}
                  className={`w-full px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none ${
                    language === 'km' ? 'khmer-text' : ''
                  }`}
                  rows={1}
                  disabled={isLoading || voiceRecording.isRecording}
                />
              </div>

              {/* Voice Recording Button */}
              {voiceRecording.isSupported && (
                <button
                  onClick={voiceRecording.audioBlob ? sendVoiceMessage : handleVoiceRecording}
                  disabled={isLoading}
                  className={`px-4 py-3 rounded-xl flex items-center gap-2 transition-colors ${
                    voiceRecording.isRecording
                      ? 'bg-red-500 text-white hover:bg-red-600'
                      : voiceRecording.audioBlob
                      ? 'bg-green-500 text-white hover:bg-green-600'
                      : 'bg-gray-500 text-white hover:bg-gray-600'
                  } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  {voiceRecording.isRecording ? (
                    <MicOff className="w-4 h-4" />
                  ) : voiceRecording.audioBlob ? (
                    <Send className="w-4 h-4" />
                  ) : (
                    <Mic className="w-4 h-4" />
                  )}
                </button>
              )}

              <button
                onClick={() => sendMessage()}
                disabled={!inputMessage.trim() || isLoading || voiceRecording.isRecording}
                className="px-6 py-3 bg-blue-500 text-white rounded-xl hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
              >
                <Send className="w-4 h-4" />
                {language === 'km' ? 'ផ្ញើ' : 'Send'}
              </button>
            </div>

            {/* Voice controls info */}
            {voiceRecording.isSupported && (
              <div className="mt-2 text-xs text-gray-500 text-center">
                {language === 'km' 
                  ? 'ចុចម៉ាក្រូហ្វូនដើម្បីថតសំឡេង' 
                  : 'Click microphone to record voice message'
                }
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
