from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:47831/v1", api_key="local")

resp = client.chat.completions.create(
    model="qwen4-35b-a3b-gsq-rco-iq3_xxs-abliterated",
    messages=[{"role": "user", "content": "Reply with exactly one word: hello"}]
)
print(resp.choices[0].message.content)