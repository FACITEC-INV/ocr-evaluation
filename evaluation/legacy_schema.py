"""Read historical Spanish CSV headers using the English application schema."""

LEGACY_FIELDS = {
    "archivo": "filename",
    "apellidos": "surnames",
    "nombres": "given_names",
    "fecha_nacimiento": "date_of_birth",
    "lugar_nacimiento": "place_of_birth",
    "fecha_vencimiento": "expiration_date",
    "sexo": "sex",
    "numero_documento": "document_number",
}


def english_columns(frame):
    """Normalize legacy headers, rejecting ambiguous mixed-schema input."""
    aliases = {**LEGACY_FIELDS,
               **{"EMA_" + old: "EMA_" + new for old, new in LEGACY_FIELDS.items()}}
    renames = {old: new for old, new in aliases.items() if old in frame.columns}
    collisions = set(renames.values()) & set(frame.columns)
    if collisions:
        raise ValueError(f"Ambiguous legacy and English columns: {sorted(collisions)}")
    return frame.rename(columns=renames)
