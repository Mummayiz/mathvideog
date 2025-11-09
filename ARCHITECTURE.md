# System Architecture Diagram

## 🏗️ Complete System Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE (React)                      │
│                                                                       │
│  ┌─────────────────┐              ┌──────────────────────┐          │
│  │   HomePage      │              │   SolutionPage       │          │
│  │  - Upload       │              │  - Solution Display  │          │
│  │  - History      │  Navigate    │  - Video Player      │          │
│  │  - Features     │──────────────>│  - PDF Export        │          │
│  └────────┬────────┘              └──────────┬───────────┘          │
│           │                                   │                       │
└───────────┼───────────────────────────────────┼───────────────────────┘
            │                                   │
            │ POST /api/solve                   │ GET /api/solution/{id}
            │ (FormData with image)             │ GET /api/video-status/{id}
            │                                   │ GET /api/video/{id}
            ▼                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      BACKEND API (FastAPI)                          │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                     API Router (/api)                         │  │
│  │                                                                │  │
│  │  POST   /solve                - Upload & solve problem        │  │
│  │  GET    /solution/{id}        - Get solution details          │  │
│  │  GET    /video/{id}           - Stream video file             │  │
│  │  GET    /video-status/{id}    - Check video status            │  │
│  │  GET    /history              - List all problems             │  │
│  │  DELETE /history/{id}         - Delete problem                │  │
│  └─────┬─────────────────────┬─────────────────────┬──────────────┘  │
│        │                     │                     │                 │
│        ▼                     ▼                     ▼                 │
│  ┌──────────┐         ┌────────────┐       ┌──────────────┐        │
│  │ Image    │         │   Gemini   │       │    Video     │        │
│  │ Extract  │         │   AI       │       │  Generator   │        │
│  │ (Mock)   │         │  Solver    │       │  (Manim)     │        │
│  └────┬─────┘         └─────┬──────┘       └──────┬───────┘        │
│       │                     │                      │                 │
└───────┼─────────────────────┼──────────────────────┼─────────────────┘
        │                     │                      │
        ▼                     ▼                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                                   │
│                                                                       │
│  ┌─────────────────┐                    ┌──────────────────┐        │
│  │   MongoDB       │                    │  File Storage    │        │
│  │                 │                    │                  │        │
│  │  - Problems     │                    │  backend/videos/ │        │
│  │  - Solutions    │                    │  - {id}.mp4      │        │
│  │  - Video Status │                    │  - Video files   │        │
│  └─────────────────┘                    └──────────────────┘        │
└─────────────────────────────────────────────────────────────────────┘
```

## 🔄 Request Flow Details

### 1️⃣ Image Upload & Solution Flow
```
User clicks upload
      ↓
Frontend: HomePage.jsx → handleImageUpload()
      ↓
POST /api/solve (multipart/form-data)
      ↓
Backend: server.py → solve_problem()
      ↓
┌─────────────────────┐
│ 1. Read image bytes │
│ 2. Extract problem  │  (mock - returns random problem)
│ 3. Solve with AI    │  (Gemini via Emergent)
│ 4. Save to MongoDB  │  (with video_status: "generating")
│ 5. Return response  │
│ 6. Start video task │  (asyncio.create_task)
└─────────────────────┘
      ↓
Frontend receives response
      ↓
Navigate to /solution/{id}
```

### 2️⃣ Video Generation Flow (Background)
```
generate_video_background() called
      ↓
Update MongoDB: video_status = "generating"
      ↓
video_generator.py → generate_solution_video()
      ↓
┌─────────────────────────┐
│ Manim Scene Creation    │
│ 1. Title screen         │
│ 2. Problem display      │
│ 3. Each step animated   │
│ 4. Final answer         │
│ 5. Completion message   │
└─────────────────────────┘
      ↓
Render video (30-60 seconds)
      ↓
Save to backend/videos/{id}.mp4
      ↓
Update MongoDB: video_status = "ready"
```

### 3️⃣ Video Display Flow
```
SolutionPage mounts
      ↓
GET /api/solution/{id}
      ↓
Receive solution + video_status
      ↓
If status = "generating":
    ↓
    Start polling (every 3 seconds)
    ↓
    GET /api/video-status/{id}
    ↓
    Check status
    ↓
If status = "ready":
    ↓
    Set videoUrl = backend_url + /api/video/{id}
    ↓
    Display <video> player
    ↓
    User can play/pause/seek
