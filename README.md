# VoiceWiZ

This project allows you to control your WIZ smart lights using natural language voice commands, processed locally by AI (Ollama).

## Features

- **Voice Activation**: Say "Casper" (configurable) followed by your command.
- **Natural Language**: Understands phrases like "turn the light red", "lower brightness", "night mode", "turn everything off".
- **Specific Control**: You can control individual lights by name (e.g. "bed light") or all at once.
- **Local Privacy**: All speech-to-text processing and command interpretation is done on your machine (no audio sent to the cloud).

## Requirements

- Python 3.x
- WIZ lights connected to the same WiFi network
- [Ollama](https://ollama.com/) installed and running
- Functional microphone

## Installation

1.  Clone or download this repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: On Linux you might need `sudo apt install portaudio19-dev` for the microphone.*
3.  Ensure you have the AI model downloaded (default is `llama3.2`, configurable):
    ```bash
    ollama pull llama3.2
    ```

## Configuration (`config.yaml`)

Create or edit the `config.yaml` file to define your lights and AI model:

```yaml
wiz_lights:
  luz_esquina: "192.168.0.121"
  luz_cama: "192.168.0.115"
  # ... add your lights here

settings:
  model_name: "llama3.2" # Or your preferred model (mistral, gemma, etc.)
  wake_word: "casper" # The word to activate the listener
```

## Usage

1.  Start the Ollama server in a terminal:
    ```bash
    ollama serve
    ```
2.  Run the main program:
    ```bash
    python main.py
    ```
3.  Wait for the message **"[ OK ] Ready"** (or Listo).
4.  Say "Casper" + your command.
    - _"Casper, turn all lights blue"_
    - _"Casper, turn off the bed light"_
    - _"Casper, lights at 50%"_
    - _"Casper, white"_
