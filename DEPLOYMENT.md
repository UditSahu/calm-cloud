# 🚀 CalmCloud Deployment Guide

## Quick Deployment (5 minutes)

### 🎯 Frontend (Netlify)
1. Go to [netlify.com/drop](https://netlify.com/drop)
2. Drag the `frontend/` folder
3. Get instant live URL!

### 🐍 Backend (Render)
1. Go to [render.com](https://render.com)
2. Create new Web Service
3. Connect this GitHub repository
4. Configure:
   ```
   Root Directory: backend
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

## Environment Variables (Render)

Add these in Render dashboard:
```env
SECRET_KEY=your-super-secret-key-change-this-in-production-minimum-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./calmcloud.db
GEMINI_API_KEY=AIzaSyAp6Wy3P3375sndCJPCErjZLD37qIsM7z0
```

## After Deployment

1. Get your backend URL from Render
2. Update `frontend/js/config.js` with the backend URL
3. Redeploy frontend to Netlify

## Alternative Platforms

- **Railway**: Great for Python backends
- **Vercel**: Excellent for frontend
- **Heroku**: Full-stack option (paid)

Your mental health platform will be live! 🌍
