"""The Sarvam calls: speech to text, command to telemetry, text to speech."""

import base64
import json
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()
client = SarvamAI(api_subscription_key=os.environ.get("SARVAM_API_KEY") or "sk-placeholder")

SYSTEM_PROMPT = """You are 'Garuda Tactical Mission Control', an AI copilot for military and surveillance UAVs.
Your job is to parse pilot voice commands (spoken in Hindi, Hinglish, or English) into structured UAV telemetry actions.

Respond ONLY with a valid JSON object with the following fields:
{
  "action": "PATROL | SURVEILLANCE | RETURN_HOME | TAKEOFF | LAND | TARGET_LOCK | ALTITUDE_CHANGE",
  "direction": "North | South | East | West | North-East | North-West | South-East | South-West | Current Heading",
  "distance_meters": <number or null>,
  "altitude_meters": <number or null>,
  "camera_sensor": "THERMAL_IR | EO_DAYLIGHT | DUAL",
  "status": "COMMAND_ACCEPTED | CLARIFICATION_NEEDED",
  "voice_ack_hindi": "<A crisp military acknowledgment sentence in Hindi suitable for radio feedback, e.g., 'आदेश स्वीकार है, थर्मल कैमरा ऑन कर उत्तर-पूर्व में पेट्रोलिंग शुरू की जा रही है।'>"
}
Do NOT return any markdown backticks or commentary outside the JSON block.
"""


def transcribe(audio_file):
    with open(audio_file, "rb") as f:
        return client.speech_to_text.transcribe(file=f, model="saaras:v4").transcript


def interpret(pilot_text):
    """Return the telemetry for a command and the Hindi sentence to speak back."""
    try:
        response = client.chat.completions_v2(
            model="sarvam-105b-conversations",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": pilot_text},
            ],
            temperature=0.2,
        )
        telemetry = parse_json(response.choices[0].message.content)
        ack = telemetry.get("voice_ack_hindi", "आदेश प्राप्त हुआ, यूएवी मिशन निष्पादित कर रहा है।")
    except Exception as e:
        telemetry = {"status": "ERROR", "details": str(e)}
        ack = "आदेश प्राप्त हुआ, सिस्टम की जांच जारी है।"
    return telemetry, ack


def parse_json(content):
    """Parse the model's reply, which is sometimes wrapped in a ``` block."""
    content = content.strip()
    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:].strip()
    return json.loads(content)


def speak(text, out_path):
    """Save the spoken reply as a WAV file. Returns None if speech fails."""
    try:
        response = client.text_to_speech.convert(
            text=text, model="bulbul:v3", language_code="hi-IN", speaker="aditya"
        )
        if response.audios:
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(response.audios[0]))
    except Exception:
        return None
    return out_path
