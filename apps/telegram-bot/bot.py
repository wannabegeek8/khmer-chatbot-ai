"""
Telegram Bot Adapter for Khmer AI Chatbot
Handles webhook processing, signature verification, and message relay
"""

import asyncio
import logging
import os
import hashlib
import hmac
from typing import Dict, Any
import aiohttp
from aiohttp import web
import json

from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TelegramBot:
    """Telegram bot handler"""
    
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.webhook_secret = os.getenv("TELEGRAM_WEBHOOK_SECRET")
        self.backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        self.bot = Bot(self.token)
    
    def verify_webhook_signature(self, body: bytes, signature: str) -> bool:
        """Verify webhook signature from Telegram"""
        if not signature:
            return False
        
        secret_hash = hmac.new(
            self.webhook_secret.encode(),
            body,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={secret_hash}", signature)
    
    def detect_khmer_text(self, text: str) -> bool:
        """Detect if text contains Khmer characters"""
        khmer_range = range(0x1780, 0x17FF + 1)  # Khmer Unicode range
        return any(ord(char) in khmer_range for char in text)
    
    async def relay_to_backend(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Relay message to backend API"""
        async with aiohttp.ClientSession() as session:
            headers = {
                "Content-Type": "application/json",
                "X-Telegram-User-ID": str(message_data.get("user_id", "")),
                "X-Source": "telegram"
            }
            
            payload = {
                "message": message_data.get("text", ""),
                "language": "km" if self.detect_khmer_text(message_data.get("text", "")) else "en",
                "provider": "openai",
                "session_id": message_data.get("session_id")
            }
            
            async with session.post(
                f"{self.backend_url}/api/v1/chat/message",
                headers=headers,
                json=payload
            ) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise Exception(f"Backend error: {response.status} - {error_text}")
    
    async def handle_message(self, update: Update, context) -> None:
        """Handle incoming messages"""
        try:
            user = update.effective_user
            message = update.effective_message
            
            logger.info(f"Received message from {user.full_name} (@{user.username}): {message.text}")
            
            # Prepare message data
            message_data = {
                "user_id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "text": message.text,
                "chat_id": message.chat_id,
                "message_id": message.message_id
            }
            
            # Send typing indicator
            await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")
            
            # Relay to backend
            response = await self.relay_to_backend(message_data)
            
            # Send response back to user
            await message.reply_text(
                response.get("content", "Sorry, I couldn't process your request."),
                parse_mode=ParseMode.MARKDOWN
            )
            
        except Exception as e:
            logger.error(f"Error handling message: {str(e)}")
            await update.effective_message.reply_text(
                "សូមអភ័យទោស! មានបញ្ហាបន្តិចបន្តួច។ សូមព្យាយាមម្តងទៀត។\n"
                "Sorry! There was a small issue. Please try again."
            )
    
    async def start_command(self, update: Update, context) -> None:
        """Handle /start command"""
        welcome_message = """
សួស្តី! ខ្ញុំជាមនុស្សយន្ត AI ដែលអាចនិយាយភាសាខ្មែរ។

Hello! I'm an AI assistant that can speak Khmer and English.

អ្នកអាចសួរខ្ញុំអ្វីក៏បាន។ ខ្ញុំនឹងព្យាយាមជួយអ្នកឱ្យបានល្អបំផុត។

You can ask me anything. I'll do my best to help you.

ប្រើ /help សម្រាប់មើលព័ត៌មានបន្ថែម។
Use /help for more information.
        """
        await update.effective_message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context) -> None:
        """Handle /help command"""
        help_message = """
របៀបប្រើប្រាស់ / How to use:

1. គ្រាន់តែផ្ញើសារសួរខ្ញុំអ្វីក៏បាន
   Just send me a message with your question

2. ខ្ញុំអាចឆ្លើយជាភាសាខ្មែរឬអង់គ្លេស
   I can respond in Khmer or English

3. ខ្ញុំអាចជួយអ្នកក្នុង:
   I can help you with:
   - សំណួរទូទៅ / General questions
   - ការបកប្រែ / Translation
   - ព័ត៌មាន / Information
   - ការសរសេរ / Writing assistance

គាំទ្រ / Support: @khmer_chatbot_support
        """
        await update.effective_message.reply_text(help_message)
    
    async def handle_webhook(self, request) -> web.Response:
        """Handle webhook requests"""
        try:
            # Get request signature
            signature = request.headers.get('X-Telegram-Bot-Api-Secret-Token')
            
            # Read request body
            body = await request.read()
            
            # Verify signature
            if not self.verify_webhook_signature(body, signature):
                return web.Response(status=401, text="Unauthorized")
            
            # Parse update
            update_data = json.loads(body)
            update = Update.de_json(update_data, self.bot)
            
            # Process update
            application = Application.builder().token(self.token).build()
            
            # Add handlers
            application.add_handler(CommandHandler("start", self.start_command))
            application.add_handler(CommandHandler("help", self.help_command))
            application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
            
            # Process update
            await application.initialize()
            await application.process_update(update)
            
            return web.Response(status=200, text="OK")
            
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}")
            return web.Response(status=500, text="Internal Server Error")
    
    def run_webhook(self):
        """Run webhook server"""
        app = web.Application()
        app.router.add_post('/webhook', self.handle_webhook)
        
        port = int(os.getenv("PORT", 8080))
        web.run_app(app, port=port)
    
    async def set_webhook(self, webhook_url: str):
        """Set webhook URL"""
        try:
            await self.bot.set_webhook(
                url=webhook_url,
                secret_token=self.webhook_secret
            )
            logger.info(f"Webhook set to: {webhook_url}")
        except Exception as e:
            logger.error(f"Failed to set webhook: {str(e)}")

if __name__ == "__main__":
    bot = TelegramBot()
    bot.run_webhook()
