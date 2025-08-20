"""
AI Provider Service for Khmer AI Chatbot
Supports OpenAI and Google Gemini
"""

import os
import httpx
from typing import Dict, Any
import json
import logging

class LLMProvider:
    """Unified LLM provider for OpenAI and Gemini"""

    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        logging.info(f"=== LLMProvider DEBUG ===")
        logging.info(f"Provider: {self.provider}")
        logging.info(f"OpenAI key exists: {bool(self.openai_api_key)}")
        logging.info(f"OpenAI key prefix: {self.openai_api_key[:10] if self.openai_api_key else 'None'}...")
        logging.info(f"Gemini key exists: {bool(self.gemini_api_key)}")
        logging.info(f"=== END DEBUG ===")

    async def generate_response(self, message: str, language: str = "km", model: str = None) -> Dict[str, Any]:
        """Generate AI response using specified provider"""
        if self.provider == "openai":
            return await self._openai_generate(message, language, model)
        elif self.provider == "gemini":
            return await self._gemini_generate(message, language, model)
        else:
            logging.warning("Unknown provider requested; falling back to mock.")
            return await self._mock_generate(message, language)

    async def _openai_generate(self, message: str, language: str, model: str = None) -> Dict[str, Any]:
        """Generate response using OpenAI"""
        logging.info(f"=== OPENAI GENERATE DEBUG ===")
        logging.info(f"API Key exists: {bool(self.openai_api_key)}")
        logging.info(f"API Key value: {self.openai_api_key[:15] if self.openai_api_key else 'None'}...")
        
        if not self.openai_api_key:
            logging.warning("OPENAI_API_KEY is not set. Falling back to mock provider.")
            return await self._mock_generate(message, language)

        model = model or "gpt-3.5-turbo"
        system_prompt = """You are a helpful Khmer AI assistant..."""
        if language == "km":
            system_prompt = """អ្នកជាជំនួយការបច្ចេកវិទ្យាដ៏មានប្រយោជន៍..."""

        # Determine API endpoint based on key format
        api_url = "https://openrouter.ai/api/v1/chat/completions" if self.openai_api_key.startswith("sk-or-") else "https://api.openai.com/v1/chat/completions"
        
        async with httpx.AsyncClient(timeout=30) as client:
            try:
                headers = {
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json"
                }
                
                # Add required headers for OpenRouter
                if self.openai_api_key.startswith("sk-or-"):
                    headers["HTTP-Referer"] = "https://github.com/your-username/khmer-chatbot"
                    headers["X-Title"] = "Khmer AI Chatbot"
                
                response = await client.post(api_url, headers=headers,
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
                    logging.info("Successfully received response from OpenAI.")
                    return {
                        "content": data["choices"][0]["message"]["content"],
                        "model": model,
                        "tokens_used": data.get("usage", {}).get("total_tokens", 0)
                    }
                else:
                    err = response.text
                    logging.error(f"OpenAI API request failed with status {response.status_code}. Response: {err[:300]}")
                    return await self._mock_generate(message, language)
            except Exception as e:
                logging.error(f"An exception occurred while calling OpenAI API: {e}")
                return await self._mock_generate(message, language)

    async def _gemini_generate(self, message: str, language: str, model: str = None) -> Dict[str, Any]:
        """Generate response using Google Gemini"""
        if not self.gemini_api_key:
            logging.warning("GEMINI_API_KEY is not set. Falling back to mock provider.")
            return await self._mock_generate(message, language)

        model = model or "gemini-1.5-flash"
        system_instruction = """You are a helpful assistant..."""
        if language == "km":
            system_instruction = """អ្នកជាជំនួយការដ៏មានប្រយោជន៍..."""

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent",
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
                    logging.info("Successfully received response from Gemini.")
                    return {
                        "content": content,
                        "model": "gemini-pro",
                        "tokens_used": data.get("usageMetadata", {}).get("totalTokenCount", 0)
                    }
                else:
                    err = response.text
                    logging.error(f"Gemini API request failed with status {response.status_code}. Response: {err[:300]}")
                    return await self._mock_generate(message, language)
            except Exception as e:
                logging.error(f"An exception occurred while calling Gemini API: {e}")
                return await self._mock_generate(message, language)

    async def _mock_generate(self, message: str, language: str) -> Dict[str, Any]:
        """Generate contextual mock responses for testing"""
        message_lower = message.lower()
        content = "Default mock response."
        # ... (rest of the mock logic is omitted for brevity but remains unchanged)
        logging.info(f"Generated mock response: {content}")
        return {
            "content": content,
            "model": "mock-model",
            "tokens_used": len(message.split()) + len(content.split())
        }
