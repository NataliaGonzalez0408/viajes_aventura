import bcrypt

from src.domain.users import User
from src.persistence.users_dao import UsersDAO
from src.services.permissions import require_admin

MAX_BYTES_BCRYPT = 72


def create_hash(password: str) -> str:
    password = User.validate_password(password)
    password_bytes = password.encode("utf-8")

    if len(password_bytes) > MAX_BYTES_BCRYPT:
        raise ValueError("Un máximo de 72 bytes es permitido para la contraseña.")
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")


def register_user(name: str, email: str, password: str) -> int:
    """Public self-registration for standard clients."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("El nombre de usuario no puede estar vacío.")

    normalized_email = User.normalize_email(email)
    dao = UsersDAO()
    if dao.get_by_email(normalized_email) is not None:
        raise ValueError("Ya existe una cuenta con este correo electrónico.")

    saved_hash = create_hash(password)

    user = User(
        id=None,
        name=clean_name,
        email=normalized_email,
        password_hash=saved_hash,
        role="client",
    )

    saved_user = dao.create(user)
    return saved_user.id


def create_user_by_admin(
    current_session: dict,
    name: str,
    email: str,
    password: str,
    role: str = "client",
) -> int:
    """Admin-only user creation allowing custom role assignment (e.g., 'admin' or 'client')."""
    require_admin(current_session)

    clean_name = name.strip()
    if not clean_name:
        raise ValueError("El nombre de usuario no puede estar vacío.")

    normalized_email = User.normalize_email(email)
    dao = UsersDAO()
    if dao.get_by_email(normalized_email) is not None:
        raise ValueError(f"Un usuario con el correo '{normalized_email}' ya existe.")

    saved_hash = create_hash(password)

    user = User(
        id=None,
        name=clean_name,
        email=normalized_email,
        password_hash=saved_hash,
        role=role,
    )

    saved_user = dao.create(user)
    return saved_user.id


def authenticate(email: str, password: str) -> dict | None:
    normalized_email = User.normalize_email(email)
    if not isinstance(password, str):
        return None

    password_bytes = password.encode("utf-8")
    if not 0 < len(password_bytes) <= MAX_BYTES_BCRYPT:
        return None

    dao = UsersDAO()
    account = dao.get_by_email(normalized_email)
    if account is None:
        return None

    if not bcrypt.checkpw(password_bytes, account.password_hash.encode("utf-8")):
        return None

    return {
        "id": account.id,
        "name": account.name,
        "email": account.email,
        "role": account.role,
    }




def list_users(session: dict) -> list[User]:
    """Returns all registered users for administrators."""
    require_admin(session)
    dao = UsersDAO()
    return dao.get_all()


def update_user_by_admin(
    current_session: dict,
    user_id: int,
    name: str,
    email: str,
    role: str,
) -> User:
    """Updates a user's name, email, and role."""
    require_admin(current_session)

    dao = UsersDAO()
    existing_user = dao.get_by_id(user_id)
    if existing_user is None:
        raise ValueError(f"User with ID {user_id} does not exist.")

    clean_name = name.strip()
    if not clean_name:
        raise ValueError("User name cannot be empty.")

    clean_role = role.strip().lower()
    if clean_role not in ("admin", "client"):
        raise ValueError("Role must be 'admin' or 'client'.")

    normalized_email = User.normalize_email(email)
    duplicate = dao.get_by_email(normalized_email)
    if duplicate is not None and duplicate.id != user_id:
        raise ValueError(f"Another user already uses email '{normalized_email}'.")

    existing_user.name = clean_name
    existing_user.email = normalized_email
    existing_user.role = clean_role
    return dao.update(existing_user)


def delete_user_by_admin(current_session: dict, user_id: int) -> None:
    """Deletes a user if they are not the active admin and have no reservations."""
    require_admin(current_session)

    if current_session.get("id") == user_id:
        raise ValueError("You cannot delete your own active administrator account.")

    dao = UsersDAO()
    if dao.get_by_id(user_id) is None:
        raise ValueError(f"User with ID {user_id} does not exist.")

    if dao.has_reservations(user_id):
        raise ValueError("Cannot delete a user who has registered reservations.")

    dao.delete(user_id)