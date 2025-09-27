# 📁 GitHub Setup Guide for CalmCloud

## ✅ Your `main-cloud` Folder is Ready!

This folder contains everything you need to deploy CalmCloud:

```
main-cloud/
├── 📄 README.md              # Project documentation
├── 📄 DEPLOYMENT.md          # Deployment instructions
├── 📄 LICENSE                # MIT License
├── 📄 .gitignore            # Git ignore rules
├── 📁 frontend/             # Static website (for Netlify)
│   ├── 📁 css/             # Stylesheets
│   ├── 📁 js/              # JavaScript files
│   ├── 📁 img/             # Images
│   ├── *.html              # All web pages
│   └── netlify.toml        # Netlify configuration
└── 📁 backend/             # Python FastAPI server (for Render)
    ├── 📁 routers/         # API endpoints
    ├── main.py             # FastAPI app
    ├── requirements.txt    # Python dependencies
    └── .env.example        # Environment variables template
```

## 🚀 GitHub Desktop Setup

### Step 1: Open GitHub Desktop
1. Launch GitHub Desktop
2. Click "Add an Existing Repository from your hard drive"
3. Choose folder: `C:\Users\udits\Desktop\fresh\CalmCloud\main-cloud`

### Step 2: Create Repository
1. Click "create a repository" when prompted
2. Fill in details:
   ```
   Name: CalmCloud
   Description: Digital Psychological Intervention System - Mental Health Platform
   Keep this code private: ❌ (uncheck for public)
   ```

### Step 3: Initial Commit
1. Review files (should see all frontend/ and backend/ files)
2. Write commit message:
   ```
   🎉 Initial release: CalmCloud Mental Health Platform
   
   ✨ Features:
   - AI-powered mental health chat support
   - Personal journaling with mood tracking
   - Community forums for peer support
   - Mental health assessments (PHQ-9, GAD-7)
   - Professional counselor appointments
   - Resource library and self-help tools
   - Admin dashboard with analytics
   
   🛠️ Tech Stack:
   - Frontend: HTML5, CSS3, JavaScript (Netlify-ready)
   - Backend: Python FastAPI with JWT auth (Render-ready)
   - Database: SQLAlchemy with SQLite/PostgreSQL
   - AI: Google Gemini integration
   
   🚀 Ready for deployment!
   ```

3. Click "Commit to main"
4. Click "Publish repository"

## 🌐 After GitHub Upload

### Deploy Backend (Render)
1. Go to [render.com](https://render.com)
2. Create "New Web Service"
3. Connect your GitHub repository
4. Settings:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Deploy Frontend (Netlify)
1. Go to [netlify.com](https://netlify.com)
2. Drag the `frontend/` folder to deploy
3. Or connect GitHub for auto-deployments

## 🔧 Environment Variables (Render)

Add these in Render dashboard:
```env
SECRET_KEY=your-super-secret-key-minimum-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./calmcloud.db
GEMINI_API_KEY=AIzaSyAp6Wy3P3375sndCJPCErjZLD37qIsM7z0
```

## ✅ Final Checklist

- [ ] GitHub repository created and published
- [ ] Backend deployed to Render with environment variables
- [ ] Frontend deployed to Netlify
- [ ] API URLs updated in frontend config
- [ ] Test registration and login functionality
- [ ] Verify AI chat is working
- [ ] Check all pages load correctly

## 🎉 You're Ready!

Your mental health platform will be live and helping people worldwide! 🌍💙

---

**Need help?** Check the DEPLOYMENT.md file for detailed instructions.
