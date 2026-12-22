# Secret Santa API

A FastAPI service for Secret Santa events. It supports user registration, email
verification with one-time passwords (OTPs), gift-preference forms, and question
retrieval.

## Requirements

- Python 3.10 or newer
- PostgreSQL database
- Gmail account with Gmail API OAuth credentials

## Setup

From the project directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root with the database, email, and JWT
settings:

```dotenv
DATABASE_USERNAME=your_database_user
DATABASE_PASSWORD=your_database_password
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=your_database_name
DRIVER=postgresql+psycopg

GMAIL_CLIENT_ID=your_oauth_client_id
GMAIL_CLIENT_SECRET=your_oauth_client_secret
GMAIL_REFRESH_TOKEN=your_oauth_refresh_token
EMAIL_FROM="Secret Santa <your-gmail-address@gmail.com>"

JWT_SECRET_KEY=replace-with-a-random-secret-at-least-32-bytes-long
HOST=0.0.0.0
PORT=9000
```

`JWT_SECRET_KEY` must be at least 32 bytes. Keep `.env` private and do not commit
real credentials. Enable the Gmail API in Google Cloud, create OAuth client
credentials, and authorize the Gmail account with the
`https://www.googleapis.com/auth/gmail.send` scope to obtain a refresh token.
Google's [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/)
can be used with your own OAuth client credentials. `EMAIL_FROM` must be the
authorized Gmail address or one of its configured send-as aliases. Set all
four email variables in your Render service's environment settings.

An OAuth consent screen configured for an external user type and "Testing"
publishes refresh tokens that expire after seven days when using Gmail scopes.
For continuous operation, configure the consent screen for production and
complete any Google verification required for your app.

## Run

```powershell
python -m uvicorn main:app --reload
```

By default, the API is available at `http://localhost:9000`. On startup, the
application creates its database tables and seeds the questions table if it is
empty. The API documentation is available at
`http://localhost:9000/api/v1/docs`; the OpenAPI schema is at
`http://localhost:9000/api/v1/openapi.json`.

An APScheduler job runs once per minute while the application is running and
marks expired OTPs inactive. OTP email delivery is queued as a FastAPI
background task, so the `/email-2fa` response does not wait for email delivery.
OTP verification codes expire after five minutes. Access tokens expire after
30 minutes.

## API

All endpoints use the `/api/v1` prefix.

| Method | Path | Purpose | Authentication |
| --- | --- | --- | --- |
| `POST` | `/users/register` | Register a user | No |
| `POST` | `/users/email-2fa` | Create an OTP and queue its email | No |
| `POST` | `/users/verify-email-2fa` | Verify an OTP and receive an access token | No |
| `GET` | `/questions/` | List active gift-preference questions | No |
| `POST` | `/form/submit` | Submit gift preferences | Bearer token |
| `POST` | `/form/modify` | Modify gift preferences | Bearer token |

### Register

`POST /api/v1/users/register`

```json
{
  "username": "santa_guest",
  "email": "guest@example.com"
}
```

### Request an email verification code

`POST /api/v1/users/email-2fa`

```json
{
  "email": "guest@example.com"
}
```

The response confirms the email was queued; it does not guarantee that SMTP
delivery succeeded. Delivery errors are logged by the background task.

### Verify the code

`POST /api/v1/users/verify-email-2fa`

```json
{
  "email": "guest@example.com",
  "code": "123456"
}
```

On success, the response contains an access token and the `bearer` token type.
Use that token for the form endpoints:

```http
Authorization: Bearer <access_token>
```

### List questions

`GET /api/v1/questions/`

Returns the active questions used to collect gift preferences.

### Submit or modify gift preferences

Both `POST /api/v1/form/submit` and `POST /api/v1/form/modify` accept a list of
question IDs and answers. An answer can be a string or a list of strings.

```json
{
  "responses": [
    {
      "question_id": "wishlist",
      "answer": "A good mystery novel"
    },
    {
      "question_id": "interests",
      "answer": ["Books & Reading", "Music"]
    }
  ]
}
```

## Tests

Run the test suite with:

```powershell
python -m unittest discover -s tests -v
```
