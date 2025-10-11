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
    git clone [https://github.com/your-username/mail-ics-bot.git](https://github.com/your-username/mail-ics-bot.git)
    cd mail-ics-bot
    cp .env.example .env
    ```

2.  **Edit the `.env` file with your credentials:**
    - `EMAIL`: Your full Gmail address.
    - `PASSWORD`: A **Google App Password** (not your regular password).
    - `GROQ_API_KEY`: Your API key from the [Groq Console](https://console.groq.com/).

---

## Running the Application

### Using Docker (Recommended)

```bash
# 1. Build the image
docker build -t mail-ics-bot .

# 2. Run the container
docker run --rm --env-file .env mail-ics-bot