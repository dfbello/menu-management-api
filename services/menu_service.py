from db import menus_collection, menus_versions_collection
from bson import ObjectId
from models.menu_schema import validate_menu
from datetime import datetime
import json


def _increment_version(major_change=False):
    """
    Incrementa la versión según el tipo de cambio.
    major_change=True → incrementa x, reinicia z a 0 (ej: 1.2 → 2.0)
    major_change=False → incrementa z (ej: 1.2 → 1.3)
    """
    def increment(current_version):
        if current_version is None:
            return "1.0"
        parts = current_version.split(".")
        x, z = int(parts[0]), int(parts[1])
        
        if major_change:
            x += 1
            z = 0
        else:
            z += 1
        
        return f"{x}.{z}"
    
    return increment


def _compare_items(old_items, new_items):
    """
    Compara dos listas de items y retorna:
    - 'structural' si hay cambios en cantidad de items
    - 'characteristics' si solo hay cambios en precios/propiedades
    - 'none' si no hay cambios
    """
    if len(old_items) != len(new_items):
        return "structural"
    
    # Crear diccionarios de items por nombre para comparar
    old_dict = {item["name"]: item for item in old_items}
    new_dict = {item["name"]: item for item in new_items}
    
    # Verificar si los nombres de items son los mismos
    if set(old_dict.keys()) != set(new_dict.keys()):
        return "structural"
    
    # Comparar características de cada item
    for name in old_dict.keys():
        old_item = old_dict[name]
        new_item = new_dict[name]
        
        # Usar JSON para comparar (ignora orden de arrays en Python)
        old_json = json.dumps(old_item, sort_keys=True, default=str)
        new_json = json.dumps(new_item, sort_keys=True, default=str)
        
        if old_json != new_json:
            return "characteristics"
    
    return "none"


def _save_menu_version(menu_id, menu_data, version):
    """
    Guarda una versión específica del menú en menus_versions.
    """
    version_doc = {
        "menu_id": menu_id,
        "version": version,
        **menu_data,
        "created_at": datetime.utcnow(),
        "created_by": "system"
    }
    menus_versions_collection.insert_one(version_doc)


def create_menu(menu):
    validate_menu(menu)
    
    # Agregar versión inicial
    menu["version"] = "1.0"
    
    result = menus_collection.insert_one(menu)
    menu_id = str(result.inserted_id)
    
    # Guardar la versión inicial en el historial
    _save_menu_version(ObjectId(menu_id), menu, "1.0")
    
    return menu_id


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


def get_menu_history(menu_id):
    """
    Retorna el historial completo de versiones de un menú.
    """
    try:
        versions = list(menus_versions_collection.find(
            {"menu_id": ObjectId(menu_id)},
            {"_id": 0}
        ).sort("created_at", 1))
        
        return versions
    except Exception as e:
        return []


def get_menu_version(menu_id, version):
    """
    Retorna una versión específica de un menú.
    """
    try:
        version_doc = menus_versions_collection.find_one(
            {"menu_id": ObjectId(menu_id), "version": version},
            {"_id": 0}
        )
        if version_doc:
            return version_doc
        return None
    except Exception as e:
        return None


def update_menu(menu_id, new_data):
    validate_menu(new_data)
    
    # Obtener el menú actual
    current_menu = menus_collection.find_one({"_id": ObjectId(menu_id)})
    if not current_menu:
        return False
    
    # Determinar el tipo de cambio
    change_type = _compare_items(current_menu.get("items", []), new_data.get("items", []))
    
    # Calcular nueva versión
    increment_fn = _increment_version(major_change=(change_type == "structural"))
    new_version = increment_fn(current_menu.get("version", "1.0"))
    
    # Agregar la nueva versión a los datos
    new_data["version"] = new_version
    
    # Actualizar el menú actual en BD
    result = menus_collection.update_one(
        {"_id": ObjectId(menu_id)},
        {"$set": new_data}
    )
    
    # Guardar la nueva versión en el historial
    if result.modified_count > 0:
        _save_menu_version(ObjectId(menu_id), new_data, new_version)
    
    return result.modified_count > 0


def delete_menu(menu_id):
    result = menus_collection.delete_one({"_id": ObjectId(menu_id)})
    return result.deleted_count > 0

