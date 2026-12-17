import requests

url = "http://localhost:11434/api/generate"

payload = {
    "model": "llama3.2",
    "prompt": "Explain what ClickHouse is in two simple sentences.",
    "stream": False,
}

response = requests.post(url, json=payload, timeout=120)
response.raise_for_status()

result = response.json()

print("\nOllama's answer:")
print(result["response"])
