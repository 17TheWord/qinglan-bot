def normalize_url(value: str) -> str:
    value = value.strip()
    if not value:
        return ""
    if "://" in value:
        return value
    return f"https://{value}"
