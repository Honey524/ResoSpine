# Setup LLM for AI Chat

To enable real AI-powered responses (like ChatGPT), you need to add an LLM API key.

## Option 1: Groq (Recommended - FREE & FAST)

1. **Sign up**: Go to https://console.groq.com/
2. **Get API Key**: 
   - Create account (free)
   - Go to API Keys section
   - Create new API key
   - Copy the key

3. **Add to .env file**:
   ```bash
   echo "GROQ_API_KEY=your_groq_api_key_here" >> .env
   ```

## Option 2: OpenAI (Paid)

1. **Sign up**: Go to https://platform.openai.com/
2. **Get API Key**:
   - Create account
   - Add payment method
   - Go to API Keys
   - Create new secret key
   - Copy the key

3. **Add to .env file**:
   ```bash
   echo "OPENAI_API_KEY=your_openai_api_key_here" >> .env
   ```

## Quick Setup (Groq - Recommended)

```bash
# Get your free Groq API key from https://console.groq.com/
nano .env
# Add this line:
# GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx

# Restart backend
pkill -f app_complete.py
python backend/app_complete.py
```

## Features Once Enabled

✅ Real-time AI responses with internet knowledge
✅ Understands complex medical questions
✅ Provides detailed spine health information
✅ Personalized treatment recommendations
✅ Natural conversation flow

## Models Used

- **Groq**: Llama 3.1 8B (Fast, Free, 8000 tokens/min)
- **OpenAI**: GPT-3.5 Turbo (Paid, $0.50/1M tokens)

The system will automatically use Groq if available, fallback to OpenAI, or use basic responses if no API key is configured.
