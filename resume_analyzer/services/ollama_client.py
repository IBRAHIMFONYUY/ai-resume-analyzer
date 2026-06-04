import requests


class OllamaClient:

    def __init__(self, model="llama3.2:3b"):
        self.url = "http://127.0.0.1:11434/api/generate"
        self.model = model

    def generate(self, prompt: str, timeout=300):
        
        try:

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }

            

            r = requests.post(
                self.url,
                json=payload,
                timeout=timeout
            )

            print("STATUS:", r.status_code)
            

            r.raise_for_status()

            data = r.json()

            return data.get("response", "")

        except Exception as e:

            print("OLLAMA ERROR:", str(e))

            return f"AI feedback failed: {str(e)}"