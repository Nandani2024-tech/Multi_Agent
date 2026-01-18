import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load Environment Variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

print("--- OpenAI Connection Test ---")

# 2. Check if Key exists
if not api_key:
    print("❌ Error: OPENAI_API_KEY is missing from your .env file.")
    exit()

print(f"✅ API Key found: {api_key[:5]}...{api_key[-4:]}")

# 3. Try to connect
client = OpenAI(api_key=api_key)

try:
    print("Attempting to call gpt-4o-mini...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello, are you working?"}],
        max_tokens=10
    )
    print("✅ Success! Response:")
    print(response.choices[0].message.content)

except Exception as e:
    print("\n❌ OpenAI Call Failed!")
    print(f"Error Type: {type(e).__name__}")
    print(f"Error Message: {e}")