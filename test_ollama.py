from langchain_community.chat_models import ChatOllama

print("Starting test...")

llm = ChatOllama(
    model="llama3",
    base_url="http://localhost:11434"
)

print("Sending prompt...")

response = llm.invoke("Hello, who are you?")

print("Response:")
print(response.content)
