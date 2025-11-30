def validate_menu(menu):
    required_fields = ["client_id", "franchise_id", "locale", "items"]

    for field in required_fields:
        if field not in menu:
            raise ValueError(f"Missing required field: {field}")

    if not isinstance(menu["items"], list):
        raise ValueError("'items' must be a list")

    return True

