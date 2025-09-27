# 🧠 CalmCloud - Digital Psychological Intervention System

A comprehensive mental health platform designed for college students, providing AI-powered support, community forums, journaling, and professional counseling services.

## 🌟 Features

- **AI-Powered Chat Support** - 24/7 mental health assistance
- **Personal Journaling** - Mood tracking and reflection tools
- **Community Forums** - Peer support and discussions
- **Mental Health Assessments** - PHQ-9 and GAD-7 screening
- **Appointment Booking** - Connect with professional counselors
- **Resource Library** - Educational content and self-help materials
- **Admin Dashboard** - Analytics and user management

## 🚀 Quick Start

### Frontend (Netlify)
1. Deploy the `frontend/` folder to Netlify
2. Update API URLs in `js/config.js` after backend deployment

### Backend (Render/Railway)
1. Deploy the `backend/` folder to Render or Railway
2. Set environment variables (see deployment guide)
3. Update frontend config with backend URL

## 🛠️ Tech Stack

**Frontend:**
- HTML5, CSS3, JavaScript
- Responsive design with mobile support
- Modern UI/UX with animations

**Backend:**
- Python FastAPI
- SQLAlchemy ORM
- JWT Authentication
- Google Gemini AI integration

## 📁 Project Structure

```
main-cloud/
├── frontend/           # Static website files
│   ├── css/           # Stylesheets
│   ├── js/            # JavaScript files
│   ├── img/           # Images and assets
│   └── *.html         # HTML pages
├── backend/           # Python FastAPI server
│   ├── routers/       # API route handlers
│   ├── main.py        # FastAPI application
│   ├── auth.py        # Authentication logic
│   └── requirements.txt
└── README.md
```

## 🌐 Live Demo

- **Frontend**: Deploy to Netlify
- **Backend**: Deploy to Render/Railway
- **Database**: SQLite (development) / PostgreSQL (production)

## 🔒 Security Features

- JWT-based authentication
- Password hashing with bcrypt
- CORS protection
- Input validation
- Rate limiting

## 📞 Support

For mental health crisis support:
- **Vandrevala Foundation**: 9152987821 (24/7)
- **Emergency Services**: 108

## 📄 License

MIT License - see LICENSE file for details.

---

**Your Mind Deserves Care.** 💙
