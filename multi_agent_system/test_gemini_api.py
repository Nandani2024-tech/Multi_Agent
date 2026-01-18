from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not found in environment")
        return

    print("✅ GOOGLE_API_KEY loaded")

    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model="models/gemini-flash-latest",
            contents="Say hello in one short sentence."
        )



        print("✅ Gemini API call successful!")
        print("Response:")
        print(response.text)

    except Exception as e:
        print("❌ Gemini API call failed")
        print("Error:", e)

if __name__ == "__main__":
    test_gemini()
