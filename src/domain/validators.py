from datetime import datetime
import getpass
import re
import os 

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$")
PERSON_NAME_REGEX = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:\s+[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+){1,4}$")
PLACE_TEXT_REGEX = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\s.,'-]{3,160}$")
PHONE_REGEX = re.compile(r"^\+?[\d\s()-]{8,18}$")

VOWELS = set("aeiouáéíóúüAEIOUÁÉÍÓÚÜyY")
STRICT_VOWELS = set("aeiouáéíóúüAEIOUÁÉÍÓÚÜ")

FORBIDDEN_CODE_TOKENS = (
    ";", "--", "/*", "*/", "<", ">", "{", "}", "[", "]", "=", "$",
    "#", "@", "*", "/", "\\", "%", "|", "^", "~", "`", "_", "(", ")",
    "\"", "\x00", "\x1b",
)

FORBIDDEN_INJECTION_PATTERNS = (
    "drop table", "select *", "insert into", "delete from", "update ",
    "script", "alert(", "import ", "exec(", "eval(", "print(", "lambda ",
    "' or ", "'--", "';",
)

KEYBOARD_PATTERNS = (
    "qwer", "wert", "erty", "rtyu", "tyui", "yuio", "uiop",
    "asdf", "sdfg", "dfgh", "fghj", "ghjk", "hjkl", "jklñ",
    "zxcv", "xcvb", "cvbn", "vbnm", "fdsa", "lkjh", "poiu", "mnbv",
)

IMPOSSIBLE_CLUSTERS = (
    "bfv", "fvr", "vbg", "bgf", "djf", "jfv", "fvn", "tvg",
    "ghtu", "dfg", "fgh", "ghj", "hjk", "zxc", "xcv", "cvb", "vbn",
)

ALLOWED_SHORT_WORDS = {
    "de", "del", "la", "las", "lo", "los", "el", "en",
    "y", "e", "o", "u", "a", "al", "san", "sta",
    "mar", "sol", "luz", "paz", "rio", "río", "sur",
    "ana", "eva", "leo", "noa", "mia", "mía", "lia", "lía",
    "eli", "max", "sam", "tom", "bob", "dan", "ben", "jon",
    "ian", "roy", "ray", "guy", "kim", "lee", "tim", "jim",
    "joe", "ken", "ted", "ned", "hal", "sal", "val", "mel",
    "gil", "pol", "pau", "jan", "nil", "kai", "zoe", "zoé",
    "ada", "ida", "ema", "ina", "isa", "via", "vía", "spa",
}

VALID_2_LETTER_WORDS = {
    "de", "la", "el", "en", "al", "lo", "un", "su", "mi", "tu",
    "se", "me", "te", "le", "no", "si", "sí", "ya", "va", "ve",
    "vi", "yo", "fe", "té", "es", "os", "ha", "he", "ni",
    "in", "on", "at", "to", "of", "by", "as", "is", "it", "or",
    "an", "up", "we", "be", "do", "go", "so", "my", "us", "if", "ok",
}

VALID_3_LETTER_VCC = {
    "and", "end", "old", "art", "ask", "arm", "ant", "act", "add",
    "all", "app", "apt", "arc", "ash", "egg", "elf", "elk", "elm",
    "err", "ill", "imp", "ink", "inn", "irk", "odd", "off", "opt",
    "orb", "urn",
}


class InputCancelledError(ValueError):
    """Se lanza cuando el usuario escribe 'cancelar'."""


def _has_forbidden_code_or_control(text: str) -> bool:
    if any(not ch.isprintable() for ch in text):
        return True
    lowered = text.lower()
    if any(token in lowered for token in FORBIDDEN_CODE_TOKENS):
        return True
    return any(pattern in lowered for pattern in FORBIDDEN_INJECTION_PATTERNS)


def _has_invalid_letter_patterns(letters: str) -> bool:
    if not any(ch in STRICT_VOWELS for ch in letters) and "y" not in letters:
        return True
    if re.search(r"(.)\1\1", letters) or re.search(r"(.{2})\1\1", letters):
        return True
    if any(pattern in letters for pattern in KEYBOARD_PATTERNS):
        return True
    return any(cluster in letters for cluster in IMPOSSIBLE_CLUSTERS)


def _has_invalid_letter_structure(letters: str) -> bool:
    vowel_count = sum(1 for ch in letters if ch in VOWELS)
    if len(letters) >= 5 and (vowel_count / len(letters)) < 0.22:
        return True
    if re.search(r"[^aeiouáéíóúüy]{5,}", letters) or re.search(r"[aeiouáéíóúüy]{4,}", letters):
        return True
    if len(letters) == 3:
        v0, v1, v2 = letters[0] in VOWELS, letters[1] in VOWELS, letters[2] in VOWELS
        if not v0 and not v1 and not v2:
            return True
        if v0 and not v1 and not v2:
            return letters not in VALID_3_LETTER_VCC
    return False


