from flask import Flask, request
from groq import Groq
import requests
import os

app = Flask(__name__)

# =========================
# GROQ API
# =========================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(
    api_key=GROQ_API_KEY
)

messages = []

# =========================
# WHATSAPP API
# =========================

ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

# =========================
# AI FUNCTION
# =========================

def ask_ai(user_message):

    global messages

    messages.append({
        "role": "user",
        "content": user_message
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages
    )

    ai_reply = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": ai_reply
    })

    return ai_reply

# =========================
# SEND WHATSAPP MESSAGE
# =========================

def send_whatsapp_message(to, message):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {
            "body": message
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=data
    )

    print(response.text)

# =========================
# WEBHOOK
# =========================

@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.json

    try:

        message = data["entry"][0]["changes"][0]["value"]["messages"][0]

        sender = message["from"]

        user_text = message["text"]["body"]

        print(f"User: {user_text}")

        ai_reply = ask_ai(user_text)

        print(f"Jarvis: {ai_reply}")

        send_whatsapp_message(sender, ai_reply)

    except Exception as e:
        print(e)

    return "OK", 200
@app.route("/webhook", methods=["GET"])

def verify():

    verify_token = "jarvis123"

    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if token == verify_token:
        return challenge

    return "Verification failed"

# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0", 
        port=port
    )