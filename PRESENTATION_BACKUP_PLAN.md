# Presentation Backup Plan

## Emergency API Key Setup

### Current Setup
- **Primary API Key:** `AIzaSyBLChJgAuB6gyVUKzd9O8bY512W04o2NQE`
- **Location:** `backend/.env`
- **Automatic Fallback:** ✅ Enabled

### Before Your Presentation

#### Option 1: Get a Backup Gemini API Key (Recommended)
1. Visit: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the new key
4. Add to `backend/.env`:
   ```
   GEMINI_API_KEY_BACKUP=YOUR_NEW_KEY_HERE
   ```

#### Option 2: Use Your Primary Key as Both
If you can't create a new key, just duplicate your primary key:
```
GEMINI_API_KEY_BACKUP=AIzaSyBLChJgAuB6gyVUKzd9O8bY512W04o2NQE
```

### How the Fallback Works

1. **Primary API Call Fails** → System automatically tries backup key
2. **Seamless Retry** → No manual intervention needed
3. **Logs Show Fallback** → You'll see "Using BACKUP API key" in logs

### Quick Test Before Presentation

```powershell
# Restart backend to load new .env
cd d:\MathVideoGenerator-\backend
python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload
```

### Troubleshooting During Presentation

**If API fails:**
1. Check API quota: https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com/quotas
2. Verify both keys are active
3. Check terminal logs for "Using BACKUP API key" message

**API Quota Limits:**
- Free tier: 15 requests per minute
- If exceeded: Wait 1 minute or use backup key

### Demo Data (If All APIs Fail)

**Sample Problems to Show:**
1. `2x² - 3x + 5 = 0` (Quadratic equation)
2. `3x + 7 = 19` (Linear equation)
3. `8 + (8÷4) × 8` (Arithmetic with order of operations)

**Presentation Tips:**
- ✅ Test full workflow 30 minutes before
- ✅ Keep 2-3 pre-solved problems in browser tabs
- ✅ Have sample images ready on desktop
- ✅ Open browser dev tools (F12) to show API responses
- ✅ Monitor backend terminal for real-time logs

### Emergency Contacts
- **Gemini API Status:** https://status.cloud.google.com/
- **API Console:** https://console.cloud.google.com/

### Pre-Presentation Checklist
- [ ] Backend server running on port 8000
- [ ] Frontend running on port 3000
- [ ] Backup API key added to .env
- [ ] Tested image upload + video generation
- [ ] Verified audio-video sync
- [ ] Sample problems ready

---

**Good luck with your presentation! 🚀**
