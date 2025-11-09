# Quick Start Guide

## ⚡ Fast Setup (5 minutes)

### Step 1: Install FFmpeg
```powershell
# Windows (with Chocolatey)
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

### Step 2: Configure Backend
```powershell
cd backend

# Create .env file with:
@"
MONGO_URL=your_mongodb_url
DB_NAME=math_solver
EMERGENT_LLM_KEY=your_api_key
CORS_ORIGINS=http://localhost:3000
"@ | Out-File -FilePath .env -Encoding UTF8

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Frontend
```powershell
cd ../frontend

# Create .env file
@"
REACT_APP_BACKEND_URL=http://localhost:8000
"@ | Out-File -FilePath .env -Encoding UTF8

# Install dependencies
npm install
```

### Step 4: Run Application
```powershell
# From project root
.\start.ps1
```

This will open two PowerShell windows:
- Backend server (http://localhost:8000)
- Frontend server (http://localhost:3000)

### Step 5: Use the App

1. Open browser to http://localhost:3000
2. Upload an image with a math problem
3. View the solution immediately
4. Watch as the video generates (30-60 seconds)
5. Video plays automatically when ready!

## 🎯 What You Get

✅ Upload math problem images
✅ AI solves step-by-step
✅ Animated video generated with Manim
✅ Real-time video status updates
✅ Video player in browser
✅ Solution history
✅ PDF export

## 🔍 How It Works

```
User uploads image
    ↓
Backend extracts problem (mock)
    ↓
Gemini AI solves it
    ↓
Solution displayed immediately
    ↓
Video generation starts (background)
    ↓
Frontend polls status every 3 seconds
    ↓
Video ready → Auto-displays in player
```

## 🛠️ Manual Start (Alternative)

### Terminal 1 - Backend
```powershell
cd backend
uvicorn server:app --reload --port 8000
```

### Terminal 2 - Frontend
```powershell
cd frontend
npm start
```

## 📝 Environment Variables Required

**Backend (.env):**
- `MONGO_URL` - MongoDB connection string
- `DB_NAME` - Database name
- `EMERGENT_LLM_KEY` - Your Emergent API key
- `CORS_ORIGINS` - Frontend URL(s)

**Frontend (.env):**
- `REACT_APP_BACKEND_URL` - Backend server URL

## ⚠️ Common Issues

**"FFmpeg not found"**
- Install FFmpeg and add to system PATH
- Restart terminal after installation

**"Cannot connect to backend"**
- Check if backend is running on port 8000
- Verify CORS_ORIGINS includes your frontend URL

**"Video generation failed"**
- Ensure FFmpeg is installed
- Check backend logs for Manim errors
- Video generation takes 30-60 seconds

**"MongoDB connection error"**
- Verify MongoDB is running
- Check MONGO_URL in backend .env

## 🎬 Demo Flow

1. **HomePage**: Upload area + History button
2. **Upload**: Click or drag image
3. **Redirect**: Goes to SolutionPage
4. **Solution**: Shows problem + steps + answer
5. **Video Section**: 
   - "Generating..." with spinner
   - Polls every 3 seconds
   - Video player appears when ready
6. **Watch**: Full video with controls

## 📊 API Testing

Test backend directly:
```powershell
# Health check
curl http://localhost:8000/api/

# Get history
curl http://localhost:8000/api/history
```

## 🚀 Ready to Deploy?

See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for production deployment guide.

---

Need help? Check the full README.md or SETUP_INSTRUCTIONS.md
