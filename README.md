# Garuda – Voice-Driven UAV Mission Control Prototype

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

The underlying speech recognition, language-model and text-to-speech capabilities are provided by Sarvam AI's models and APIs. The Garuda concept, application design, prompt structure, telemetry schema, visualisation logic and Gradio interface were implemented by our team for this prototype.

## System Architecture and Workflow

### 1. Voice Input and Speech Recognition

Users provide voice commands through a microphone or by uploading an audio file in the Gradio interface. Sarvam Saaras v3 (`saaras:v3`) transcribes the audio into text.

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

Sarvam's Text-to-Speech API generates a Hindi voice acknowledgement from the model's response. The generated audio is displayed in the Gradio interface.

### 5. Visualisation

The application generates:

- Radar-style mission trajectory maps.
- Before-and-after camera visualisations.
- Mission telemetry and HUD-style status information.

> **Important technical distinction:** The radar maps and camera snapshots are programmatically generated visualisations built with NumPy and Matplotlib. They are **not** actual live UAV feeds, real GPS tracking data or physical camera footage. The prototype does not communicate with physical UAV hardware or flight controllers. It interprets voice commands, generates simulated telemetry and visualises the resulting mission parameters.

## Technology Stack

- Python
- Sarvam AI Python SDK
- Sarvam Saaras v3
- Sarvam 105B Conversations
- Sarvam Text-to-Speech API
- Gradio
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
- Interactive Gradio interface.

## Repository Structure

| File | Description |
|---|---|
| `garuda_uav_mission_control.ipynb` | Complete project implementation |
| `README.md` | Project documentation |
| `requirements.txt` | Python dependencies |

## Installation and Usage

1. Clone the repository:

   ```bash
   git clone https://github.com/kc-yuvraj/garuda-uav-mission-control.git
   cd garuda-uav-mission-control
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Obtain a Sarvam API key.

4. Configure the API key using the `SARVAM_API_KEY` environment variable before running the notebook. For example:

   ```bash
   # Linux / macOS
   export SARVAM_API_KEY="your-sarvam-api-key"
   ```

   ```powershell
   # Windows PowerShell
   $env:SARVAM_API_KEY = "your-sarvam-api-key"
   ```

   The notebook uses a placeholder value when `SARVAM_API_KEY` is not set, so a real key is required for API calls to succeed.

5. Open `garuda_uav_mission_control.ipynb` in Jupyter or Google Colab.

6. Execute the cells to launch the Gradio interface.

> **Security note:** Never commit actual API keys or credentials to GitHub. Keep secrets in environment variables or a local secrets manager.

## Project Scope and Limitations

- This is a rapid prototype developed within approximately one hour.
- It demonstrates API integration, multilingual interaction and structured command interpretation.
- The visual outputs are simulated.
- No actual UAV hardware integration or autonomous flight control has been implemented.

## Future Improvements

Potential directions for future work include:

- Integration with simulated UAV environments.
- More robust command validation.
- Improved telemetry visualisation.
- Better error handling and fallback mechanisms.
- Expansion of multilingual voice interaction.

These improvements have not been implemented in the current prototype.
