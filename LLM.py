import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY"))
history = []

def chatting(user_problem):
    # Append user message to history
    history.append(
        {
            "role": "user",
            "content": user_problem
        }
    )
    
    # Generate response
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=history
    )
    
    assistant_response = response.choices[0].message.content
    
    # Append assistant response to history
    history.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )
    
    return assistant_response
