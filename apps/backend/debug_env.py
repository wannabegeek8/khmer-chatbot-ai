#!/usr/bin/env python3
"""
Debug script to check environment loading
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

print("=== ENVIRONMENT DEBUG SCRIPT ===")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")
print(f"Script location: {__file__}")
print(f"Script directory: {os.path.dirname(__file__)}")

# Test different .env file paths
possible_env_paths = [
    os.path.join(os.path.dirname(__file__), ".env"),  # Same directory as script
    os.path.join(os.path.dirname(__file__), "..", ".env"),  # Parent directory
    os.path.join(os.getcwd(), ".env"),  # Current working directory
    os.path.join(os.getcwd(), "apps", "backend", ".env"),  # From project root
]

print("\n=== CHECKING .ENV FILE PATHS ===")
for i, path in enumerate(possible_env_paths):
    abs_path = os.path.abspath(path)
    exists = os.path.exists(abs_path)
    print(f"{i+1}. {abs_path}")
    print(f"   Exists: {exists}")
    if exists:
        print(f"   Size: {os.path.getsize(abs_path)} bytes")
        # Try to load this .env file
        result = load_dotenv(abs_path)
        print(f"   Load result: {result}")
        break

print("\n=== ENVIRONMENT VARIABLES ===")
openai_key = os.getenv("OPENAI_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")
debug = os.getenv("DEBUG")
port = os.getenv("PORT")

print(f"OPENAI_API_KEY: {'SET' if openai_key else 'NOT SET'}")
if openai_key:
    print(f"  Value: {openai_key[:15]}...")
    print(f"  Is OpenRouter: {openai_key.startswith('sk-or-')}")

print(f"GEMINI_API_KEY: {'SET' if gemini_key else 'NOT SET'}")
if gemini_key:
    print(f"  Value: {gemini_key[:15]}...")

print(f"DEBUG: {debug}")
print(f"PORT: {port}")

print("\n=== TESTING LLM PROVIDER ===")
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))
try:
    from services.llm_provider import LLMProvider
    provider = LLMProvider("openai")
    print("LLMProvider created successfully")
    print(f"Provider has OpenAI key: {bool(provider.openai_api_key)}")
    if provider.openai_api_key:
        print(f"Provider OpenAI key: {provider.openai_api_key[:15]}...")
except Exception as e:
    print(f"Error creating LLMProvider: {e}")

print("=== END DEBUG ===")