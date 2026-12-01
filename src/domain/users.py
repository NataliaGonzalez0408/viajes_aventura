import hashlib
import hmac
import os

from src.domain.validators import validate_email, validate_person_name


class User:
    """Represents a system user with secure password hashing and role management."""

    VALID_ROLES = ("admin", "client")

    def __init__(
        self,
        id: int | None,
        name: str,
        email: str,
        password_hash: str,
        role: str = "client",
    ):
        clean_role = role.strip().lower() if isinstance(role, str) else ""
        if clean_role not in self.VALID_ROLES:
            raise ValueError("El rol debe ser 'admin' o 'client'.")
        if not password_hash or not str(password_hash).strip():
            raise ValueError("El hash de contraseña no puede estar vacío.")

        self.id = id
        self.name = validate_person_name(name)
        self.email = self.normalize_email(email)
        self.password_hash = str(password_hash)
        self.role = clean_role

    @staticmethod
    def hash_password(plain_password: str) -> str:
        """Hashes a plain-text password using PBKDF2-HMAC-SHA256 with a random salt."""
        plain_password = User.validate_password(plain_password)
        salt = os.urandom(16)
        pwd_hash = hashlib.pbkdf2_hmac(
            "sha256", plain_password.encode("utf-8"), salt, 100_000
        )
        return f"{salt.hex()}${pwd_hash.hex()}"

    def verify_password(self, plain_password: str) -> bool:
        """Verifies a plain-text password against the stored salted hash."""
        try:
            salt_hex, hash_hex = self.password_hash.split("$")
            salt = bytes.fromhex(salt_hex)
            expected_hash = bytes.fromhex(hash_hex)

            new_hash = hashlib.pbkdf2_hmac(
                "sha256", plain_password.encode("utf-8"), salt, 100_000
            )
            return hmac.compare_digest(new_hash, expected_hash)
        except ValueError:
            return False

    def is_admin(self) -> bool:
        """Checks if the user has administrator privileges."""
        return self.role == "admin"

    def to_tuple(self) -> tuple:
        """Returns user attributes as a tuple for database insertion."""
        return (self.name, self.email, self.password_hash, self.role)

    @staticmethod
    def normalize_email(email: str) -> str:
        """Validates and normalizes an email address."""
        return validate_email(email)

    @staticmethod
    def validate_password(password: str) -> str:
        """Validates password length and allowed characters."""
        if not isinstance(password, str) or not password.strip():
            raise ValueError("La contraseña no puede estar vacía.")
        if " " in password or not (6 <= len(password) <= 64):
            raise ValueError("La contraseña debe tener entre 6 y 64 caracteres sin espacios.")
        if any(not ch.isprintable() for ch in password):
            raise ValueError("La contraseña contiene caracteres no permitidos.")
        return password