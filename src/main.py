import getpass

from src.menus.admin_menu import show_admin_menu
from src.menus.client_menu import show_client_menu
from src.persistence.create_bd import create_tables
from src.persistence.seed_bd import seed_data
from src.services.authentication import authenticate, register_user


def initialize_system():
    create_tables()
    seed_data()


def handle_login() -> dict | None:
    print("\n--- INICIAR SESION ---")
    email = input("Email: ").strip()
    password = getpass.getpass("Contraseña: ")

    session = authenticate(email, password)
    if session is None:
        print("Email o contraseña inválidos.")
        return None

    print(f"\nBienvenido, {session['name']} ({session['role']})!")
    return session


def handle_register():
    print("\n--- REGISTRAR NUEVA CUENTA ---")
    name = input("Nombre Completo: ").strip()
    email = input("Email: ").strip()
    password = getpass.getpass("Contraseña : ")

    try:
        user_id = register_user(name, email, password)
        print(f"Cuenta creada correctamente (ID: {user_id}). Ahora puedes iniciar sesión.")
    except ValueError as e:
        print(f"Error de registro: {e}")


def run_session_menu(session: dict):
    """Routes the authenticated user to the appropriate role-based menu."""
    role = session.get("role")
    if role == "admin":
        show_admin_menu(session)
    elif role == "client":
        show_client_menu(session)
    else:
        print("Rol no reconocido. Cerrando sesión.")


def main():
    initialize_system()
    running = True

    while running:
        print("\n==============================")
        print("   SISTEMA DE RESERVAS DE VIAJES AVENTURA")
        print("==============================")
        print("1. Iniciar sesión")
        print("2. Registrar")
        print("3. Salir")

        option = input("Seleccione una opción: ").strip()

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
            print("Opción inválida. Por favor, intente de nuevo.")

if __name__ == "__main__":
    main()            