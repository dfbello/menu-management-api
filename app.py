from flask import Flask, request, jsonify
from services.menu_service import create_menu, get_menu, get_all_menus, update_menu, delete_menu, get_menu_history, get_menu_version
from services.publisher import publish_menu

app = Flask(__name__)


@app.post("/menus")
def create():
    data = request.get_json()
    try:
        menu_id = create_menu(data)
        return jsonify({"menu_id": menu_id}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.get("/menus")
def list_all():
    menus = get_all_menus()
    return jsonify(menus), 200


@app.get("/menus/<menu_id>")
def retrieve(menu_id):
    menu = get_menu(menu_id)
    if not menu:
        return jsonify({"error": "Not found"}), 404
    return jsonify(menu)


@app.put("/menus/<menu_id>")
def update(menu_id):
    data = request.get_json()
    try:
        ok = update_menu(menu_id, data)
        if not ok:
            return jsonify({"error": "Not found"}), 404
        return jsonify({"updated": True})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.delete("/menus/<menu_id>")
def delete(menu_id):
    ok = delete_menu(menu_id)
    if not ok:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"deleted": True})


@app.get("/menus/<menu_id>/history")
def menu_history(menu_id):
    history = get_menu_history(menu_id)
    if not history:
        return jsonify({"error": "No history found for this menu"}), 404
    return jsonify(history), 200


@app.get("/menus/<menu_id>/versions/<version>")
def menu_version(menu_id, version):
    version_doc = get_menu_version(menu_id, version)
    if not version_doc:
        return jsonify({"error": "Version not found"}), 404
    version_doc["id"] = menu_id
    return jsonify(version_doc), 200


@app.post("/menus/<menu_id>/publish")
def publish(menu_id):
    menu = get_menu(menu_id)
    if not menu:
        return jsonify({"error": "Not found"}), 404

    prediction_param = request.args.get("prediction")
    if prediction_param is None:
        return jsonify({"error": "Missing 'prediction' parameter"}), 400
    
    prediction = prediction_param.lower() == "true"
    result = publish_menu(menu, prediction)
    return jsonify(result)

if __name__ == "__main__":
    app.run(port=6000, debug=True)
