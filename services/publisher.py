import requests
import config

def publish_menu(menu, prediction: bool):
    payload = {"menu": menu}
    url = config.PREDICTION_API_URL if prediction else config.NLU_API_URL

    try:
        r = requests.post(url, json=payload, timeout=5)
        return {"status": "sent", "api_response": r.json()}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

