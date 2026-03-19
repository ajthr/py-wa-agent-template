# Manual Setup Guide

This guide walks you through configuring the **Meta WhatsApp Cloud API** so the bot can receive and send WhatsApp messages.

---

## 1. Create a Meta Developer Account

1. Go to [developers.facebook.com](https://developers.facebook.com/) and log in (or create an account).
2. Enable **Two-Factor Authentication** on your Facebook account (required).
3. Accept the Meta Developer Terms.

---

## 2. Create a Meta App

1. From the [Meta App Dashboard](https://developers.facebook.com/apps/), click **Create App**.
2. Under **Use cases**, select **"Connect with customers through WhatsApp"**.
3. Click **Next**, give your app a name (e.g. `AMD WA Bot`), and select your Business Account.
4. Click **Create App**. The WhatsApp product will be added automatically.

---

## 3. Configure WhatsApp API

1. In the left sidebar navigate to **WhatsApp → API Setup**.
2. You will see:
   - **Temporary Access Token** — valid for 24 hours; fine for initial testing.
   - **Phone Number ID** — copy this; it goes into `WHATSAPP_PHONE_NUMBER_ID` in your `.env`.
3. Under **To**, add a recipient phone number (your personal WhatsApp number) and verify it via the code Meta sends.
4. Click **Send Message** to confirm the test number works.

### Getting a Permanent Token

> The temporary token expires in 24 hours. For production:

1. Go to [Business Settings → System Users](https://business.facebook.com/settings/system-users).
2. Create a new **System User** (Admin role).
3. Click **Generate New Token**, select your app, and enable these permissions:
   - `whatsapp_business_management`
   - `whatsapp_business_messaging`
4. Copy the generated token → paste it as `WHATSAPP_API_TOKEN` in your `.env`.

---

## 4. Set Up the Webhook

1. In the left sidebar navigate to **WhatsApp → Configuration**.
2. Under **Webhook**, click **Edit**.
3. Enter:
   - **Callback URL**: Your public HTTPS URL + `/webhook`
     (e.g. `https://abc123.ngrok-free.app/webhook`)
   - **Verify Token**: The exact string you set as `WEBHOOK_VERIFY_TOKEN` in your `.env`.
4. Click **Verify and Save**.
5. Under **Webhook Fields**, subscribe to **`messages`**.

---

## 5. Expose Localhost with ngrok (Development)

During local development, Meta needs a publicly reachable HTTPS URL.

### Install ngrok

```bash
# macOS
brew install ngrok

# Windows (winget)
winget install ngrok

# Or download from https://ngrok.com/download
```

### Run ngrok

```bash
ngrok http 8000
```

Copy the `https://xxxx.ngrok-free.app` URL and use it as the **Callback URL** in Step 4.

> **Note:** Every time you restart ngrok, you get a new URL and must update the webhook in Meta Dashboard.

---

## 6. Fill in Your `.env` File

```bash
cp .env.example .env
```

Open `.env` and fill in:

| Variable | Where to Get It |
|---|---|
| `WHATSAPP_API_TOKEN` | Step 3 (temporary) or Step 3 → Permanent Token section |
| `WHATSAPP_PHONE_NUMBER_ID` | Step 3 — API Setup page |
| `WEBHOOK_VERIFY_TOKEN` | Choose any secret string (must match Step 4) |

---

## 7. Start the Bot & Test

### Option A — Local (Poetry)

```bash
poetry install
poetry run uvicorn app.main:app --reload
```

### Option B — Docker

```bash
docker-compose up --build -d
```

### Verify

```bash
curl http://localhost:8000/health
# → {"status":"ok"}
```

Send a WhatsApp message to the test phone number. The bot should reply with:

> You said: _your message_

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Webhook verification fails | Ensure `WEBHOOK_VERIFY_TOKEN` in `.env` matches the Meta Dashboard value |
| Bot doesn't reply | Check container logs: `docker-compose logs -f` |
| `401 Unauthorized` from Meta API | Your access token has expired — generate a new one (see Step 3) |
| ngrok URL changed | Update the Callback URL in Meta Dashboard (Step 4) |
