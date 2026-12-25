# Garuda – Voice-Driven UAV Mission Control Prototype

**Live demo: https://garuda-voice-pilot.vercel.app**

## Project Overview

Garuda is a voice-driven UAV mission-control prototype that uses Sarvam AI's multilingual speech and language models to interpret pilot commands and generate structured mission telemetry.

The prototype accepts voice commands in Hindi, Hinglish or English and processes them into structured JSON containing mission parameters such as:

- Requested action
- Direction
- Distance
- Altitude
- Camera sensor mode
- Command status
- Hindi voice acknowledgement

> **Naming note:** Garuda is a name independently chosen by our team for this prototype. It is not an official Sarvam AI model, product or project.

## Development Context

This project was developed during a hands-on AI model introduction and rapid-prototyping session hosted by Sarvam at IIT (BHU) Varanasi.

During the session:

- Sarvam introduced its AI models and APIs to participating students.
- Participants were provided API access and approximately one hour to build an application using those models.
- Our team independently conceived the Garuda idea and made the architectural, design and implementation decisions.
- The resulting prototypes were subsequently reviewed by the hosts.

The underlying speech recognition, language-model and text-to-speech capabilities are provided by Sarvam AI's models and APIs. The Garuda concept, application design, prompt structure, telemetry schema, visualisation logic and web page were implemented by our team for this prototype.

## Team

Built together by [Naman](https://github.com/zldyck34) and [Yuvraj Choudhary](https://github.com/kc-yuvraj). The original repository is [kc-yuvraj/garuda-uav-mission-control](https://github.com/kc-yuvraj/garuda-uav-mission-control).

## System Architecture and Workflow

### 1. Voice Input and Speech Recognition

Users provide voice commands through a microphone or by uploading an audio file in the web page. Sarvam Saaras v4 (`saaras:v4`) transcribes the audio into text.

### 2. Command Understanding

The transcribed command is passed to Sarvam's `sarvam-105b-conversations` model. A structured system prompt guides the model to interpret the pilot command and generate a JSON object containing the mission parameters.

### 3. Structured Telemetry

The generated JSON includes:

- **Action:** requested mission action.
- **Direction:** requested or current heading.
- **Distance:** requested distance in metres.
- **Altitude:** requested altitude in metres.
- **Camera sensor:** requested sensor mode.
- **Status:** command status.
- **Hindi voice acknowledgement:** a Hindi acknowledgement sentence suitable for radio feedback.

### 4. Voice Feedback

Sarvam's Bulbul v3 (`bulbul:v3`) generates a Hindi voice acknowledgement from the model's response. The generated audio is displayed in the web page.

### 5. Visualisation

The application generates:

- Radar-style mission trajectory maps.
- Before-and-after camera visualisations.
- Mission telemetry and HUD-style status information.

> **Important technical distinction:** The radar maps and camera snapshots are programmatically generated visualisations built with NumPy and Matplotlib. They are **not** actual live UAV feeds, real GPS tracking data or physical camera footage. The prototype does not communicate with physical UAV hardware or flight controllers. It interprets voice commands, generates simulated telemetry and visualises the resulting mission parameters.

## Technology Stack

- Python
- Sarvam AI Python SDK
- Sarvam Saaras v4
- Sarvam 105B Conversations
- Sarvam Text-to-Speech API
- FastAPI, HTML, CSS and JavaScript
- NumPy
- Matplotlib

## Key Features

- Multilingual voice command interface.
- Speech recognition and natural-language command interpretation.
- Structured JSON telemetry generation.
- Hindi voice acknowledgements.
- Radar-style trajectory visualisation.
- Simulated camera snapshots.
- Preset mission commands.
- Interactive web page.

## Repository Structure

```
app.py              web server
garuda/
  mission.py        the Sarvam calls: speech to text, command, spoken reply
  visuals.py        radar map and camera pictures (simulated)
public/
  index.html        the page
  style.css         the look
  script.js         recording, sending and showing results
requirements.txt    Python packages
.env.example        template for your API key
```

## Installation and Usage

```bash
git clone https://github.com/zldyck34/Garuda-uav-mission-control.git
cd Garuda-uav-mission-control
pip install -r requirements.txt
```

Get a key at [dashboard.sarvam.ai](https://dashboard.sarvam.ai), copy `.env.example` to `.env` and paste the key after `SARVAM_API_KEY=`. Then:

```bash
python app.py
```

Open http://localhost:7860.

## Deploying

Import the repository at [vercel.com/new](https://vercel.com/new) and add `SARVAM_API_KEY` as an environment variable. Anyone who opens the site uses that key's credits.

## Project Scope and Limitations

- This is a rapid prototype developed within approximately one hour.
- It demonstrates API integration, multilingual interaction and structured command interpretation.
- The visual outputs are simulated.
- No actual UAV hardware integration or autonomous flight control has been implemented.
