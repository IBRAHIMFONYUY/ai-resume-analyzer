import requests

r = requests.get("http://127.0.0.1:11434/api/tags")
print(r.status_code)
print(r.text)