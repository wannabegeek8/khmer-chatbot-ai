# Voice Features Setup Guide

This guide will help you set up the voice features for the Khmer AI Chatbot, including Speech-to-Text and Text-to-Speech functionality.

## Features Added

### ✅ ChatGPT-style Voice Interface
- **Voice Recording**: Click microphone to record voice messages
- **Real-time Transcription**: Google Speech-to-Text converts Khmer speech to text
- **Voice Responses**: AI responses can be played back as audio
- **Streaming Support**: Audio responses are generated and played automatically
- **Language Support**: Optimized for Khmer (km-KH) with English fallback

### 🎙️ Speech-to-Text (Google Cloud)
- **Provider**: Google Cloud Speech-to-Text API
- **Language**: Khmer (km-KH) - Highest accuracy for Khmer
- **Features**: Enhanced model, automatic punctuation, noise suppression
- **Audio Format**: WebM/Opus (browser compatible)

### 🔊 Text-to-Speech Options
- **Primary**: ElevenLabs (best quality, streaming support)
- **Alternative**: LOVO AI integration ready
- **Fallback**: Multiple Khmer TTS services supported

## Setup Instructions

### 1. Install Dependencies

```bash
# Backend dependencies
cd apps/backend
pip install -r requirements.txt
```

### 2. Configure Google Cloud Speech-to-Text

#### Option A: Service Account (Recommended)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Speech-to-Text API
4. Create a service account key (JSON format)
5. Download the JSON file and place it in your project
6. Set the environment variable:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account.json"
   ```

#### Option B: Application Default Credentials
```bash
# Install Google Cloud SDK
gcloud auth application-default login
```

### 3. Configure ElevenLabs Text-to-Speech

1. Sign up at [ElevenLabs](https://elevenlabs.io/)
2. Get your API key from the dashboard
3. Add to your environment:
   ```bash
   export ELEVENLABS_API_KEY="your_elevenlabs_api_key"
   ```

### 4. Environment Variables

Create `.env` file in `apps/backend/`:

```env
# Google Cloud Speech-to-Text
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
GOOGLE_CLOUD_PROJECT=your_project_id

# ElevenLabs Text-to-Speech
ELEVENLABS_API_KEY=your_elevenlabs_api_key

# AI Providers (existing)
OPENAI_API_KEY=your_openai_api_key
GEMINI_API_KEY=your_gemini_api_key

# Server
PORT=8001
DEBUG=true
```

### 5. Frontend Dependencies

```bash
# Frontend dependencies (already included)
cd apps/frontend
npm install
```

## Usage

### Voice Recording
1. Click the microphone button to start recording
2. Speak clearly in Khmer or English
3. Click stop (red button) to end recording
4. Click send (green button) to transcribe and send

### Voice Responses
1. Toggle "Voice Mode" in the header
2. When enabled, AI responses will be played as audio
3. Uses ElevenLabs for high-quality Khmer speech synthesis

### API Endpoints

#### Transcribe Audio
```bash
POST /api/v1/speech/transcribe
Content-Type: multipart/form-data

# Form data:
audio: [audio file]
language: "km" | "en"
```

#### Chat with Voice
```bash
POST /api/v1/chat/message
Content-Type: application/json

{
  "message": "Hello",
  "language": "km",
  "provider": "openai",
  "voice_mode": true
}
```

## Voice Quality Recommendations

### For Khmer Language:
1. **Best**: ElevenLabs with multilingual model
2. **Alternative**: LOVO AI (requires separate integration)
3. **Free Options**: Various online Khmer TTS services

### Audio Quality Tips:
- Use good microphone for recording
- Speak clearly and at normal pace
- Minimize background noise
- For best Khmer recognition, use short phrases

## Browser Compatibility

### Supported Browsers:
- ✅ Chrome/Chromium (recommended)
- ✅ Firefox
- ✅ Safari (iOS/macOS)
- ✅ Edge

### Required Permissions:
- Microphone access for voice recording
- Audio playback for TTS responses

## Troubleshooting

### Common Issues:

1. **Microphone not working**
   - Check browser permissions
   - Ensure HTTPS (required for microphone access)
   - Try different browser

2. **Speech transcription fails**
   - Verify Google Cloud credentials
   - Check API quotas and billing
   - Ensure clear speech

3. **TTS not working**
   - Check ElevenLabs API key
   - Verify internet connection
   - Check browser audio settings

4. **Audio playback issues**
   - Check browser audio permissions
   - Verify audio file format support
   - Clear browser cache

### Development Mode:
```bash
# Start backend with debug logging
cd apps/backend
python -m app.main

# Start frontend
cd apps/frontend
npm run dev
```

## Cost Considerations

### Google Speech-to-Text:
- First 60 minutes/month: Free
- After: $0.006 per 15 seconds

### ElevenLabs:
- Free tier: 10,000 characters/month
- Pro: $5/month for 30,000 characters

### Tips to Reduce Costs:
- Cache transcriptions
- Use shorter audio clips
- Implement audio compression
- Consider batch processing

## Production Deployment

### Security:
- Use HTTPS (required for microphone)
- Secure API keys with environment variables
- Implement rate limiting
- Add audio file validation

### Performance:
- Use CDN for audio files
- Implement audio streaming
- Add audio compression
- Cache frequent TTS responses

### Monitoring:
- Track API usage and costs
- Monitor transcription accuracy
- Log voice feature usage
- Set up alerts for failures

## Next Steps

1. **Test voice features** in development
2. **Configure API keys** for your services
3. **Deploy to staging** environment
4. **Monitor costs** and usage
5. **Collect user feedback** on voice quality

## Support

For issues with voice features:
1. Check logs in browser console and backend
2. Verify API credentials and quotas
3. Test with different browsers/devices
4. Report issues with audio samples and error logs