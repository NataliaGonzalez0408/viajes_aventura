import getpass

from src.services.authentication import authenticate, register_user

def show_login_menu() -> dict | None:
    """Shows the login/registration menu and returns an active session dict or None on exit."""
    while True:
        print("\n====================================")
        print("       VIAJES AVENTURA - ACCESO")
        print("====================================")
        print("1. Iniciar sesion")
        print("2. Registrarse (Cliente)")
        print("3. Salir")

        option = input("Seleccione una opcion: ").strip()

        try:
            if option == "1":
                email = input("Email: ").strip()
                password = getpass.getpass("Contraseña: ")
                session = authenticate(email, password)
                if session:
                    print(f"BIENVENIDO, {session['name']} ({session['role']}).")
                    return session
                print("Correo o contraseña inválidos.")
            elif option == "2":
                name = input("Nombre completo: ").strip()
                email = input("Email: ").strip()
                password = getpass.getpass("Contraseña: ")
                register_user(name, email, password)
                print("Cuenta de cliente registrada exitosamente. Ahora puedes iniciar sesion.")
            elif option == "3":
                print("Saliendo de la aplicacion...")
                return None
            else:
                print("Opcion invalida. Por favor, intente de nuevo.")
        except ValueError as e:
            print(f"\n[Error]: {e}")