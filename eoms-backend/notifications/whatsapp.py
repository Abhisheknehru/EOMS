"""
Meta Cloud API (WhatsApp Business API) service.

One-time setup (~20 minutes):
  1. Go to https://developers.facebook.com → My Apps → Create App → Business → WhatsApp
  2. In WhatsApp > Getting Started you'll see:
       - Temporary access token  (use this for testing; create a System User token for production)
       - Test phone number + Phone Number ID  (Meta gives you a free test number)
  3. Add up to 5 recipient numbers for testing (they'll get a confirmation SMS from Meta)
  4. Copy Phone Number ID and access token to .env

For production (any number, no opt-in needed): submit a message template for Meta approval
(takes ~24 h). For development the test number + verified recipients work immediately.
"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

GRAPH_API_VERSION = "v20.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"


def _normalize_phone(phone: str) -> str:
    """Strip non-digits; prepend 91 (India) for 10-digit numbers."""
    digits = "".join(c for c in phone if c.isdigit())
    if len(digits) == 10:
        digits = "91" + digits
    return digits


def send_whatsapp(phone: str, message: str) -> bool:
    """
    Send a WhatsApp text message via Meta Cloud API.
    Works immediately for verified test recipients.
    For production with any number, use an approved template instead.
    Returns True on success.
    """
    token = getattr(settings, "WHATSAPP_TOKEN", "")
    phone_number_id = getattr(settings, "WHATSAPP_PHONE_NUMBER_ID", "")

    if not token or not phone_number_id:
        logger.warning("WhatsApp skipped — WHATSAPP_TOKEN or WHATSAPP_PHONE_NUMBER_ID not set")
        return False

    if not phone:
        logger.warning("WhatsApp skipped — no phone number provided")
        return False

    to = _normalize_phone(phone)
    url = f"{GRAPH_BASE}/{phone_number_id}/messages"

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message},
    }

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=15,
        )
        data = response.json()
        if response.status_code == 200 and data.get("messages"):
            logger.info("WhatsApp sent to %s via Meta Cloud API", to)
            return True
        logger.error("Meta Cloud API error %s: %s", response.status_code, data)
        return False
    except requests.RequestException as exc:
        logger.error("Meta Cloud API request failed: %s", exc)
        return False


def build_assignment_message(employee_name: str, project_code: str, project_name: str,
                              role: str, start_date, end_date, allocation: int) -> str:
    return (
        f"\U0001f4cb *Project Assignment — EOMS*\n\n"
        f"Hello {employee_name},\n\n"
        f"You have been assigned to a new project:\n\n"
        f"\U0001f3d7️ *Project:* {project_code} — {project_name}\n"
        f"\U0001f464 *Your Role:* {role}\n"
        f"\U0001f4c5 *Start Date:* {start_date}\n"
        f"\U0001f4c5 *Deadline:* {end_date}\n"
        f"\U0001f4ca *Allocation:* {allocation}%\n\n"
        f"Please log in to EOMS for full details."
    )
