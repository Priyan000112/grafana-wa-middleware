from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

FONNTE_TOKEN = "7pgEcE3BbD3D6zNpRvre"
WA_TARGET = "120363408495988372@g.us"

def format_message(payload):
    alerts = payload.get("alerts", [])
    messages = []
    for alert in alerts:
        status = alert.get("status", "").upper()
        name = alert.get("labels", {}).get("alertname", "Unknown")
        instance = alert.get("labels", {}).get("instance", "-")
        summary = alert.get("annotations", {}).get("summary", "-")
        description = alert.get("annotations", {}).get("description", "-")
        starts_at = alert.get("startsAt", "-")
        dashboard_url = alert.get("generatorURL", "-")

        icon = "🚨" if status == "FIRING" else "✅"
        msg = (
            f"{icon} *ALERT {status}*\n"
            f"📌 Alert: {name}\n"
            f"🖥️ Host: {instance}\n"
            f"📝 Summary: {summary}\n"
            f"🔍 Detail: {description}\n"
            f"⏰ Time: {starts_at}\n"
            f"🔗 {dashboard_url}"
        )
        messages.append(msg)
    return "\n\n".join(messages)

@app.route("/webhook", methods=["POST"])
def webhook():
    payload = request.json
    message = format_message(payload)
    resp = requests.post(
        "https://api.fonnte.com/send",
        headers={"Authorization": FONNTE_TOKEN},
        data={"target": WA_TARGET, "message": message}
    )
    return jsonify({"status": "ok", "fonnte": resp.json()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
