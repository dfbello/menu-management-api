from db import menus_collection, menus_versions_collection
from bson import ObjectId
from models.menu_schema import validate_menu
from datetime import datetime
from decimal import Decimal, InvalidOperation, getcontext
import json

# Precisión suficiente para sumar 0.1 repetidamente sin errores inesperados
getcontext().prec = 6


def _increment_version(major_change=False):
    """
    Incrementa la versión según el tipo de cambio.
    major_change=True → incrementa x, reinicia z a 0 (ej: 1.2 → 2.0)
    major_change=False → incrementa z (ej: 1.2 → 1.3)
    """
    def increment(current_version):
        """
        Incrementa la versión tratándola como número decimal con un solo decimal.
        major_change=True -> suma 1.0
        major_change=False -> suma 0.1
        Retorna un Decimal.
        """
        # Valor por defecto
        if current_version is None:
            current = Decimal('1.0')
        else:
            try:
                # Usar str() para evitar problemas de precisión con float
                current = Decimal(str(current_version))
            except (InvalidOperation, ValueError):
                current = Decimal('1.0')

        if major_change:
            new = current + Decimal('1.0')
        else:
            new = current + Decimal('0.1')

        # Normalizar a un decimal con 1 lugar
        new = new.quantize(Decimal('0.1'))
        return new
    
    return increment


def _compare_items(old_items, new_items):
    """
    Compara dos listas de items y retorna:
    - 'structural' si hay cambios en cantidad de items
    - 'characteristics' si solo hay cambios en precios/propiedades
    - 'none' si no hay cambios
    """
    # If counts differ, check if it's truly structural (added/removed items)
    if len(old_items) != len(new_items):
        # normalize names and compare sets to avoid false positives due to casing/whitespace
        old_names = { (item.get("name") or "").strip().lower() for item in old_items }
        new_names = { (item.get("name") or "").strip().lower() for item in new_items }
        if old_names != new_names:
            return "structural"
        # same names but different lengths (unlikely) -> structural
        return "structural"

    # Crear diccionarios de items por nombre normalizado
    def name_key(item):
        return (item.get("name") or "").strip().lower()

    old_dict = { name_key(item): item for item in old_items }
    new_dict = { name_key(item): item for item in new_items }

    # Verificar si los nombres de items son los mismos
    if set(old_dict.keys()) != set(new_dict.keys()):
        return "structural"

    # Función para normalizar un item para comparación profunda
    def _normalize_item_for_cmp(item):
        if not isinstance(item, dict):
            return item
        itm = {}
        for k, v in item.items():
            if isinstance(v, list):
                # Normalizar elementos a strings y ordenar para evitar orden-dependencia
                try:
                    normalized_list = [json.dumps(x, sort_keys=True, default=str) if isinstance(x, dict) else str(x).strip().lower() for x in v]
                    normalized_list.sort()
                    itm[k] = normalized_list
                except Exception:
                    itm[k] = v
            elif isinstance(v, dict):
                # Recursively normalize
                itm[k] = _normalize_item_for_cmp(v)
            else:
                itm[k] = str(v).strip().lower() if v is not None else v
        return itm

    # Comparar características de cada item
    for name in old_dict.keys():
        old_item = _normalize_item_for_cmp(old_dict[name])
        new_item = _normalize_item_for_cmp(new_dict[name])

        old_json = json.dumps(old_item, sort_keys=True, default=str)
        new_json = json.dumps(new_item, sort_keys=True, default=str)

        if old_json != new_json:
            return "characteristics"

    return "none"


def _save_menu_version(menu_id, menu_data, version):
    """
    Guarda una versión específica del menú en menus_versions.
    """
    # version puede ser Decimal/float/string. Guardaremos version como float
    try:
        version_dec = Decimal(str(version))
    except Exception:
        version_dec = Decimal('1.0')

    version_dec = version_dec.quantize(Decimal('0.1'))
    version_float = float(version_dec)

    # Convertir menu_id a string si es ObjectId para consistencia
    menu_id_str = str(menu_id) if isinstance(menu_id, ObjectId) else menu_id
    
    version_doc = {
        "menu_id": menu_id_str,
        "version": version_float,
        "items": menu_data.get("items", []),
        "client_id": menu_data.get("client_id"),
        "franchise_id": menu_data.get("franchise_id"),
        "locale": menu_data.get("locale"),
        "created_at": datetime.utcnow(),
        "created_by": "system"
    }
    menus_versions_collection.insert_one(version_doc)


def create_menu(menu):
    validate_menu(menu)
    # Agregar versión inicial
    menu["version"] = float(Decimal('1.0'))
    
    result = menus_collection.insert_one(menu)
    menu_id = str(result.inserted_id)
    
    # Guardar la versión inicial en el historial
    _save_menu_version(menu_id, menu, Decimal('1.0'))
    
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
        menu_id_str = str(menu_id) if isinstance(menu_id, ObjectId) else menu_id
        versions = list(menus_versions_collection.find(
            {"menu_id": menu_id_str},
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
        menu_id_str = str(menu_id) if isinstance(menu_id, ObjectId) else menu_id
        
        # Intentar castear el parámetro de version a float
        try:
            version_float = float(version)
        except Exception:
            return None

        version_doc = menus_versions_collection.find_one(
            {"menu_id": menu_id_str, "version": version_float},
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
    
    # Calcular nueva versión (retorna Decimal)
    increment_fn = _increment_version(major_change=(change_type == "structural"))
    current_version = current_menu.get("version", Decimal('1.0'))
    new_version_dec = increment_fn(current_version)
    # Guardar como float
    new_data["version"] = float(new_version_dec)
    
    # Actualizar el menú actual en BD
    result = menus_collection.update_one(
        {"_id": ObjectId(menu_id)},
        {"$set": new_data}
    )
    
    # Guardar la nueva versión en el historial
    if result.modified_count > 0:
        _save_menu_version(menu_id, new_data, new_version_dec)
    
    return result.modified_count > 0


def delete_menu(menu_id):
    result = menus_collection.delete_one({"_id": ObjectId(menu_id)})
    return result.deleted_count > 0

