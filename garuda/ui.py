"""The Gradio screen."""

from pathlib import Path

import gradio as gr

from garuda import mission, visuals

PRESETS = {
    "Patrol north-east, 1500 m, thermal": "ड्रोन को उत्तर-पूर्व दिशा में 1500 मीटर ले जाओ और थर्मल कैमरा ऑन करो",
    "Return to base": "तत्काल सभी कार्य बंद कर बेस पर वापस आओ",
    "Surveillance at 300 m": "300 मीटर ऊंचाई पर चारों तरफ सर्विलांस शुरू करो और डे-लाइट कैमरा रखो",
}

HERO = """
<div class="hero">
  <span class="eyebrow">Voice-driven mission control · simulated</span>
  <h1>Garuda</h1>
  <p>Speak a command in Hindi, Hinglish or English.<br>
  Sarvam's models turn it into drone instructions and reply in Hindi.</p>
</div>
"""


def run_command(audio_file, typed_text):
    """Return the values for the seven outputs, in the order launch() lists them."""
    pilot_text = (typed_text or "").strip()
    if not pilot_text and audio_file:
        try:
            pilot_text = mission.transcribe(audio_file)
        except Exception as e:
            return f"Speech recognition failed: {e}", {}, None, "Command not sent.", None, None, None
    if not pilot_text:
        return "No command detected.", {}, None, "Standby...", None, None, None

    telemetry, ack = mission.interpret(pilot_text)
    audio_path = mission.speak(ack, str(visuals.OUTPUT_DIR / "radio_ack.wav"))

    direction = telemetry.get("direction", "North-East")
    distance = telemetry.get("distance_meters", 1500)
    action = telemetry.get("action", "PATROL")
    sensor = telemetry.get("camera_sensor", "THERMAL_IR")
    altitude = telemetry.get("altitude_meters", 250)
    summary = "\n".join([
        f"**Status** {telemetry.get('status', 'ACTIVE')}  ",
        f"**Action** {action}  ",
        f"**Heading** {direction} · **Distance** {distance} m  ",
        f"**Sensor** {sensor}  ",
        f"**Radio reply** {ack}",
    ])
    return (
        pilot_text,
        telemetry,
        audio_path,
        summary,
        visuals.radar_map(direction, distance, action),
        visuals.camera_snapshot("EO_DAYLIGHT", 100, "NORTH", is_before=True),
        visuals.camera_snapshot(sensor, altitude, direction),
    )


def build():
    with gr.Blocks(title="Garuda · UAV Mission Control") as demo:
        gr.HTML(HERO)
        with gr.Row(equal_height=False):
            with gr.Column(elem_classes="card"):
                gr.Markdown("## Command")
                audio_input = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Speak")
                text_input = gr.Textbox(label="Or type", placeholder=PRESETS["Patrol north-east, 1500 m, thermal"], lines=2)
                send = gr.Button("Send command", variant="primary")
                gr.Markdown("Try one")
                preset_buttons = [(gr.Button(name, size="sm"), command) for name, command in PRESETS.items()]
            with gr.Column(elem_classes="card"):
                gr.Markdown("## Response")
                transcript = gr.Textbox(label="Heard (Saaras v4)")
                summary = gr.Markdown("Waiting for a command.")
                reply_audio = gr.Audio(label="Radio reply (Bulbul v3)", autoplay=True)
                with gr.Accordion("Telemetry JSON (Sarvam 105B)", open=False):
                    telemetry = gr.JSON(show_label=False)

        with gr.Column(elem_classes="card"):
            gr.Markdown("## Simulated view")
            with gr.Row():
                radar = gr.Image(label="Radar and route", show_label=False, buttons=[])
                before = gr.Image(label="Camera before", show_label=False, buttons=[])
                after = gr.Image(label="Camera after", show_label=False, buttons=[])

        outputs = [transcript, telemetry, reply_audio, summary, radar, before, after]
        send.click(run_command, inputs=[audio_input, text_input], outputs=outputs)
        for button, command in preset_buttons:
            button.click(lambda command=command: run_command(None, command), outputs=outputs)
    return demo


def launch():
    theme = gr.themes.Base(
        font=[gr.themes.GoogleFont("Figtree"), "sans-serif"],
        neutral_hue="slate",
        primary_hue="indigo",
    )
    build().launch(
        theme=theme,
        css_paths=[Path(__file__).with_name("style.css")],
        head='<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap" rel="stylesheet">',
        js="() => document.body.classList.remove('dark')",
    )
