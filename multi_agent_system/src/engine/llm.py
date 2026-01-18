import os
import requests
import json
from openai import OpenAI
from google import genai
from dotenv import load_dotenv

load_dotenv()

class LLMProvider:
    def __init__(self):
        # OpenAI
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_client = None
        if self.openai_api_key:
            self.openai_client = OpenAI(api_key=self.openai_api_key)
        
        # Google
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.google_client = None
        if self.google_api_key:
            self.google_client = genai.Client(api_key=self.google_api_key)

        # Groq
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.groq_client = None
        if self.groq_api_key:
            # assuming a hypothetical Groq Python client, e.g., groq.Client
            from groq import Client as GroqClient
            self.groq_client = GroqClient(api_key=self.groq_api_key)


    def call(self, system_prompt: str, user_prompt: str, model_str: str = "ollama/llama3.2", temperature: float = 0.7) -> str:
        
        # 1. Parse Provider and Model
        if "/" in model_str:
            parts = model_str.split("/", 1)
            provider = parts[0].lower()
            model_name = parts[1]
        else:
            # Smart Auto-Detection if no provider specified
            model_name = model_str
            if model_name.startswith("gpt"):
                provider = "openai"
            elif model_name.startswith("gemini"):
                provider = "google"    
            elif model_name.startswith("groq"):
                provider = "groq"
            else:
                provider = "ollama"

        return self.generate(provider, model_name, system_prompt, user_prompt, temperature)

    def generate(self, provider: str, model_name: str, system_prompt: str, user_prompt: str, temperature: float) -> str:
        if provider == "openai":
            return self._call_openai(model_name, system_prompt, user_prompt, temperature)
        elif provider in ["google", "gemini"]:
            return self._call_google(model_name, system_prompt, user_prompt, temperature)
        elif provider == "groq":
            return self._call_groq(model_name, system_prompt, user_prompt, temperature)

        elif provider == "ollama":
            return self._call_ollama(model_name, system_prompt, user_prompt, temperature)
        else:
            return f"Error: Unsupported provider '{provider}'"

    def _call_openai(self, model, system_prompt, user_prompt, temperature):
        if not self.openai_client:
            return "Error: OPENAI_API_KEY not found"
        try:
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI Error: {str(e)}"

    def _call_google(self, model, system_prompt, user_prompt, temperature):
        if not self.google_client:
            return "Error: GOOGLE_API_KEY not found"
        try:
            if not model.startswith("models/"):
                model = f"models/{model}"

            response = self.google_client.models.generate_content(
                model=model,
                contents=f"System: {system_prompt}\n\nUser: {user_prompt}",
                config={"temperature": temperature}
            )

            return response.text
        except Exception as e:
            return f"Google Error: {str(e)}"
        
    def _call_groq(self, model, system_prompt, user_prompt, temperature):
        if not self.groq_client:
            return "Error: GROQ_API_KEY not found"
        try:
            # Example method – replace with actual SDK call
            response = self.groq_client.generate(
                model=model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature
            )
            return response.text  # or response['output'] depending on SDK
        except Exception as e:
            return f"Groq Error: {str(e)}"


    def _call_ollama(self, model, system_prompt, user_prompt, temperature):
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": model,
            "prompt": user_prompt,
            "system": system_prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                return response.json().get("response", "")
            return f"Ollama Error: Status {response.status_code} - {response.text}"
        except Exception as e:
            return f"Ollama Connection Error: {str(e)}"

llm_engine = LLMProvider()