def is_gibberish_word(word: str) -> bool:
    """Bloquea palabras aleatorias como 'bfvribrifvbgf', 'frughtughtuvg', 'esd' o 'asdfgh'."""
    letters = "".join(ch for ch in word.lower() if ch.isalpha())
    if not letters or letters in ALLOWED_SHORT_WORDS:
        return False
    if len(letters) < 2:
        return True
    if len(letters) == 2:
        return letters not in VALID_2_LETTER_WORDS
    return _has_invalid_letter_patterns(letters) or _has_invalid_letter_structure(letters)


def validate_positive_id(value: int, label: str = "El ID") -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not (1 <= value <= 999_999_999):
        raise ValueError(f"{label} debe ser un número entero válido mayor a 0.")
    return value


def validate_person_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("El nombre completo es obligatorio.")

    cleaned = " ".join(name.strip().split())
    if _has_forbidden_code_or_control(cleaned) or not PERSON_NAME_REGEX.match(cleaned):
        raise ValueError("El nombre solo puede contener letras y espacios (Nombre y Apellido).")

    words = cleaned.split(" ")
    if len(words) < 2:
        raise ValueError("Debe ingresar nombre y apellido reales (ej. 'Juan Pérez').")

    if any(is_gibberish_word(w) for w in words):
        raise ValueError(f"El nombre '{cleaned}' no es válido. No ingrese texto aleatorio.")

    return cleaned


def validate_descriptive_text(text: str, field_label: str = "El texto", min_length: int = 3) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{field_label} es obligatorio.")

    cleaned = " ".join(text.strip().split())
    if len(cleaned) < min_length:
        raise ValueError(f"{field_label} debe tener al menos {min_length} caracteres.")

    if _has_forbidden_code_or_control(cleaned) or not PLACE_TEXT_REGEX.match(cleaned):
        raise ValueError(f"{field_label} contiene caracteres o códigos no permitidos.")

    alpha_words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", cleaned)
    if not alpha_words or sum(len(w) for w in alpha_words) < 3:
        raise ValueError(f"{field_label} debe contener palabras reales con letras.")

    if any(is_gibberish_word(w) for w in alpha_words):
        raise ValueError(f"{field_label} contiene texto aleatorio inválido ('{cleaned}').")

    return cleaned


def validate_email(email: str) -> str:
    if not isinstance(email, str) or not email.strip():
        raise ValueError("El correo electrónico es obligatorio.")

    cleaned = email.strip().lower()
    if any(not ch.isprintable() for ch in cleaned) or not EMAIL_REGEX.match(cleaned):
        raise ValueError("Correo electrónico inválido. Ejemplo: usuario@dominio.com.")

    local_part, domain_part = cleaned.split("@", 1)
    local_alpha = re.findall(r"[a-z]+", local_part)
    if len(local_part) < 3 or not local_alpha:
        raise ValueError("El nombre de usuario del correo debe contener letras válidas.")

    if any(is_gibberish_word(part) for part in local_alpha):
        raise ValueError("El correo electrónico contiene texto aleatorio no válido.")

    domain_main = domain_part.split(".")[0]
    domain_alpha = re.findall(r"[a-z]+", domain_main)
    if len(domain_main) < 2 or not domain_alpha or any(is_gibberish_word(part) for part in domain_alpha):
        raise ValueError("El dominio del correo electrónico no es válido.")

    return cleaned


def validate_phone(phone: str) -> str:
    if not isinstance(phone, str) or not phone.strip():
        raise ValueError("El teléfono de contacto es obligatorio.")

    cleaned = phone.strip()
    if any(not ch.isprintable() for ch in cleaned) or not PHONE_REGEX.match(cleaned):
        raise ValueError("Teléfono inválido. Use solo números y '+' (ej. +56912345678).")

    digits = "".join(ch for ch in cleaned if ch.isdigit())
    if not (8 <= len(digits) <= 15):
        raise ValueError("El teléfono debe tener entre 8 y 15 dígitos.")

    if len(set(digits)) == 1 or digits in ("12345678", "123456789", "87654321", "012345678"):
        raise ValueError("Ingrese un número de teléfono real.")

    return cleaned


def validate_age(age: int) -> int:
    if isinstance(age, bool) or not isinstance(age, int) or not (0 <= age <= 120):
        raise ValueError("La edad debe ser un número entero entre 0 y 120.")
    return age


def validate_date_str(date_str: str, label: str = "La fecha") -> str:
    if not isinstance(date_str, str) or not date_str.strip():
        raise ValueError(f"{label} es obligatoria.")
    cleaned = date_str.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", cleaned):
        raise ValueError(f"{label} debe tener el formato YYYY-MM-DD (ej. 2026-12-20).")
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"{label} no existe en el calendario.") from exc
    if not (2020 <= parsed.year <= 2100):
        raise ValueError(f"{label} debe estar entre los años 2020 y 2100.")
    return cleaned


