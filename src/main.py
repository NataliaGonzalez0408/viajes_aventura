from src.domain.validators import InputCancelledError, read_email, read_password, read_person_name, safe_getpass, safe_input
from src.menus.admin_menu import show_admin_menu
from src.menus.client_menu import show_client_menu
from src.persistence.create_bd import create_tables
from src.persistence.seed_bd import seed_data
from src.services.authentication import authenticate, register_user


def initialize_system():
    create_tables()
    seed_data()


def handle_login() -> dict | None:
    print("\n--- INICIAR SESIÓN ---")
    try:
        email = read_email("Email: ")
        password = safe_getpass("Contraseña: ")
        if password.strip().lower() == "cancelar":
            print("Inicio de sesión cancelado.")
            return None

        session = authenticate(email, password)
        if session is None:
            print("[Error]: Email o contraseña inválidos.")
            return None

        print(f"\n¡Bienvenido/a, {session['name']} ({session['role']})!")
        return session
    except (ValueError, InputCancelledError) as e:
        print(f"[Error]: {e}")
        return None
    except Exception as e:
        print(f"[Error inesperado]: {e}")
        return None


def handle_register():
    print("\n--- REGISTRAR NUEVA CUENTA ---")
    try:
        name = read_person_name("Nombre Completo (Nombre y Apellido): ")
        email = read_email("Email: ")
        password = read_password("Contraseña (mínimo 6 caracteres): ")

        user_id = register_user(name, email, password)
        print(f"Cuenta creada correctamente (ID: {user_id}). Ahora puedes iniciar sesión.")
    except (ValueError, InputCancelledError) as e:
        print(f"[Error de registro]: {e}")
    except Exception as e:
        print(f"[Error inesperado]: {e}")


def run_session_menu(session: dict):
    """Routes the authenticated user to the appropriate role-based menu."""
    role = session.get("role")
    try:
        if role == "admin":
            show_admin_menu(session)
        elif role == "client":
            show_client_menu(session)
        else:
            print("[Error]: Rol no reconocido. Cerrando sesión.")
    except (ValueError, PermissionError) as e:
        print(f"\n[Error]: {e}")
    except Exception as e:
        print(f"\n[Error inesperado]: {e}")


def main():
    initialize_system()
    running = True

    while running:
        try:
            print("\n=======================================")
            print(" SISTEMA DE RESERVAS DE VIAJES AVENTURA  ")
            print("=========================================")
            print("1. Iniciar sesión")
            print("2. Registrar")
            print("3. Salir")

            option = safe_input("Seleccione una opción: ").strip()

            if option == "1":
                session = handle_login()
                if session:
                    run_session_menu(session)
            elif option == "2":
                handle_register()
            elif option == "3":
                print("¡Hasta luego!")
                running = False
            else:
                print("[Error]: Opción inválida. Ingrese 1, 2 o 3.")
        except (KeyboardInterrupt, Exception) as e:
            print(f"\n[Aviso]: Acción o entrada bloqueada ({type(e).__name__}). El sistema continúa.")


if __name__ == "__main__":
    main()