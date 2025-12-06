from db import db
from datetime import datetime
import json

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Resume(db.Model):
    __tablename__ = 'resumes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    raw_text = db.Column(db.Text)
    extracted_profile_json = db.Column(db.JSON)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class JobDescription(db.Model):
    __tablename__ = 'job_descriptions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    raw_text = db.Column(db.Text)
    extracted_requirements_json = db.Column(db.JSON)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Analysis(db.Model):
    __tablename__ = 'analyses'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'))
    job_id = db.Column(db.Integer, db.ForeignKey('job_descriptions.id'))
    gap_summary_json = db.Column(db.JSON)
    suitability_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    recommendations = db.relationship('Recommendation', backref='analysis', cascade='all, delete-orphan')
    learning_path = db.relationship('LearningPath', backref='analysis', uselist=False, cascade='all, delete-orphan')

class Recommendation(db.Model):
    __tablename__ = 'recommendations'
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey('analyses.id'))
    type = db.Column(db.Enum('video', 'course', 'cert', name='rec_types'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    provider = db.Column(db.String(100))
    url = db.Column(db.String(500))
    duration_hours = db.Column(db.Float)
    priority = db.Column(db.String(50))
    metadata_json = db.Column(db.JSON)

class LearningPath(db.Model):
    __tablename__ = 'learning_paths'
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey('analyses.id'))
    path_json = db.Column(db.JSON)
    accepted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ProgressLog(db.Model):
    __tablename__ = 'progress_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    learning_path_id = db.Column(db.Integer, db.ForeignKey('learning_paths.id'))
    step_id = db.Column(db.String(50))
    status = db.Column(db.Enum('pending', 'in_progress', 'completed', name='status_types'), default='pending')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
