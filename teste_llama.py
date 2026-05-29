from ollama import chat

resposta = chat(
    model="llama3.2:3b",
    messages=[
        {
            "role": "user",
            "content": "Responda em linguagem simples: fui demitida grávida, o que devo fazer?"
        }
    ]
)

print(resposta["message"]["content"])