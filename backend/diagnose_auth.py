import os
from dotenv import load_dotenv
import groq

print("--- DIAGNOSTIC START ---")

# 1. Check .env file existence
env_path = os.path.join(os.getcwd(), '.env')
if os.path.exists(env_path):
    print(f"Found .env at: {env_path}")
    with open(env_path, 'r') as f:
        content = f.read()
        print(f"File content length: {len(content)}")
        if "GROQ_API_KEY" in content:
            print("GROQ_API_KEY key found in file text.")
        else:
            print("ERROR: GROQ_API_KEY not found in file text.")
else:
    print(f"ERROR: No .env file found at {env_path}")

# 2. Load Env
load_dotenv(override=True) # Force reload
api_key = os.getenv('GROQ_API_KEY')

# 3. Inspect Key
if not api_key:
    print("ERROR: os.getenv('GROQ_API_KEY') returned None or empty.")
else:
    print(f"Key loaded: Yes")
    print(f"Key starts with 'gsk_': {api_key.startswith('gsk_')}")
    print(f"Key length: {len(api_key)}")
    print(f"Key (masked): {api_key[:4]}...{api_key[-4:]}")

    # 4. Test Key
    client = groq.Groq(api_key=api_key)
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=10
        )
        print("SUCCESS: API Call worked!")
    except Exception as e:
        print(f"ERROR: API Call failed: {e}")

print("--- DIAGNOSTIC END ---")
