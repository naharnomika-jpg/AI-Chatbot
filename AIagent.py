import os
import requests
import math
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# It's best practice to use environment variables for API keys.
# You can set GROQ_API_KEY in your .env file or environment.
client = Groq(api_key=os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY"))
history=[]
def sum(num1,num2):
    print(num1+num2)

def prime(num):
    if(num<2):
        return False
    for i in range(2,int(math.sqrt(num))+1):
        if num%i==0:
            return False
    return True

def getcryptoprice(coin):
    response = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd")
    return response.json()
def runAgent(user_problem):
    # Sabse pehle user ka sawal history mein daalte hain
    history.append(types.Content(
        role='user',
        parts=[types.Part.from_text(text=user_problem)]
    ))

    # Ek endless loop shuru karte hain taaki AI multiple steps le sake
    while True:
        # AI ko history bhejte hain jawab sochne ke liye
        response = client.models.generate_content(
            # Hum 'gemini-2.5-flash' use kar rahe hain jo tools samajhta hai
            model="gemini-2.5-flash",
            # Chat history bhej rahe hain
            contents=history,
            # AI ko nirdesh dete hain aur bataate hain ki uske paas kon kon se tools hain
            config=types.GenerateContentConfig(
                # System instructions mein batate hain ki wo kya kaam kar sakta hai
                system_instruction="""You are an AI Agent, You have access of 3 available tools like to
        to find sum of 2 number, get crypto price of any currency and find a number is prime or not
        
        Use these tools whenever required to confirm user query.
        If user ask general question you can answer it directly if you don't need help of these three tools""",
                # Hum apne 3 functions ko tools ke taur par list mein de rahe hain
                tools=[sum_func, prime, getCryptoPrice],
            )
        )

        # AI check karega ki kya use koi tool (function) chalane ki zarurat hai
        if response.function_calls:
            # Agar haan, toh batate hain konsa function call karna hai
            print(response.function_calls[0])
            function_call = response.function_calls[0]
            # Function ka naam nikaalte hain
            name = function_call.name
            # Function ko dene wale parameters (arguments) nikaalte hain
            args = function_call.args

            # Check karte hain ki konsa function chalana hai aur use values de kar chalate hain
            if name == "sum_func":
                result = sum_func(**args)
            elif name == "prime":
                result = prime(**args)
            elif name == "getCryptoPrice":
                result = getCryptoPrice(**args)
            else:
                # Agar koi aur function manga toh error
                result = {"error": "Function not found"}

            # Function ka jo result aaya, use sahi format (part) mein banate hain
            function_response_part = types.Part.from_function_response(
                name=name,
                response={"result": result}
            )

            # AI ne jo function call mangi thi, use history mein record karte hain
            history.append(types.Content(
                role="model",
                parts=[types.Part.from_function_call(
                    name=name,
                    args=args
                )]
            ))

            # Humne function ka jo jawab nikala, wo as a 'user' AI ko wapas bhejte hain
            history.append(types.Content(
                role="user",
                parts=[function_response_part]
            ))
        else:
            # Agar function call nahi hui (matlab AI ne final text response diya hai)
            history.append(types.Content(
                role='model',
                # Final response ko history mein jodte hain
                parts=[types.Part.from_text(text=response.text)]
            ))
            # AI ka final jawab screen par dikhate hain
            print(response.text)
            # Loop ko tod (break) dete hain kyu ki sawal ka jawab mil gaya
            break

# Ye main function hai
def main():
    # Endless loop user se lagatar sawal puchhne ke liye
    while True:
        # User se input lete hain
        user_problem = input("Ask me anything--> ")
        # user ke problem ko agent function ko dete hain
        runAgent(user_problem)

# Agar file direct run hui toh
if __name__ == "__main__":
    # main ko call karo
    main()



    


