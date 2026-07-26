# Together AI Setup (Optional Free Backup)

## Why Together AI?
- ✅ Completely **FREE** (no billing needed)
- ✅ **No quota limits** 
- ✅ Auto-fallback when Gemini quota exceeded
- ✅ Works as backup for all features

## Get Your Free API Key (2 minutes)

### Step 1: Sign Up
1. Go to: **https://www.together.ai**
2. Click **Sign Up** (top right)
3. Create free account (email or GitHub)

### Step 2: Get API Key
1. Click **Settings** (left sidebar)
2. Go to **API Keys**
3. Click **Create API Key** (or copy existing)
4. Copy the key (looks like: `abc123...xyz789`)

### Step 3: Add to .env
Edit `.env` file and add:
```
TOGETHER_AI_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual key.

### Step 4: Done!
Restart Streamlit:
```bash
streamlit run app.py
```

## How It Works

### Normal Flow:
```
User Request 
    ↓
Try Gemini API
    ↓
Success? Return answer
    ↓
Quota exceeded? → Fallback to Together AI
    ↓
Together AI generates answer
    ↓
Show to user
```

### Benefits:
- Caching + Together AI = **unlimited free usage**
- Gemini for paid users (better quality)
- Together AI backup for free users (no limits)
- Best of both worlds!

## Test It

```python
# Test Together AI directly
from services.together_ai import get_together_ai_service

together = get_together_ai_service()
response = together.generate_response("What is AI?")
print(response)
```

## Troubleshooting

**"API key not found"**
→ Make sure you added `TOGETHER_AI_KEY` to `.env`

**"Empty response"**
→ Together AI API might be down temporarily

**Still hitting quota?**
→ Enable billing on Gemini (recommended for better performance)

---

**Status:** Together AI is **optional**. You can use just Gemini, or both for redundancy.
