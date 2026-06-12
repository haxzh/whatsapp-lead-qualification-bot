# WhatsApp Lead Qualification Bot (Mock Version)

## 1. Project Overview

This project is a Flask-based mock WhatsApp lead qualification bot. It simulates incoming WhatsApp messages through a webhook endpoint and maintains a separate conversation state for each `user_id`.

The bot asks for the user's name, business type, and monthly orders, then classifies the lead as `HOT`, `WARM`, or `COLD`.

## 2. Features

- Flask webhook API at `POST /webhook`
- Per-user conversation state using an in-memory `user_sessions` dictionary
- Name collection step
- Business type validation
- Monthly orders numeric validation
- Lead qualification logic
- Google Sheets storage using `gspread` when credentials are available
- Automatic CSV fallback when Google Sheets credentials are not available
- Auto-creates `leads.csv` if it is missing
- Beginner-friendly, modular, and PEP8-oriented code structure

## 3. Installation Steps

### Prerequisites

- Python 3.10 or higher
- pip

### Install dependencies

```bash
pip install -r requirements.txt
```

### Optional Google Sheets setup

If you want Google Sheets storage, set these environment variables:

- `GOOGLE_SHEET_ID`
- `GOOGLE_SERVICE_ACCOUNT_FILE` or `GOOGLE_SERVICE_ACCOUNT_JSON`

If credentials are not available, the app automatically stores leads in `leads.csv`.

## 4. Run Instructions

```bash
python app.py
```

The server will run on:

```text
http://127.0.0.1:5000
```

## 5. Sample API Requests

### Step 1: Ask for name

Request:

```bash
curl -X POST http://127.0.0.1:5000/webhook ^
  -H "Content-Type: application/json" ^
  -d "{\"user_id\":\"123\",\"message\":\"Hi\"}"
```

Response:

```json
{
  "reply": "Namaste! Aapka naam kya hai?"
}
```

### Step 2: Send name

Request:

```json
{
  "user_id": "123",
  "message": "Harsh"
}
```

Response:

```json
{
  "reply": "Aapka business type kya hai?\n\n1. Meesho Seller\n2. Amazon Seller\n3. Dono\n4. Naya Hai"
}
```

### Step 3: Send business type

Request:

```json
{
  "user_id": "123",
  "message": "Amazon Seller"
}
```

Response:

```json
{
  "reply": "Approx monthly orders kitne hain?"
}
```

### Step 4: Send monthly orders

Request:

```json
{
  "user_id": "123",
  "message": "650"
}
```

Response:

```json
{
  "reply": "Dhanyavaad Harsh!\n\nAap HOT Lead category mein aate hain.\n\nHamari team jaldi aapse contact karegi."
}
```

## 6. Sample Responses

### HOT Lead

```json
{
  "reply": "Dhanyavaad Harsh!\n\nAap HOT Lead category mein aate hain.\n\nHamari team jaldi aapse contact karegi."
}
```

### WARM Lead

```json
{
  "reply": "Dhanyavaad Rohit!\n\nAap WARM Lead category mein aate hain."
}
```

### COLD Lead

```json
{
  "reply": "Dhanyavaad Aman!\n\nAap COLD Lead category mein aate hain."
}
```

## 7. Lead Qualification Rules

- If business type is `Naya Hai`, lead tag is `COLD`
- Otherwise, if monthly orders are greater than or equal to `500`, lead tag is `HOT`
- Otherwise, lead tag is `WARM`

## Postman Examples

### HOT Lead Example

Request:

```json
{
  "user_id": "hot_123",
  "message": "Harsh"
}
```

Response:

```json
{
  "reply": "Aapka business type kya hai?\n\n1. Meesho Seller\n2. Amazon Seller\n3. Dono\n4. Naya Hai"
}
```

Next request:

```json
{
  "user_id": "hot_123",
  "message": "Amazon Seller"
}
```

Response:

```json
{
  "reply": "Approx monthly orders kitne hain?"
}
```

Next request:

```json
{
  "user_id": "hot_123",
  "message": "650"
}
```

Response:

```json
{
  "reply": "Dhanyavaad Harsh!\n\nAap HOT Lead category mein aate hain.\n\nHamari team jaldi aapse contact karegi."
}
```

### WARM Lead Example

Next request:

```json
{
  "user_id": "warm_123",
  "message": "Rohit"
}
```

```json
{
  "user_id": "warm_123",
  "message": "Meesho Seller"
}
```

```json
{
  "user_id": "warm_123",
  "message": "120"
}
```

Final response:

```json
{
  "reply": "Dhanyavaad Rohit!\n\nAap WARM Lead category mein aate hain."
}
```

### COLD Lead Example

Next request:

```json
{
  "user_id": "cold_123",
  "message": "Aman"
}
```

```json
{
  "user_id": "cold_123",
  "message": "Naya Hai"
}
```

```json
{
  "user_id": "cold_123",
  "message": "0"
}
```

Final response:

```json
{
  "reply": "Dhanyavaad Aman!\n\nAap COLD Lead category mein aate hain."
}
```

## Sample Test Data

### Lead 1

- Name: Harsh
- Business Type: Amazon Seller
- Orders: 650
- Expected Tag: HOT

### Lead 2

- Name: Rohit
- Business Type: Meesho Seller
- Orders: 120
- Expected Tag: WARM

### Lead 3

- Name: Aman
- Business Type: Naya Hai
- Orders: 0
- Expected Tag: COLD

## Error Handling

The API returns friendly Hinglish messages for:

- Empty messages
- Invalid business type
- Non-numeric order count
- Missing `user_id`
- Unexpected errors

## Notes

- Conversation state is stored in memory, so it resets when the server restarts.
- CSV storage is the default fallback and writes to `leads.csv`.
