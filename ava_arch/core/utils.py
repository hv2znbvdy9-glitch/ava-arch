"""Shared validation helpers."""


def validate_text(text: str, *, maximum_length: int | None = None) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if maximum_length is not None and len(text) > maximum_length:
        raise ValueError(f"text must not exceed {maximum_length} characters")
    return text
