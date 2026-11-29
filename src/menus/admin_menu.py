import getpass
from src.services.authentication import create_user_by_admin
from src.services.destination_service import create_destination, list_destinations
from src.services.package_service import assign_destination_to_package, create_package, list_packages
from src.services.permissions import require_admin
from src.services.reservation_service import list_all_reservations, update_reservation_status

def show_admin_menu(session: dict):
    require_admin(session)

    while True:
        print("\n====================================")
        print(f"   PANEL DE ADMINISTRACIÓN - {session['name']}")
        print("====================================")
        print("1. Administrar Destinos (Crear / Listar)")
        print("2. Administrar Paquetes (Crear / Listar)")
        print("3. Asignar Destino a un Paquete")
        print("4. Ver Todas las Reservas")
        print("5. Actualizar Estado de Reserva")
        print("6. Crear Nuevo Usuario (Admin / Client)")
        print("7. Cerrar sesión")

        option = input("Seleccione una opcion: ").strip()

        try:
            if option == "1":
                _manage_destinations(session)
            elif option == "2":
                _manage_packages(session)
            elif option == "3":
                _assign_destination(session)
            elif option == "4":
                _view_all_reservations(session)
            elif option == "5":
                _update_reservation(session)
            elif option == "6":
                _create_user(session)
            elif option == "7":
                print("Cerrando sesión...")
                break
            else:
                print("Opcion invalida. Por favor, intente de nuevo.")
        except (ValueError, PermissionError) as e:
            print(f"\n[Error]: {e}")


def _manage_destinations(session: dict):
    print("\n--- DESTINOS ---")
    print("1. Listar todos los destinos")
    print("2. Agregar nuevo destino")
    sub = input("Elija una opcion: ").strip()

    if sub == "1":
        destinations = list_destinations()
        if not destinations:
            print("No hay destinos registrados.")
        for d in destinations:
            print(f"[{d.id}] {d.name} - {d.description}")
    elif sub == "2":
        name = input("Destination name: ").strip()
        description = input("Description: ").strip()
        dest_id = create_destination(session, name, description)
        print(f"Destination created successfully (ID: {dest_id}).")
    else:
        print("Opcion invalida.")


def _manage_packages(session: dict):
    print("\n--- PAQUETES ---")
    print("1. Listar todos los paquetes")
    print("2. Crear nuevo paquete")
    sub = input("Elija una opcion: ").strip()

    if sub == "1":
        packages = list_packages()
        if not packages:
            print("No hay paquetes registrados.")
        for p in packages:
            print(f"[{p.id}] {p.name} (${p.price:,.2f}) - {p.description}")
    elif sub == "2":
        name = input("Nombre del paquete: ").strip()
        description = input("Descripcion: ").strip()
        price = float(input("Precio: ").strip())
        pkg_id = create_package(session, name, description, price)
        print(f"Paquete creado exitosamente (ID: {pkg_id}).")
    else:
        print("Opcion invalida.")


def _assign_destination(session: dict):
    print("\n--- ASIGNAR DESTINO A PAQUETE ---")
    package_id = int(input("ID del paquete: ").strip())
    destination_id = int(input("ID del destino: ").strip())
    start_date = input("Fecha de inicio (YYYY-MM-DD): ").strip()
    end_date = input("Fecha de fin (YYYY-MM-DD): ").strip()

    assign_destination_to_package(
        session, package_id, destination_id, start_date, end_date
    )
    print("Destino asignado al paquete exitosamente.")


def _view_all_reservations(session: dict):
    print("\n--- VER TODAS LAS RESERVACIONES ---")
    reservations = list_all_reservations(session)
    if not reservations:
        print("No hay reservaciones registradas.")
    for r in reservations:
        print(
            f"ID: {r.id} | User ID: {r.user_id} | Package ID: {r.package_id} "
            f"| Date: {r.reservation_date} | Status: {r.status}"
        )


def _update_reservation(session: dict):
    print("\n--- ACTUALIZAR ESTADO DE RESERVACION ---")
    res_id = int(input("ID de la reservacion: ").strip())
    status = input("Nuevo estado (pendiente / confirmado / cancelado): ").strip()
    update_reservation_status(session, res_id, status)
    print("Estado de la reservacion actualizado.")


def _create_user(session: dict):
    print("\n--- CREAR USUARIO ---")
    name = input("Nombre completo: ").strip()
    email = input("Email: ").strip()
    password = getpass.getpass("Contraseña: ")
    role = input("Role (admin / client) [client]: ").strip() or "client"

    user_id = create_user_by_admin(session, name, email, password, role)
    print(f"Usuario creado exitosamente (ID: {user_id}, Role: {role}).")