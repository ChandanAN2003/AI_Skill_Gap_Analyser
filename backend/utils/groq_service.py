import os
import json
from groq import Groq
from config import Config

def get_groq_client():
    api_key = Config.GROQ_API_KEY
    if not api_key:
        print("Warning: GROQ_API_KEY not found in environment variables.")
        return None
    return Groq(api_key=api_key)

def clean_json_response(text):
    # Try to find the first { and last }
    start = text.find('{')
    end = text.rfind('}')
    
    if start != -1 and end != -1:
        return text[start:end+1]
        
    # Fallback to existing logic just in case
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def generate_with_groq(prompt):
    client = get_groq_client()
    if not client:
        return None
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=1,
            max_tokens=4096,
            top_p=1,
            stream=True,
            stop=None
        )
        
        full_response = ""
        for chunk in completion:
            full_response += chunk.choices[0].delta.content or ""
            
        return full_response
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "invalid_api_key" in error_msg:
            print("Groq Auth Error: Invalid API Key")
            raise Exception("Invalid Groq API Key. Please check your .env file.")
        
        with open("groq_error.log", "a") as f:
            f.write(f"Error generating content with Groq: {e}\n")
        print(f"Error generating content with Groq: {e}")
        raise Exception(f"Groq API Error: {str(e)}")

def parse_resume_with_groq(resume_text):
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
    
    response_text = generate_with_groq(prompt)
    if response_text:
        try:
            cleaned_text = clean_json_response(response_text)
            return json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            with open("groq_json_error.log", "a") as f:
                f.write(f"JSON Decode Error: {e}\nResponse: {response_text}\n")
            print(f"JSON Decode Error: {e}, Response: {response_text}")
    return None

def parse_job_with_groq(job_text):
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
    
    response_text = generate_with_groq(prompt)
    if response_text:
        try:
            cleaned_text = clean_json_response(response_text)
            return json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            with open("groq_json_error.log", "a") as f:
                f.write(f"JSON Decode Error: {e}\nResponse: {response_text}\n")
            print(f"JSON Decode Error: {e}, Response: {response_text}")
    return None

def analyze_gap_and_recommend(candidate_profile, job_requirements):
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
    
    response_text = generate_with_groq(prompt)
    if response_text:
        try:
            cleaned_text = clean_json_response(response_text)
            return json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            with open("groq_json_error.log", "a") as f:
                f.write(f"Error parsing analysis JSON: {e}\nResponse: {response_text}\n")
            print(f"Error parsing analysis JSON: {e}")
            raise e
    return None
