from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
cevap = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=100,
    messages=[{"role": "user", "content": "Tek cümleyle Türkçe merhaba de."}],
)
print(cevap.content[0].text)
print(cevap.usage)