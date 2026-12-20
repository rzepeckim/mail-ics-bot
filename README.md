# Mail-ICS Bot

#### An automated service that monitors a Gmail inbox, extracts event details using the Groq AI API, and replies with an `.ics` calendar file.


![Mail-ICS Bot Demo](assets/demo.gif) 
---

## Features

- **Automated**: Continuously checks a Gmail account for new, unread emails.
- **AI-Powered**: Uses a Large Language Model to parse event details from natural language.
- **Standardized**: Generates universally compatible `.ics` iCalendar files.
- **Containerized**: Includes a `Dockerfile` for easy, dependency-free deployment.
- **Secure**: Manages all credentials via a `.env` file.

---

## Setup

1.  **Clone the repository and create your configuration file:**
    ```bash
    git clone https://github.com/rzepeckim/mail-ics-bot.git
    cd mail-ics-bot
    cp .env.example .env
    ```

2.  **Edit the `.env` file with your credentials:**
    - `EMAIL`: Your full Gmail address.
    - `PASSWORD`: A **Google App Password** (not your regular password).
    - `GROQ_API_KEY`: Your API key from the [Groq Console](https://console.groq.com/).
    - `CHECK_INTERVAL` (optional): Polling interval in seconds, default `60`.

---

## Running the Application

### Using Docker (Recommended)

```bash
# 1. Build the image
docker build -t mail-ics-bot .

# 2. Run the container
docker run --rm --env-file .env mail-ics-bot
```

---

## How it works

1. The bot polls the Gmail inbox over IMAP for unread messages.
2. The message text is sent to the Groq API (`llama-3.3-70b-versatile`), which extracts the event details.
3. An `.ics` file is generated from those details.
4. The bot replies to the sender over SMTP with the `.ics` attached.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `EMAIL` | yes | | Gmail address the bot monitors and replies from |
| `PASSWORD` | yes | | Google App Password |
| `GROQ_API_KEY` | yes | | Groq API key |
| `CHECK_INTERVAL` | no | `60` | Seconds between inbox checks |

## Limitations

- Works with Gmail only (`imap.gmail.com`, `smtp.gmail.com`).
- Event extraction depends on an external LLM, so results can be wrong for ambiguous messages; check the attached event before relying on it.
- Email content is sent to the Groq API.
