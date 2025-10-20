from dotenv import load_dotenv
import discord
import google.generativeai as genai
import os

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

# Initialize the Gemini (Google Generative AI) client
genai.configure(api_key=GEMINI_API_KEY)

# Create a Gemini model instance
model = genai.GenerativeModel("models/gemini-flash-latest")  # Fast and free-tier compatible model

def send_message(content: str) -> str:
    """
    Send a message to the Gemini API (via google.generativeai) and retrieve the response.
    """
    try:
        # Add a system-level prompt to ensure the bot focuses on coding questions
        system_prompt = (
            "You are a coding assistant. Answer only programming-related questions. "
            "If the question is not related to programming, respond with 'I can only help with coding-related questions.'"
        )
        # Combine the system prompt with the user's input
        full_prompt = f"{system_prompt}\n\nUser: {content}"

        # Generate a response using the Generative AI model
        response = model.generate_content(full_prompt)
        # Extract the text safely
        return response.text.strip() if response.text else "No response from Gemini."
    except Exception as e:
        print(f"Error while communicating with Gemini API: {e}")
        return "Sorry, I couldn't process your request."
    
async def send_long_message(channel, message):
    """
    Send a long message to a Discord channel by splitting it into chunks of 2000 characters.
    """
    for i in range(0, len(message), 2000):
        await channel.send(message[i:i+2000])

# Set up Discord intents
intents = discord.Intents.default()
intents.message_content = True
discord_client = discord.Client(intents=intents)

@discord_client.event
async def on_ready():
    print(f'✅ Logged in as {discord_client.user}')

@discord_client.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == discord_client.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send('Hello 👋! I am your Gemini-powered assistant.')

    if message.content.startswith('$question'):
        user_input = message.content[len('$question'):].strip()
        if not user_input:
            await message.channel.send("Please provide a question after `$question`.")
            return

        await message.channel.send("Thinking... 🤔")
        response = send_message(user_input)
        if len(response) > 2000:
            await send_long_message(message.channel, response)
        else:
            await message.channel.send(response)

# Run the bot
discord_client.run(DISCORD_TOKEN)