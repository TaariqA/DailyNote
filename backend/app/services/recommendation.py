from google.genai import Client

client = Client()

recommendation = client.interactions.create(
    model="gemini-2.5-flash",
)