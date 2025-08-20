#!/usr/bin/env python3
"""
Test actual API call to OpenRouter
"""

import os
import asyncio
import httpx
from dotenv import load_dotenv

# Load environment
load_dotenv()

async def test_openrouter_call():
    api_key = os.getenv("OPENAI_API_KEY")
    
    print("=== TESTING OPENROUTER API CALL ===")
    print(f"API Key: {api_key[:15]}..." if api_key else "NOT SET")
    
    if not api_key:
        print("ERROR: No API key found!")
        return
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/your-username/khmer-chatbot",
        "X-Title": "Khmer AI Chatbot"
    }
    
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello, say hi back to me"}
        ],
        "max_tokens": 50,
        "temperature": 0.7
    }
    
    print(f"\nMaking request to: https://openrouter.ai/api/v1/chat/completions")
    print(f"Headers: {dict(headers)}")
    print(f"Payload: {payload}")
    
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )
            
            print(f"\nResponse Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"SUCCESS! Response: {data}")
                content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                print(f"Content: {content}")
            else:
                error_text = response.text
                print(f"ERROR! Response: {error_text}")
                
        except Exception as e:
            print(f"EXCEPTION: {e}")

if __name__ == "__main__":
    asyncio.run(test_openrouter_call())