# Get a Fresh Together AI Key

## Steps (2 minutes):

1. **Go to:** https://api.together.ai/settings/api-keys

2. **Copy your API Key** from there
   - It should look like: `xxxxxxxxxxxxxxxxxxxxx` (long string)
   - NOT like: `key_xxxxx`

3. **Add to .env:**
   ```
   TOGETHER_AI_KEY=your_long_key_here
   ```

4. **Verify it works:**
   ```bash
   python -c "from services.together_ai import get_together_ai_service; together = get_together_ai_service(); print('OK')"
   ```

## Troubleshooting

**"Invalid API key"**
- Copy the FULL key from api.together.ai
- Make sure no spaces before/after
- Make sure you're logged in to Together AI

**Can't find API keys page?**
- Visit: https://api.together.ai/settings/api-keys directly

---

Once you have the correct key, update `.env` and restart Streamlit!
