"""
AI Provider Service for Khmer AI Chatbot
Supports OpenAI and Google Gemini
"""

import os
import httpx
from typing import Dict, Any
import json

class LLMProvider:
    """Unified LLM provider for OpenAI and Gemini"""
    
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        
    async def generate_response(self, message: str, language: str = "km", model: str = None) -> Dict[str, Any]:
        """Generate AI response using specified provider"""
        
        if self.provider == "openai":
            return await self._openai_generate(message, language, model)
        elif self.provider == "gemini":
            return await self._gemini_generate(message, language, model)
        else:
            # Fallback to mock responses
            return await self._mock_generate(message, language)
    
    async def _openai_generate(self, message: str, language: str, model: str = None) -> Dict[str, Any]:
        """Generate response using OpenAI"""
        if not self.openai_api_key:
            return await self._mock_generate(message, language)
            
        model = model or "gpt-3.5-turbo"
        
        # Khmer system prompt
        system_prompt = """You are a helpful Khmer AI assistant. Always respond in the same language as the user's message. If the user writes in Khmer, respond in Khmer. If they write in English, respond in English. Be concise and helpful."""
        
        if language == "km":
            system_prompt = """អ្នកជាជំនួយការបច្ចេកវិទ្យាដ៏មានប្រយោជន៍។ សូមឆ្លើយតបជាភាសាខ្មែរជានិច្ច។ ត្រូវខ្លីនិងមានប្រយោជន៍។"""
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "max_tokens": 150,
                    "temperature": 0.7
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "content": data["choices"][0]["message"]["content"],
                    "model": model,
                    "tokens_used": data["usage"]["total_tokens"]
                }
            else:
                return await self._mock_generate(message, language)
    
    async def _gemini_generate(self, message: str, language: str, model: str = None) -> Dict[str, Any]:
        """Generate response using Google Gemini"""
        if not self.gemini_api_key:
            return await self._mock_generate(message, language)
            
        model = model or "gemini-pro"
        
        # Khmer system instruction
        system_instruction = """You are a helpful assistant. Always respond in the same language as the user's message."""
        if language == "km":
            system_instruction = """អ្នកជាជំនួយការដ៏មានប្រយោជន៍។ សូមឆ្លើយតបជាភាសាខ្មែរជានិច្ច។"""
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
                headers={
                    "x-goog-api-key": self.gemini_api_key,
                    "Content-Type": "application/json"
                },
                json={
                    "contents": [{"parts": [{"text": message}]}],
                    "generationConfig": {
                        "temperature": 0.7,
                        "maxOutputTokens": 150
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["candidates"][0]["content"]["parts"][0]["text"]
                return {
                    "content": content,
                    "model": "gemini-pro",
                    "tokens_used": data.get("usageMetadata", {}).get("totalTokenCount", 0)
                }
            else:
                return await self._mock_generate(message, language)
    
    async def _mock_generate(self, message: str, language: str) -> Dict[str, Any]:
        """Generate mock responses for testing"""
        
        khmer_responses = [
            "ខ្ញុំយល់អ្នកហើយ។ តើអ្នកចង់ដឹងអ្វីបន្ថែម?",
            "សូមអរគុណសំរាប់សំនួររបស់អ្នក។ ខ្ញុំនឹងជួយអ្នក។",
            "ខ្ញុំអាចជួយអ្នកបានយ៉ាងដូចម្តេច?",
            "ខ្ញុំយល់ថាអ្នកកំពុងសួរអំពី...",
            "ខ្ញុំអាចផ្តល់ព័ត៌មានបន្ថែមអំពីប្រធានបទនេះ។"
        ]
        
        english_responses = [
            "I understand you. What would you like to know more about?",
            "Thank you for your question. I'll help you.",
            "How can I assist you?",
            "I understand you're asking about...",
            "I can provide more information about this topic."
        ]
        
        import random
        
        if language == "km":
            content = random.choice(khmer_responses)
        else:
            content = random.choice(english_responses)
        
        return {
            "content": content,
            "model": "mock-model",
            "tokens_used": len(message.split()) + len(content.split())
        }
