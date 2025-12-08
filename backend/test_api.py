import requests
import json
import os

BASE_URL = 'http://localhost:5000/api/v1'

def test_flow():
    # 1. Upload Resume
    print("Uploading Resume...")
    with open('test_resume.txt', 'rb') as f:
        r = requests.post(f'{BASE_URL}/upload/resume', files={'file': f})
    print(f"Resume Upload: {r.status_code}")
    print(r.text)
    if r.status_code != 201:
         return
    resume_id = r.json()['id']

    # 2. Upload Job
    print("\nUploading Job...")
    with open('test_job.txt', 'rb') as f:
        r = requests.post(f'{BASE_URL}/upload/job', files={'file': f})
    print(f"Job Upload: {r.status_code}")
    print(r.text)
    if r.status_code != 201:
        return
    job_id = r.json()['id']

    # 3. Analyze
    print("\nAnalyzing...")
    r = requests.post(f'{BASE_URL}/analyze', json={
        'resume_id': resume_id,
        'job_id': job_id
    })
    print(f"Analysis: {r.status_code}")
    print(r.text)

if __name__ == "__main__":
    test_flow()
