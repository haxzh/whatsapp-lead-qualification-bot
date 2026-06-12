from __future__ import annotations

from flask import Flask, jsonify, request, Response

from services.storage import LeadStorage
from utils.lead_classifier import classify_lead, normalize_business_type

app = Flask(__name__)

storage = LeadStorage()
user_sessions = {}

STEP_ASK_NAME = "ask_name"
STEP_ASK_BUSINESS_TYPE = "ask_business_type"
STEP_ASK_ORDERS = "ask_orders"
STEP_DONE = "done"
STEP_START = "start"

NAME_PROMPT = "Namaste! Aapka naam kya hai?"
BUSINESS_PROMPT = (
    "Aapka business type kya hai?\n\n"
    "1. Meesho Seller\n"
    "2. Amazon Seller\n"
    "3. Dono\n"
    "4. Naya Hai"
)
ORDERS_PROMPT = "Approx monthly orders kitne hain?"

VALIDATION_MESSAGE_BUSINESS = (
    "Kripya valid business type bhejiye.\n"
    "Accepted values: meesho seller, amazon seller, dono, naya hai."
)
VALIDATION_MESSAGE_ORDERS = "Kripya sirf numeric order count bhejiye, jaise 120 ya 650."
EMPTY_MESSAGE_RESPONSE = "Message blank hai. Kripya ek valid message bhejiye."
MISSING_USER_RESPONSE = "User ID missing hai. Kripya `user_id` bhejiye."
GENERIC_ERROR_RESPONSE = (
    "Kuch unexpected issue aaya. Kripya thodi der baad dobara try kijiye."
)


def get_session(user_id: str) -> dict:
    """Return an existing session or create a new one."""
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            "current_step": STEP_START,
            "name": None,
            "business_type": None,
            "orders": None,
        }
    return user_sessions[user_id]


def final_reply(tag: str, name: str) -> str:
    """Build the final qualification response."""
    return (
        f"Dhanyavaad {name}!\n\n"
        f"Aap {tag} Lead category mein aate hain."
        + (
            "\n\nHamari team jaldi aapse contact karegi."
            if tag == "HOT"
            else ""
        )
    )


def make_text_response(reply: str, status: int = 200):
    """Return a plain-text HTTP response so clients see real newlines.

    Using `text/plain` makes Postman and simple HTTP clients render
    newlines instead of showing escaped `\n` inside JSON.
    """
    return Response(reply, status=status, mimetype="text/plain")


@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        payload = request.get_json(silent=True) or {}
        user_id = payload.get("user_id")
        message = payload.get("message")

        if not user_id:
            return make_text_response(MISSING_USER_RESPONSE, 400)

        if message is None or str(message).strip() == "":
            return make_text_response(EMPTY_MESSAGE_RESPONSE, 400)

        incoming_message = str(message).strip()
        session = get_session(str(user_id))

        if session["current_step"] == STEP_START:
            session["current_step"] = STEP_ASK_NAME
            return make_text_response(NAME_PROMPT)

        if session["current_step"] == STEP_ASK_NAME:
            session["name"] = incoming_message
            session["current_step"] = STEP_ASK_BUSINESS_TYPE
            return make_text_response(BUSINESS_PROMPT)

        if session["current_step"] == STEP_ASK_BUSINESS_TYPE:
            normalized_type = normalize_business_type(incoming_message)
            if not normalized_type:
                return make_text_response(VALIDATION_MESSAGE_BUSINESS, 400)

            session["business_type"] = normalized_type
            session["current_step"] = STEP_ASK_ORDERS
            return make_text_response(ORDERS_PROMPT)

        if session["current_step"] == STEP_ASK_ORDERS:
            if not incoming_message.isdigit():
                return make_text_response(VALIDATION_MESSAGE_ORDERS, 400)

            orders = int(incoming_message)
            session["orders"] = orders
            name = session["name"] or ""
            business_type = session["business_type"] or ""
            tag = classify_lead(business_type, orders)

            storage.save_lead(
                name=name,
                business_type=business_type,
                monthly_orders=orders,
                tag=tag,
            )

            session["current_step"] = STEP_DONE
            reply = final_reply(tag, name)
            return make_text_response(reply)

        if session["current_step"] == STEP_DONE:
            return make_text_response(
                (
                    "Aapka lead already process ho chuka hai. "
                    "Naya lead start karna ho to alag user_id se bhejiye."
                )
            )

        session["current_step"] = STEP_ASK_NAME
        return make_text_response(NAME_PROMPT)

    except Exception:
        return make_text_response(GENERIC_ERROR_RESPONSE, 500)


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "WhatsApp Lead Bot is running."})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
