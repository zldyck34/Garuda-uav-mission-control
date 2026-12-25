"""Web server: serves the page in public/ and runs voice commands."""

import os
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from garuda import mission, visuals

# Every command costs Sarvam credit, so the public site refuses oversized ones.
MAX_TEXT_LENGTH = 500
MAX_AUDIO_BYTES = 4_000_000

PUBLIC = Path(__file__).parent / "public"
app = FastAPI()


@app.post("/api/command")
def command(text: str = Form(""), audio: UploadFile | None = File(None)):
    text = text.strip()
    if len(text) > MAX_TEXT_LENGTH:
        raise HTTPException(400, f"Keep the command under {MAX_TEXT_LENGTH} characters.")

    if not text and audio:
        data = audio.file.read(MAX_AUDIO_BYTES + 1)
        if len(data) > MAX_AUDIO_BYTES:
            raise HTTPException(400, "The audio file is too large. Keep it under 30 seconds.")
        try:
            text = mission.transcribe((audio.filename, data, audio.content_type))
        except Exception as e:
            raise HTTPException(502, f"Speech recognition failed: {e}")
    if not text:
        raise HTTPException(400, "No command detected.")

    return run_mission(text)


def run_mission(pilot_text):
    telemetry, ack = mission.interpret(pilot_text)

    direction = telemetry.get("direction", "North-East")
    distance = telemetry.get("distance_meters", 1500)
    action = telemetry.get("action", "PATROL")
    sensor = telemetry.get("camera_sensor", "THERMAL_IR")
    altitude = telemetry.get("altitude_meters", 250)
    return {
        "transcript": pilot_text,
        "telemetry": telemetry,
        "summary": {
            "Status": telemetry.get("status", "ACTIVE"),
            "Action": action,
            "Heading": direction,
            "Distance": "—" if distance is None else f"{distance} m",
            "Sensor": sensor,
            "Radio reply": ack,
        },
        "reply_audio": mission.speak(ack),
        "radar": visuals.radar_map(direction, distance, action),
        "camera_before": visuals.camera_snapshot("EO_DAYLIGHT", 100, "NORTH", is_before=True),
        "camera_after": visuals.camera_snapshot(sensor, altitude, direction),
    }


@app.get("/")
def home():
    return FileResponse(PUBLIC / "index.html")


# Vercel serves public/ itself; this is for running on your own computer.
if not os.environ.get("VERCEL"):
    app.mount("/", StaticFiles(directory=PUBLIC))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, port=int(os.environ.get("PORT", 7860)))
