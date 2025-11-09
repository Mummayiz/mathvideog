# Setup and Run Instructions

## Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- MongoDB instance running
- FFmpeg installed (required by Manim)

## Backend Setup

1. Install Python dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Create a `.env` file in the `backend` directory with:
```
MONGO_URL=your_mongodb_url
DB_NAME=math_solver
EMERGENT_LLM_KEY=your_emergent_api_key
CORS_ORIGINS=http://localhost:3000
```

3. Install FFmpeg (required for Manim):
   - **Windows**: Download from https://ffmpeg.org/download.html or use `choco install ffmpeg`
   - **Mac**: `brew install ffmpeg`
   - **Linux**: `sudo apt-get install ffmpeg`

4. Start the backend server:
```bash
uvicorn server:app --reload --port 8000
```

## Frontend Setup

1. Install Node dependencies:
```bash
cd frontend
npm install
```

2. Create a `.env` file in the `frontend` directory with:
```
REACT_APP_BACKEND_URL=http://localhost:8000
```

3. Start the frontend development server:
```bash
npm start
```

## Testing the Integration

1. Open your browser to `http://localhost:3000`

2. Upload an image with a math problem:
   - Click the upload area
   - Select an image file (or take a photo)
   - The backend will extract the problem (currently using mock extraction)

3. View the solution:
   - After upload, you'll be redirected to the solution page
   - You'll see:
     - The extracted problem text
     - Step-by-step solution
     - Final answer
     - Video generation status

4. Video generation:
   - The video starts generating automatically in the background
   - Status shows "Generating video..." with a spinner
   - When complete (30-60 seconds), the video player appears automatically
   - You can play, pause, and control the generated video

5. History:
   - Click the "History" button to see all past problems
   - Click any history item to view its solution and video

## Features Implemented

✅ Frontend-Backend Integration
- Image upload from frontend to backend
- Real-time solution display
- Automatic video generation

✅ Math Problem Solving
- Mock OCR extraction (returns random math problems)
- AI-powered solution using Gemini
- Step-by-step explanations

✅ Video Generation with Manim
- Automatic video creation after solving
- Animated step-by-step demonstrations
- Background processing (non-blocking)
- Video status polling in frontend

✅ Video Serving
- Video file storage in backend/videos/
- Video streaming endpoint
- Responsive video player in frontend

## API Endpoints

- `POST /api/solve` - Upload image and get solution + start video generation
- `GET /api/solution/{problem_id}` - Get solution details
- `GET /api/video/{problem_id}` - Stream the generated video
- `GET /api/video-status/{problem_id}` - Check video generation status
- `GET /api/history` - Get all solved problems
- `DELETE /api/history/{problem_id}` - Delete a problem

## Troubleshooting

### Video generation fails
- Ensure FFmpeg is installed and in PATH
- Check backend logs for Manim errors
- Video generation takes 30-60 seconds per problem

### Backend connection error
- Verify MongoDB is running
- Check CORS_ORIGINS in backend .env
- Ensure backend is running on port 8000

### Frontend not displaying video
- Check browser console for errors
- Verify REACT_APP_BACKEND_URL in frontend .env
- Ensure video status is "ready" in the API response
