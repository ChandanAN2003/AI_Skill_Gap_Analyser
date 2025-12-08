import os
import sys
from groq import Groq
from dotenv import load_dotenv
from config import Config

print("Starting checks...")
load_dotenv()
print("Dotenv loaded.")

api_key = os.getenv('GROQ_API_KEY')
print(f"API Key present: {bool(api_key)}")
if api_key:
    print(f"API Key start: {api_key[:5]}")

if not api_key:
    print("No GROQ_API_KEY found in .env")
else:
    try:
        print("Initializing Groq client...")
        client = Groq(api_key=api_key)
        
        # print("Listing available models on Groq...")
        # models = client.models.list()
        # for m in models.data:
        #    print(f"- {m.id}")
            
        print(f"Test completion with {Config.GROQ_MODEL}:")
        completion = client.chat.completions.create(
            model=Config.GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": "Hello, are you working?"
                }
            ],
            temperature=1,
            max_tokens=1024,
            top_p=1,
            stream=False,
            stop=None
        )
        print(completion.choices[0].message.content)
        
    except Exception as e:
        print(f"Error connecting to Groq: {e}")
