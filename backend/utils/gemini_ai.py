import os
import json
import google.generativeai as genai
from config import Config

def configure_gemini():
    api_key = Config.GEMINI_API_KEY
    if not api_key:
        print("Warning: GEMINI_API_KEY not found in environment variables.")
        return
    genai.configure(api_key=api_key)

def get_gemini_model():
    configure_gemini()
    return genai.GenerativeModel('gemini-2.0-flash')

def clean_json_response(text):
    # Remove markdown code blocks if present
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def parse_resume_with_gemini(resume_text):
    model = get_gemini_model()
    prompt = f"""
    You are an expert resume parser. Extract structured information from the following resume text.
    Return a STRICT JSON object with the following schema:
    {{
      "name": "string",
      "title": "string",
      "skills": [
        {{ "name": "normalized_skill_name_lowercase", "proficiency": "beginner|intermediate|advanced", "context": "string" }}
      ],
      "experience": [
        {{ "company": "string", "title": "string", "years": float }}
      ],
      "education": [
        {{ "institution": "string", "degree": "string", "year": "string" }}
      ]
    }}
    
    Resume Text:
    {resume_text}
    
    Respond ONLY with valid JSON.
    """
    
    try:
        response = model.generate_content(prompt)
        cleaned_text = clean_json_response(response.text)
        return json.loads(cleaned_text)
    except Exception as e:
        print(f"Error parsing resume with Gemini: {e}")
        return None

def parse_job_with_gemini(job_text):
    model = get_gemini_model()
    prompt = f"""
    You are a job requirements normalizer. Extract required skills from the following job description.
    Map skills to canonical names (lowercase).
    Return a STRICT JSON object with this schema:
    {{
      "role": "string",
      "required_skills": [
        {{ "name": "normalized_skill_name", "level": "basic|intermediate|advanced" }}
      ],
      "nice_to_have": ["string"]
    }}
    
    Job Description:
    {job_text}
    
    Respond ONLY with valid JSON.
    """
    
    try:
        response = model.generate_content(prompt)
        cleaned_text = clean_json_response(response.text)
        return json.loads(cleaned_text)
    except Exception as e:
        print(f"Error parsing job description with Gemini: {e}")
        return None

def analyze_gap_and_recommend(candidate_profile, job_requirements):
    model = get_gemini_model()
    # Convert dicts to strings for prompt
    profile_str = json.dumps(candidate_profile)
    job_str = json.dumps(job_requirements)
    
    prompt = f"""
    You are an experienced career coach and curriculum designer.
    Perform a gap analysis between the candidate profile and job requirements.
    
    Candidate Profile: {profile_str}
    Job Requirements: {job_str}
    
    Task:
    1. Identify skill gaps (missing or insufficient proficiency).
    2. Calculate a suitability score (0-100).
    3. Generate a prioritized list of recommendations (Videos, Courses, Certifications).
    4. Create a 4-step learning path.
    
    Return a STRICT JSON object with this schema:
    {{
      "suitability_score": number,
      "gap_analysis": [
        {{ "skill": "string", "candidate_level": "string", "required_level": "string", "gap_severity": "low|medium|high" }}
      ],
      "recommendations": [
        {{ "type": "video|course|cert", "title": "string", "provider": "string", "url": "string_or_null", "duration_hours": number, "priority": "high|medium|low" }}
      ],
      "learning_path": [
        {{ "step": number, "title": "string", "description": "string", "resources": ["string"], "estimated_hours": number }}
      ]
    }}
    
    Respond ONLY with valid JSON.
    """
    
    try:
        response = model.generate_content(prompt)
        cleaned_text = clean_json_response(response.text)
        return json.loads(cleaned_text)
    except Exception as e:
        print(f"Error generating analysis: {e}")
        raise e