def safe_input(prompt: str) -> str:
    while True:
        try:
            raw = input(prompt)
            if any(not ch.isprintable() for ch in raw):
                print("[Error]: Se detectaron caracteres de control no permitidos. Intente de nuevo.")
                continue
            return raw
        except (KeyboardInterrupt, EOFError):
            print("\n[Aviso]: Acción bloqueada. Use la opción de salir o escriba 'cancelar'.")
        except UnicodeDecodeError:
            print("\n[Error]: Codificación de caracteres inválida. Intente de nuevo.")


def safe_getpass(prompt: str) -> str:
    while True:
        try:
            raw = getpass.getpass(prompt)
            if any(not ch.isprintable() for ch in raw):
                print("[Error]: Caracteres no permitidos en la contraseña.")
                continue
            return raw
        except (KeyboardInterrupt, EOFError):
            print("\n[Aviso]: Acción bloqueada. Escriba 'cancelar' si desea volver.")
        except UnicodeDecodeError:
            print("\n[Error]: Codificación de caracteres inválida.")
            
def clear_screen() -> None:
    """Clears the console completely so previous login or menu output is not visible."""
    os.system("cls" if os.name == "nt" else "clear")
    print("\033[H\033[2J\033[3J", end="", flush=True)


def pause_screen(message: str = "\nPresione Enter para continuar...") -> None:
    """Pauses execution until the user presses Enter before clearing and returning to the menu."""
    safe_input(message)                       
            
def _check_cancel(raw_value: str) -> str:
    cleaned = raw_value.strip()
    if cleaned.lower() == "cancelar":
        raise InputCancelledError("Operación cancelada por el usuario.")
    return cleaned


def read_person_name(prompt: str) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt))
        try:
            return validate_person_name(raw)
        except ValueError as e:
            print(f"[Error]: {e} (o escriba 'cancelar').")


def read_descriptive_text(prompt: str, field_label: str = "El texto", min_length: int = 3) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt))
        try:
            return validate_descriptive_text(raw, field_label=field_label, min_length=min_length)
        except ValueError as e:
            print(f"[Error]: {e} (o escriba 'cancelar').")


def read_email(prompt: str) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt))
        try:
            return validate_email(raw)
        except ValueError as e:
            print(f"[Error]: {e} (o escriba 'cancelar').")


def read_phone(prompt: str) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt))
        try:
            return validate_phone(raw)
        except ValueError as e:
            print(f"[Error]: {e} (o escriba 'cancelar').")


def read_positive_int(prompt: str) -> int:
    while True:
        raw = _check_cancel(safe_input(prompt))
        if not re.match(r"^[1-9]\d{0,8}$", raw):
            print("[Error]: Debe ingresar un número entero válido mayor a 0 (o escriba 'cancelar').")
            continue
        return int(raw)


def read_non_negative_int(prompt: str) -> int:
    while True:
        raw = _check_cancel(safe_input(prompt))
        if not re.match(r"^\d{1,9}$", raw):
            print("[Error]: Debe ingresar un número entero mayor o igual a 0 (o escriba 'cancelar').")
            continue
        return int(raw)


def read_int_range(prompt: str, min_val: int, max_val: int) -> int:
    while True:
        raw = _check_cancel(safe_input(prompt))
        if not re.match(r"^\d{1,4}$", raw):
            print(f"[Error]: Ingrese un número entero entre {min_val} y {max_val} (o escriba 'cancelar').")
            continue
        number = int(raw)
        if not (min_val <= number <= max_val):
            print(f"[Error]: El valor debe estar entre {min_val} y {max_val} (o escriba 'cancelar').")
            continue
        return number


def read_non_negative_float(prompt: str) -> float:
    while True:
        raw = _check_cancel(safe_input(prompt)).replace(",", ".")
        if not re.match(r"^\d{1,9}(\.\d{1,2})?$", raw):
            print("[Error]: Debe ingresar un monto numérico válido mayor o igual a 0 (o escriba 'cancelar').")
            continue
        return float(raw)


def read_date(prompt: str) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt))
        try:
            return validate_date_str(raw, label="La fecha")
        except ValueError as e:
            print(f"[Error]: {e} (o escriba 'cancelar').")


def read_password(prompt: str) -> str:
    while True:
        raw = safe_getpass(prompt)
        if raw.strip().lower() == "cancelar":
            raise InputCancelledError("Operación cancelada por el usuario.")
        if " " in raw or not (6 <= len(raw) <= 64):
            print("[Error]: La contraseña debe tener entre 6 y 64 caracteres sin espacios (o escriba 'cancelar').")
            continue
        return raw


def read_role(prompt: str, allow_default: bool = False) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt)).lower()
        if allow_default and raw == "":
            return "client"
        if raw in ("admin", "client"):
            return raw
        print("[Error]: Rol inválido. Escriba 'admin' o 'client' (o escriba 'cancelar').")


def read_status(prompt: str) -> str:
    while True:
        raw = _check_cancel(safe_input(prompt)).lower()
        status_map = {
            "confirmado": "confirmed",
            "cancelado": "cancelled",
        }
        status = status_map.get(raw, raw)
        if status in ("confirmed", "cancelled"):
            return status
        print("[Error]: Estado inválido. Escriba 'confirmed' o 'cancelled' (o escriba 'cancelar').")