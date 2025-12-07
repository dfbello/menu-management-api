from db import menus_collection
from bson import ObjectId
from models.menu_schema import validate_menu


def create_menu(menu):
    validate_menu(menu)
    result = menus_collection.insert_one(menu)
    return str(result.inserted_id)


def get_menu(menu_id):
    menu = menus_collection.find_one({"_id": ObjectId(menu_id)})
    if not menu:
        return None
    menu["id"] = str(menu["_id"])
    del menu["_id"]
    return menu


def get_all_menus():
    menus = list(menus_collection.find())
    for menu in menus:
        menu["id"] = str(menu["_id"])
        del menu["_id"]
    return menus


def update_menu(menu_id, new_data):
    validate_menu(new_data)
    result = menus_collection.update_one(
        {"_id": ObjectId(menu_id)},
        {"$set": new_data}
    )
    return result.modified_count > 0


def delete_menu(menu_id):
    result = menus_collection.delete_one({"_id": ObjectId(menu_id)})
    return result.deleted_count > 0

