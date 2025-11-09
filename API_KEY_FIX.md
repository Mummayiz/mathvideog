# How to Fix the "Failed to process image" Error

## Problem
The upload functionality works, but you get "Failed to process image. Please try again." This is because the **API key is invalid**.

## Root Cause
Your backend is using Google's Generative AI (Gemini), but the API key in `backend/.env` is:
```
EMERGENT_LLM_KEY=sk-emergent-06d51F0E7734a3f874
```

This key format (`sk-emergent-...`) is **not** a valid Google Gemini API key. It appears to be from a different service.

## Solution

### Step 1: Get a Google Gemini API Key
1. Go to: https://makersuite.google.com/app/apikey (or https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (it will start with "AIza...")

### Step 2: Update backend/.env
Open `backend/.env` and replace the key:

```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
GEMINI_API_KEY=AIzaSy...your_actual_key_here
```

### Step 3: Restart the Backend
Stop the current backend (Ctrl+C in its terminal) and restart:

```powershell
cd c:\Users\Lenovo\Documents\mathvideog
.\start-backend.ps1
```

### Step 4: Test the Upload
1. Go to http://localhost:3000
2. Upload an image with a math problem
3. Click "Solve This Problem"
4. You should now get a solution!

## Additional Notes

### FFmpeg Warning (Optional)
You may see a warning about FFmpeg not being installed. This only affects video generation. To install FFmpeg:

1. Download from: https://ffmpeg.org/download.html#build-windows
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to your PATH environment variable
4. Restart PowerShell

### MongoDB (Optional)
The app works without MongoDB (uses in-memory storage). If you want persistent storage, install MongoDB from: https://www.mongodb.com/try/download/community

## Quick Troubleshooting

### Backend won't start
```powershell
# Stop all Python processes
Get-Process python* | Stop-Process -Force

# Restart backend
cd c:\Users\Lenovo\Documents\mathvideog
.\start-backend.ps1
```

### Frontend shows connection errors
Check that both servers are running:
- Backend: http://localhost:8000/api/ (should return `{"status":"ok"}`)
- Frontend: http://localhost:3000 (should show the UI)

### Still getting errors
Check the backend logs for detailed error messages. Look for lines starting with:
- `ERROR:` - Critical errors
- `INFO:` - Status messages
- Lines containing "Gemini" - API-related issues
