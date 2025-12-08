import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from models import db, Resume, JobDescription, Analysis, Recommendation, LearningPath
from utils.parsing import extract_text_from_file
from utils.groq_service import parse_resume_with_groq, parse_job_with_groq, analyze_gap_and_recommend
import json

api_bp = Blueprint('api', __name__)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/upload/resume', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(current_app.config['UPLOAD_FOLDER']):
            os.makedirs(current_app.config['UPLOAD_FOLDER'])
            
        file.save(upload_path)
        
        # Extract Text
        raw_text = extract_text_from_file(upload_path)
        
        # Parse with Groq
        try:
            parsed_data = parse_resume_with_groq(raw_text)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        
        resume = Resume(
            filename=filename,
            raw_text=raw_text,
            extracted_profile_json=parsed_data
        )
        db.session.add(resume)
        db.session.commit()
        
        return jsonify({'message': 'Resume uploaded successfully', 'id': resume.id, 'parsed_data': parsed_data}), 201
    return jsonify({'error': 'File type not allowed'}), 400

@api_bp.route('/upload/job', methods=['POST'])
def upload_job():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(current_app.config['UPLOAD_FOLDER']):
            os.makedirs(current_app.config['UPLOAD_FOLDER'])
            
        file.save(upload_path)
        
        # Extract Text
        raw_text = extract_text_from_file(upload_path)
        
        # Parse with Groq
        try:
            parsed_data = parse_job_with_groq(raw_text)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
        
        job = JobDescription(
            filename=filename,
            raw_text=raw_text,
            extracted_requirements_json=parsed_data
        )
        db.session.add(job)
        db.session.commit()
        
        return jsonify({'message': 'Job description uploaded successfully', 'id': job.id, 'parsed_data': parsed_data}), 201
    return jsonify({'error': 'File type not allowed'}), 400

@api_bp.route('/analyze', methods=['POST'])
def analyze_gap():
    data = request.json
    resume_id = data.get('resume_id')
    job_id = data.get('job_id')
    
    if not resume_id or not job_id:
        return jsonify({'error': 'Missing resume_id or job_id'}), 400
        
    resume = Resume.query.get(resume_id)
    job = JobDescription.query.get(job_id)
    
    if not resume or not job:
        return jsonify({'error': 'Resume or Job not found'}), 404
        
    # Perform Analysis
    try:
        analysis_result = analyze_gap_and_recommend(resume.extracted_profile_json, job.extracted_requirements_json)
    except Exception as e:
        return jsonify({'error': f'Analysis Error: {str(e)}'}), 500
    
    if not analysis_result:
         return jsonify({'error': 'Analysis failed to generate valid JSON'}), 500

    # Save Analysis
    analysis = Analysis(
        resume_id=resume.id,
        job_id=job.id,
        gap_summary_json=analysis_result.get('gap_analysis'),
        suitability_score=analysis_result.get('suitability_score')
    )
    db.session.add(analysis)
    db.session.commit()
    
    # Save Recommendations
    for rec in analysis_result.get('recommendations', []):
        recommendation = Recommendation(
            analysis_id=analysis.id,
            type=rec.get('type', 'course'),
            title=rec.get('title'),
            provider=rec.get('provider'),
            url=rec.get('url'),
            duration_hours=rec.get('duration_hours'),
            priority=rec.get('priority')
        )
        db.session.add(recommendation)
        
    # Save Learning Path
    path_data = analysis_result.get('learning_path', [])
    learning_path = LearningPath(
        analysis_id=analysis.id,
        path_json=path_data
    )
    db.session.add(learning_path)
    db.session.commit()
    
    return jsonify({
        'message': 'Analysis complete',
        'analysis_id': analysis.id,
        'result': analysis_result
    }), 200

@api_bp.route('/analysis/<int:id>', methods=['GET'])
def get_analysis(id):
    analysis = Analysis.query.get(id)
    if not analysis:
        return jsonify({'error': 'Analysis not found'}), 404
        
    recommendations = Recommendation.query.filter_by(analysis_id=id).all()
    learning_path = LearningPath.query.filter_by(analysis_id=id).first()
    
    rec_list = [{
        'id': r.id,
        'type': r.type,
        'title': r.title,
        'provider': r.provider,
        'url': r.url,
        'duration': r.duration_hours,
        'priority': r.priority
    } for r in recommendations]
    
    return jsonify({
        'id': analysis.id,
        'suitability_score': analysis.suitability_score,
        'gap_summary': analysis.gap_summary_json,
        'recommendations': rec_list,
        'learning_path': learning_path.path_json if learning_path else []
    }), 200
