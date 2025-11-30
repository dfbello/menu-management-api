import requests
import config

def publish_menu(menu):
    payload = {"menu": menu}

    try:
        r = requests.post(config.PREDICTION_API_URL, json=payload, timeout=5)
        return {"status": "sent", "prediction_api_response": r.json()}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

