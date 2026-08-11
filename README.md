# JARVIS AI Assistant (Foundation)

A modular, clean Python foundation for your personal JARVIS AI Assistant.

## Project Structure

```
jarvis/
├── .env                  # Local environment configuration
├── .env.example          # Environment template
├── .gitignore            # Git ignore file for Python
├── requirements.txt      # Dependencies
├── README.md             # Project documentation
└── app/
    ├── __init__.py
    ├── main.py           # CLI Entry Point
    ├── core/             # AI Brain & Configuration
    │   ├── __init__.py
    │   ├── config.py
    │   └── brain.py
    ├── tools/            # Tool Framework (Registry for capabilities)
    │   ├── __init__.py
    │   └── registry.py
    ├── memory/           # Conversation Memory Management
    │   ├── __init__.py
    │   └── manager.py
    └── voice/            # Voice Interface Hooks (Placeholder)
        ├── __init__.py
        └── engine.py
```

## How to Run

### 1. Requirements
Ensure Python 3.10+ is installed.

### 2. (Optional) Configure `.env`
Edit `.env` to configure your API keys and provider:
```ini
JARVIS_PROVIDER=mock # Options: mock, openai
JARVIS_API_KEY=your_key_here
```

### 3. Run JARVIS
From the project root directory, run:

```bash
python app/main.py
```

### Terminal Commands
Inside JARVIS terminal session:
- `/help` - View available commands
- `/status` - View current settings and system status
- `/clear` - Clear short-term conversation context
- `/exit` - Exit assistant
