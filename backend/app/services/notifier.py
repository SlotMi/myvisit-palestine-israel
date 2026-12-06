"""Telegram notification helper."""

import httpx


async def send_telegram_alert(bot_token: str, chat_id: str, text: str) -> bool:
    """Send a Telegram message if bot_token and chat_id are configured."""
    if not bot_token or not chat_id:
        return False
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"})
            return resp.status_code == 200
    except Exception:
        return False
