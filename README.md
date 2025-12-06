# AI Skill-Gap Analyzer

A full-stack application that analyzes skill gaps between a resume and a job description using Google Gemini AI.

## Features
- Upload Resume (PDF, DOCX) & Job Description
- AI-Powered Parsing & Normalization
- Gap Analysis (Skill Presence, Proficiency)
- Personalized Recommendations (Videos, Courses)
- Interactive Learning Path
- MySQL Database Storage

## Tech Stack
- Frontend: HTML5, CSS3, Vanilla JS
- Backend: Python Flask
- Database: MySQL
- AI: Google Gemini API

## Setup Instructions

### Prerequisites
- Python 3.11+
- MySQL Server installed and running
- Google Gemini API Key

### 1. Environment Setup
Create a `.env` file in the `backend/` directory:
```bash
cp backend/.env.example backend/.env
```
Edit `backend/.env` and add your keys:
```
GEMINI_API_KEY=your_actual_api_key
DATABASE_URL=mysql+pymysql://root:password@localhost/skill_gap_db
SECRET_KEY=your_secret
```

### 2. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Database Setup
Ensure MySQL is running. Create the database using the schema:
```sql
-- Login to MySQL
mysql -u root -p < database/schema.sql
```
*Note: The app also attempts to create tables on startup if the database exists.*

### 4. Run the Application
```bash
cd backend
python app.py
```
The application will be available at `http://localhost:5000`.

## API Documentation
- `POST /api/v1/upload/resume`: Upload resume file
- `POST /api/v1/upload/job`: Upload job description
- `POST /api/v1/analyze`: Trigger analysis
- `GET /api/v1/analysis/{id}`: Get results

