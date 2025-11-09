# AI Math Problem Solver with Video Generation

A full-stack application that extracts math problems from images, solves them step-by-step using AI, and generates animated video tutorials using Manim.

## 🎯 Features

- **Image Upload**: Upload photos or screenshots of math problems
- **AI-Powered Solving**: Uses Gemini AI to solve problems step-by-step
- **Video Generation**: Automatically creates animated solution videos with Manim
- **Real-Time Updates**: Frontend polls for video status and displays when ready
- **Solution History**: Track and review all previously solved problems
- **PDF Export**: Download solutions as PDF documents
- **Responsive UI**: Beautiful, modern interface built with React and Tailwind CSS

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI** server with async support
- **MongoDB** for data persistence
- **Gemini AI** for problem solving
- **Manim** for video generation
- Background task processing for video generation

### Frontend (React)
- **React** with React Router
- **Tailwind CSS** + **shadcn/ui** components
- **Axios** for API communication
- Real-time status polling for video updates

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB (local or cloud instance)
- FFmpeg (required for Manim video generation)
- Emergent API key (for Gemini access)

## 🚀 Quick Start

### 1. Install FFmpeg

**Windows:**
```powershell
choco install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

### 2. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Create .env file
# Add the following variables:
# MONGO_URL=your_mongodb_connection_string
# DB_NAME=math_solver
# EMERGENT_LLM_KEY=your_emergent_api_key
# CORS_ORIGINS=http://localhost:3000

# Start the server
uvicorn server:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
# Add: REACT_APP_BACKEND_URL=http://localhost:8000

# Start the development server
npm start
```

### 4. Open Application

Navigate to `http://localhost:3000` in your browser.

## 🎬 Using the Application

1. **Upload Image**: Click the upload area and select/capture an image with a math problem
2. **View Solution**: After upload, you'll see the extracted problem and step-by-step solution
3. **Watch Video**: The video generates automatically (30-60 seconds). It appears when ready with a video player
4. **Export PDF**: Download the solution as a PDF document
5. **View History**: Access all previous problems from the History drawer

## 📁 Project Structure

```
mathvideog/
├── backend/
│   ├── server.py              # FastAPI server with all endpoints
│   ├── video_generator.py     # Manim video generation logic
│   ├── requirements.txt       # Python dependencies
│   ├── videos/               # Generated video files (created automatically)
│   └── .env                  # Environment variables
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   │   ├── HomePage.jsx     # Upload and history
│   │   │   └── SolutionPage.jsx # Solution and video display
│   │   ├── utils/           # Utilities (PDF generation, etc.)
│   │   └── App.js           # Main app component
│   ├── package.json         # Node dependencies
│   └── .env                # Frontend environment variables
├── SETUP_INSTRUCTIONS.md    # Detailed setup guide
├── start.ps1               # Windows startup script
└── test_integration.py     # Backend integration tests
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/solve` | Upload image, extract problem, solve, and start video generation |
| GET | `/api/solution/{problem_id}` | Get solution details with video status |
| GET | `/api/video/{problem_id}` | Stream the generated video file |
| GET | `/api/video-status/{problem_id}` | Check video generation status |
| GET | `/api/history` | Get all solved problems |
| DELETE | `/api/history/{problem_id}` | Delete a problem from history |

## 🎥 Video Generation Flow

1. User uploads image → Backend extracts problem → AI solves it
2. Solution saved to MongoDB with `video_status: "generating"`
3. Background task starts Manim video generation
4. Frontend polls `/api/video-status/{id}` every 3 seconds
5. When `video_status: "ready"`, video URL is provided
6. Frontend displays video player with the generated video

## 🛠️ Technologies Used

### Backend
- FastAPI - Modern Python web framework
- Motor - Async MongoDB driver
- Manim - Mathematical animation engine
- Emergent Integrations - Gemini AI integration
- Pydantic - Data validation

### Frontend
- React 19 - UI framework
- React Router - Navigation
- Tailwind CSS - Styling
- shadcn/ui - Component library
- Axios - HTTP client
- jsPDF - PDF generation

## 🔧 Configuration

### Backend Environment Variables
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=math_solver
EMERGENT_LLM_KEY=your_key_here
CORS_ORIGINS=http://localhost:3000
```

### Frontend Environment Variables
```env
REACT_APP_BACKEND_URL=http://localhost:8000
```

## 🧪 Testing

Run the integration test:
```bash
python test_integration.py
```

This tests:
- Module imports
- AI problem solving
- Video generation (if Manim is properly configured)

## 📝 Notes

- **Video Generation Time**: Videos take 30-60 seconds to generate
- **Mock OCR**: Currently uses mock problem extraction (returns random problems)
- **Video Storage**: Videos are stored in `backend/videos/` directory
- **Cleanup**: Old videos can be cleaned up using the cleanup function in `video_generator.py`

## 🚧 Future Enhancements

- [ ] Real OCR implementation using Google Vision or similar
- [ ] Voice narration in videos
- [ ] Multiple video quality options
- [ ] Video thumbnail generation
- [ ] User authentication and personal history
- [ ] Mobile app version
- [ ] Support for handwritten equations

## 📄 License

MIT License

## 👤 Author

Created with ❤️ using Emergent AI

---

For detailed setup instructions, see [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)
