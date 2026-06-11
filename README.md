# Calendar Scheduler

A local CLI tool that lets you schedule Google Calendar events using natural language. Powered by the Anthropic API (Claude Haiku) for natural language parsing and the Google Calendar API for event creation.

## Example

```
What would you like to schedule? Dentist appointment next Monday at 10am for 45 minutes

Event: Dentist Appointment
Date: 2026-06-15
Time: 10:00
Length: 45 Minutes
Does this look correct? (y/n): y
Event created successfully!
```

## Requirements

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com)
- A Google account with Calendar access

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Christian-Silviu/calendar-scheduler.git
cd calendar-scheduler
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your Anthropic API key

Copy the example env file and add your key:

```bash
cp .env.example .env
```

Open `.env` and fill in your key:

```
ANTHROPIC_API_KEY=your-key-here
```

You can get an API key from [console.anthropic.com](https://console.anthropic.com).

### 5. Set up Google Calendar API

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and create a new project
2. Enable the **Google Calendar API** for your project
3. Go to **Credentials** → **Create Credentials** → **OAuth client ID**
4. Set the application type to **Desktop app**
5. Download the credentials file and rename it to `credentials.json`
6. Place `credentials.json` in the root of the project folder
7. Go to **OAuth consent screen** → **Audience** and add your Google account as a test user

### 6. Run the app

```bash
python main.py
```

The first time you run it, a browser window will open asking you to authorize access to your Google Calendar. After authorizing, a `token.json` file will be saved so you won't be prompted again.

## Project Structure

```
calendar-scheduler/
├── main.py              # Main application logic
├── requirements.txt     # Python dependencies
├── .env.example         # Template for environment variables
├── .env                 # Your API key (never committed)
├── credentials.json     # Google OAuth credentials (never committed)
└── token.json           # Google auth token, auto-generated (never committed)
```

## Notes

- Events are created on the primary calendar of whichever Google account you authorize
- Timezone is set to `America/Toronto` by default — change the `timeZone` field in `create_event()` in `main.py` if needed
- This tool runs entirely locally — no data is sent anywhere except directly to Anthropic and Google's APIs
