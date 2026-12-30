from openai import OpenAI

from pathlib import Path

logs = Path(__file__).parent.joinpath("test.log").read_text()

client = OpenAI(base_url="http://127.0.0.1:47831/v1", api_key="local")

resp = client.chat.completions.create(
    model="qwen4-35b-a3b-gsq-rco-iq3_xxs-abliterated",
    messages=[{"role": "user", "content": "You are a SOC analyst. Summarize what happened in these logs and flag anything suspicious:\n" + logs}]
)
print(resp.choices[0].message.content)