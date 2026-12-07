from src.domain.validators import InputCancelledError, clear_screen, pause_screen, read_email, read_password, read_person_name, safe_getpass, safe_input
from src.menus.admin_menu import show_admin_menu
from src.menus.client_menu import show_client_menu
from src.persistence.create_bd import create_tables
from src.persistence.seed_bd import seed_data
from src.services.authentication import authenticate, register_user

SEPARATOR = "========================================="


def initialize_system():
    create_tables()
    seed_data()


def handle_login() -> dict | None:
    clear_screen()
    print(SEPARATOR)
    print("   INICIAR SESIÓN")
    print(SEPARATOR)
    try:
        email = read_email("Email: ")
        password = safe_getpass("Contraseña: ")
        if password.strip().lower() == "cancelar":
            print("Inicio de sesión cancelado.")
            pause_screen()
            return None

        session = authenticate(email, password)
        if session is None:
            print("\n[Error]: Email o contraseña inválidos.")
            pause_screen()
            return None

        clear_screen()
        return session
    except (ValueError, InputCancelledError) as e:
        print(f"\n[Error]: {e}")
        pause_screen()
        return None
    except Exception as e:
        print(f"\n[Error inesperado]: {e}")
        pause_screen()
        return None


def handle_register():
    clear_screen()
    print(SEPARATOR)
    print("   REGISTRAR NUEVA CUENTA")
    print(SEPARATOR)
    try:
        name = read_person_name("Nombre Completo (Nombre y Apellido): ")
        email = read_email("Email: ")
        password = read_password("Contraseña (mínimo 6 caracteres): ")

        user_id = register_user(name, email, password)
        print(f"\nCuenta creada correctamente (ID: {user_id}). Ahora puedes iniciar sesión.")
    except (ValueError, InputCancelledError) as e:
        print(f"\n[Error de registro]: {e}")
    except Exception as e:
        print(f"\n[Error inesperado]: {e}")
    pause_screen()


def run_session_menu(session: dict):
    """Routes the authenticated user to the appropriate role-based menu."""
    role = session.get("role")
    try:
        clear_screen()
        if role == "admin":
            show_admin_menu(session)
        elif role == "client":
            show_client_menu(session)
        else:
            print("[Error]: Rol no reconocido. Cerrando sesión.")
            pause_screen()
    except (ValueError, PermissionError) as e:
        print(f"\n[Error]: {e}")
        pause_screen()
    except Exception as e:
        print(f"\n[Error inesperado]: {e}")
        pause_screen()


def main():
    initialize_system()
    running = True

    while running:
        try:
            clear_screen()
            print(SEPARATOR)
            print(" SISTEMA DE RESERVAS DE VIAJES AVENTURA  ")
            print(SEPARATOR)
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
                clear_screen()
                print("¡Hasta luego!")
                running = False
            else:
                print("\n[Error]: Opción inválida. Ingrese 1, 2 o 3.")
                pause_screen()
        except (KeyboardInterrupt, Exception) as e:
            print(f"\n[Aviso]: Acción o entrada bloqueada ({type(e).__name__}). El sistema continúa.")
            pause_screen()


if __name__ == "__main__":
    main()