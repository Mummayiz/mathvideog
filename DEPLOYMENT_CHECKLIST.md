# Deployment Checklist

## ✅ Pre-Deployment Checklist

### System Requirements
- [ ] Python 3.8+ installed
- [ ] Node.js 16+ installed
- [ ] MongoDB running (local or cloud)
- [ ] FFmpeg installed and in PATH
- [ ] Git installed (optional, for version control)

### Backend Setup
- [ ] Navigate to `backend/` directory
- [ ] Create `.env` file with required variables:
  - [ ] `MONGO_URL` configured
  - [ ] `DB_NAME` set
  - [ ] `EMERGENT_LLM_KEY` added
  - [ ] `CORS_ORIGINS` configured
- [ ] Run `pip install -r requirements.txt`
- [ ] Test backend: `uvicorn server:app --reload --port 8000`
- [ ] Verify API at http://localhost:8000/api/

### Frontend Setup
- [ ] Navigate to `frontend/` directory
- [ ] Create `.env` file with:
  - [ ] `REACT_APP_BACKEND_URL=http://localhost:8000`
- [ ] Run `npm install`
- [ ] Test frontend: `npm start`
- [ ] Verify app at http://localhost:3000

### Integration Testing
- [ ] Both servers running
- [ ] Upload an image on frontend
- [ ] Verify solution displays
- [ ] Check video generation starts
- [ ] Wait for video to complete (~60 seconds)
- [ ] Verify video plays in browser
- [ ] Test history functionality
- [ ] Test PDF export

## 🔍 Verification Steps

### Backend Verification
```powershell
# Test health endpoint
curl http://localhost:8000/api/

# Should return: {"message": "AI Math Problem Solver API", "status": "running"}
```

### Frontend Verification
- [ ] Page loads without console errors
- [ ] Upload button is clickable
- [ ] History button shows count
- [ ] UI is responsive

### Video Generation Verification
```powershell
# After uploading an image, check:
cd backend/videos
dir

# Should see .mp4 files with problem IDs as names
```

## 🚀 Production Deployment (Optional)

### Backend (FastAPI)
- [ ] Set `reload=False` in production
- [ ] Use production WSGI server (e.g., Gunicorn)
- [ ] Configure proper CORS origins
- [ ] Set up HTTPS
- [ ] Configure MongoDB with authentication
- [ ] Set up monitoring/logging
- [ ] Configure video storage (cloud or CDN)

### Frontend (React)
- [ ] Build production version: `npm run build`
- [ ] Serve static files with Nginx or similar
- [ ] Update `REACT_APP_BACKEND_URL` to production URL
- [ ] Configure HTTPS
- [ ] Set up CDN for static assets
- [ ] Enable compression (gzip/brotli)

### Infrastructure
- [ ] Database backups configured
- [ ] Video file cleanup scheduled
- [ ] Error monitoring (Sentry, etc.)
- [ ] Performance monitoring
- [ ] Rate limiting on API endpoints
- [ ] Load balancing (if needed)

## ⚙️ Configuration Files

### Backend .env Template
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=math_solver
EMERGENT_LLM_KEY=your_api_key_here
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
```

### Frontend .env Template
```env
REACT_APP_BACKEND_URL=http://localhost:8000
```

## 🧪 Testing Commands

### Backend Tests
```powershell
# Run integration tests
python test_integration.py

# Test specific endpoint
curl -X POST http://localhost:8000/api/solve -F "file=@test_image.jpg"
```

### Frontend Tests
```powershell
# Run Jest tests (if configured)
npm test

# Build test
npm run build
```

## 📊 Monitoring

### What to Monitor
- [ ] API response times
- [ ] Video generation queue length
- [ ] Disk space (videos directory)
- [ ] MongoDB connection health
- [ ] Error rates
- [ ] User activity

### Cleanup Schedule
- [ ] Set up cron job to clean old videos
- [ ] Example: Delete videos older than 7 days

```python
# In video_generator.py
cleanup_old_videos(max_age_days=7)
```

## 🛠️ Troubleshooting

### Common Issues

**Backend won't start**
- Check Python version: `python --version`
- Verify all dependencies installed: `pip list`
- Check MongoDB connection
- Review error logs

**Frontend won't start**
- Check Node version: `node --version`
- Clear node_modules: `rm -rf node_modules && npm install`
- Check for port conflicts (3000)

**Video generation fails**
- Verify FFmpeg: `ffmpeg -version`
- Check disk space
- Review Manim logs in console
- Test Manim separately

**Videos not playing**
- Check video file exists in backend/videos/
- Verify CORS headers allow video streaming
- Check browser console for errors
- Test video URL directly in browser

## 📝 Post-Deployment

- [ ] Document any custom configurations
- [ ] Set up backup procedures
- [ ] Create monitoring dashboard
- [ ] Train users (if applicable)
- [ ] Set up support channels
- [ ] Plan for updates/maintenance

## 🔒 Security Checklist

- [ ] API keys not committed to git
- [ ] CORS properly configured
- [ ] Database has authentication
- [ ] File upload size limits set
- [ ] Input validation in place
- [ ] Rate limiting configured
- [ ] HTTPS enabled (production)
- [ ] MongoDB network security configured

## 📈 Performance Optimization

- [ ] Enable video file compression
- [ ] Use CDN for video delivery
- [ ] Implement video thumbnail generation
- [ ] Cache API responses where appropriate
- [ ] Optimize Manim rendering settings
- [ ] Monitor and limit concurrent video generations

## ✨ Success Criteria

Your deployment is successful when:
- ✅ Users can upload images
- ✅ Solutions appear within 2-3 seconds
- ✅ Videos generate within 60 seconds
- ✅ Videos play smoothly in browser
- ✅ No errors in console/logs
- ✅ History persists across sessions
- ✅ PDF export works correctly

---

**Ready to go live!** 🚀

For issues, check:
- [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
