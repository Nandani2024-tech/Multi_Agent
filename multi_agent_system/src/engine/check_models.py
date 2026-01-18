import os
import requests
import google.generativeai as genai
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ANSI escape codes for coloring output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"

def print_status(provider, status, message=""):
    if status == "SUCCESS":
        print(f"[{GREEN}✔{RESET}] {provider.ljust(10)}: {GREEN}Connected{RESET} {message}")
    elif status == "WARNING":
        print(f"[{YELLOW}!{RESET}] {provider.ljust(10)}: {YELLOW}Skipped{RESET}   {message}")
    else:
        print(f"[{RED}✘{RESET}] {provider.ljust(10)}: {RED}Failed{RESET}    {message}")

def check_openai():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print_status("OpenAI", "WARNING", "(OPENAI_API_KEY not found in .env)")
        return

    try:
        client = OpenAI(api_key=api_key)
        # minimal call to check auth
        client.models.list()
        print_status("OpenAI", "SUCCESS", "(Authenticated successfully)")
    except Exception as e:
        print_status("OpenAI", "FAILURE", f"({str(e)})")

def check_google():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print_status("Google", "WARNING", "(GOOGLE_API_KEY not found in .env)")
        return

    try:
        genai.configure(api_key=api_key)
        # minimal call to list models
        list(genai.list_models(page_size=1))
        print_status("Google", "SUCCESS", "(Authenticated successfully)")
    except Exception as e:
        print_status("Google", "FAILURE", f"({str(e)})")

def check_ollama():
    url = "http://localhost:11434/api/tags"
    try:
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            models = [m['name'] for m in response.json().get('models', [])]
            model_count = len(models)
            print_status("Ollama", "SUCCESS", f"(Found {model_count} models locally)")
        else:
            print_status("Ollama", "FAILURE", f"(Status Code: {response.status_code})")
    except requests.exceptions.ConnectionError:
        print_status("Ollama", "FAILURE", "(Could not connect to localhost:11434. Is Ollama running?)")
    except Exception as e:
        print_status("Ollama", "FAILURE", f"({str(e)})")

def main():
    print("--- 🔍 Checking Model Providers ---")
    check_openai()
    check_google()
    check_ollama()
    print("-----------------------------------")

if __name__ == "__main__":
    main()