from ollama import chat

response = chat(
    model="llama3.2",
    messages=[
        {
            "role": "user",
            "content": "What is an insulin pump replay attack?"
        }
    ]
)

print(response["message"]["content"])