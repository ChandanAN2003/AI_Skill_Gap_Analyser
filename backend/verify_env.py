import os
from dotenv import load_dotenv

with open("env_check_result.txt", "w", encoding="utf-8") as f:
    # Try loading from current directory
    load_dotenv()
    key = os.getenv('GROQ_API_KEY')
    f.write(f"Loading from CWD: {os.getcwd()}\n")
    f.write(f"Key found: {'Yes' if key else 'No'}\n")
    if key:
        f.write(f"Key mismatch check: Is it default? {'Yes' if 'your_groq_api_key' in key else 'No'}\n")
        f.write(f"Key starts with gsk_: {'Yes' if key.startswith('gsk_') else 'No'}\n")
        f.write(f"Key length: {len(key)}\n")
    
    # Try explicit path
    env_path = os.path.join(os.getcwd(), '.env')
    f.write(f"Checking explicit path: {env_path}\n")
    f.write(f"File exists: {os.path.exists(env_path)}\n")