```

## 🎬 Video Generation Scene Structure

```
┌─────────────────────────────────────────┐
│         MANIM VIDEO TIMELINE            │
├─────────────────────────────────────────┤
│ 0s    │ Title: "Math Problem Solution"  │
│       │ (Write animation)                │
├───────┼─────────────────────────────────┤
│ 2s    │ Problem Display                 │
│       │ - "Problem:" text               │
│       │ - Equation in LaTeX             │
├───────┼─────────────────────────────────┤
│ 5s    │ Step 1                          │
│       │ - Step title                    │
│       │ - Equation                       │
│       │ - Reasoning text                │
├───────┼─────────────────────────────────┤
│ 8s    │ Step 2                          │
│       │ (Same structure)                │
├───────┼─────────────────────────────────┤
│ ...   │ Additional Steps...             │
├───────┼─────────────────────────────────┤
│ 20s   │ Final Answer                    │
│       │ - "Final Answer" title          │
│       │ - Answer in box                 │
├───────┼─────────────────────────────────┤
│ 23s   │ "Solution Complete!"            │
│       │ (Write animation)                │
└───────┴─────────────────────────────────┘
```

## 📦 Component Communication

```
┌──────────────────────┐
│   ImageUploader      │
│   - Drag & drop      │
│   - Camera capture   │
│   - File selection   │
└──────────┬───────────┘
           │ onUpload(file)
           ▼
┌──────────────────────┐
│   HomePage           │
│   - Upload handler   │
│   - API call         │
│   - Navigation       │
└──────────┬───────────┘
           │ navigate(/solution/{id})
           ▼
┌──────────────────────┐
│   SolutionPage       │
│   - Fetch solution   │
│   - Poll status      │
│   - Display video    │
└──────────┬───────────┘
           │
           ├─── StepCard (for each step)
           │
           ├─── Video Player
           │
           └─── PDF Export

┌──────────────────────┐
│   HistoryDrawer      │
│   - List problems    │
│   - Click to view    │
│   - Delete option    │
└──────────────────────┘
```

## 🗄️ Data Models

### MongoDB Document Structure
```javascript
{
  id: "uuid-string",
  problem_text: "3x + 7 = 19",
  confidence: 0.95,
  solution: {
    steps: [
      {
        description: "Isolate variable term",
        equation: "3x = 19 - 7",
        reasoning: "Subtract 7 from both sides"
      },
      // ... more steps
    ],
    final_answer: "x = 4",
    verification: "Substitute x=4: 3(4)+7 = 19 ✓"
  },
  image_data: "base64_encoded_image",
  video_status: "ready", // pending | generating | ready | failed
  video_path: "/path/to/video.mp4",
  created_at: "2025-11-09T12:00:00Z"
}
```

## 🔐 Security Layers

```
┌─────────────────────────────────────┐
│         Frontend Security            │
│  - Input validation                  │
│  - File type checking                │
│  - Size limits                       │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         CORS Middleware              │
│  - Allowed origins                   │
│  - Allowed methods                   │
│  - Credentials handling              │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         Backend Security             │
│  - File validation                   │
│  - MongoDB injection protection      │
│  - Rate limiting (optional)          │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         Database Security            │
│  - Authentication                    │
│  - Network restrictions              │
│  - Encrypted connections             │
└─────────────────────────────────────┘
```

## ⚡ Performance Considerations

```
┌─────────────────────────────────────────┐
│           Performance Flow               │
├─────────────────────────────────────────┤
│ 1. Image Upload          ~1-2s          │
│    - Network transfer                    │
│    - Server processing                   │
├─────────────────────────────────────────┤
│ 2. Problem Extraction    ~1s            │
│    - Currently mock (instant)            │
│    - Real OCR would add 2-5s            │
├─────────────────────────────────────────┤
│ 3. AI Solving            ~2-5s          │
│    - Gemini API call                     │
│    - JSON parsing                        │
├─────────────────────────────────────────┤
│ 4. Database Save         ~0.5s          │
│    - MongoDB write                       │
├─────────────────────────────────────────┤
│ 5. Response to User      ~0.5s          │
│    - Solution displayed immediately      │
├─────────────────────────────────────────┤
│ 6. Video Generation      ~30-60s        │
│    - Background process                  │
│    - Manim rendering                     │
│    - File writing                        │
└─────────────────────────────────────────┘

Total user wait: ~5-10s for solution
Video appears: +30-60s (background)
```

## 🎯 Key Integration Points

1. **Frontend → Backend**: REST API calls with axios
2. **Backend → MongoDB**: Motor async driver
3. **Backend → Gemini**: Emergent Integrations library
4. **Backend → Manim**: Direct Python import
5. **Backend → Frontend**: JSON responses + video streaming
6. **Frontend Polling**: 3-second intervals for video status

---

This architecture enables:
- ✅ Scalable video generation (background tasks)
- ✅ Real-time updates (polling)
- ✅ Efficient data storage (MongoDB + file system)
- ✅ Clean separation of concerns
- ✅ Easy to extend and maintain
