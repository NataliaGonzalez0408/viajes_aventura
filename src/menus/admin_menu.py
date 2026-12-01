import getpass
from src.services.authentication import create_user_by_admin
from src.services.destination_service import create_destination, list_destinations
from src.services.package_service import assign_destination_to_package, create_package, list_packages
from src.services.permissions import require_admin
from src.services.reservation_service import create_reservation_by_admin, list_all_reservations_detailed, update_reservation_status, validate_reservation_request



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
        print("5. Crear Reserva")
        print("6. Actualizar Estado de Reserva")
        print("7. Crear Nuevo Usuario (Admin / Client)")
        print("8. Cerrar sesión")

        option = input("Seleccione una opción: ").strip()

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
                _create_reservation(session)
            elif option == "6":
                _update_reservation(session)
            elif option == "7":
                _create_user(session)
            elif option == "8":
                print("Cerrando sesión...")
                break
            else:
                print("Opción inválida. Por favor, intente de nuevo.")
        except (ValueError, PermissionError) as e:
            print(f"\n[Error]: {e}")


def _manage_destinations(session: dict):
    print("\n--- DESTINOS ---")
    print("1. Listar todos los destinos")
    print("2. Agregar nuevo destino")
    sub = input("Elija una opción: ").strip()

    if sub == "1":
        destinations = list_destinations()
        if not destinations:
            print("No hay destinos registrados.")
        for d in destinations:
            print(f"[{d.id}] {d.name} (${d.base_cost:,.2f}) - {d.description}")
    elif sub == "2":
        name = input("Nombre del destino: ").strip()
        description = input("Descripción: ").strip()
        base_cost = float(input("Costo base: ").strip())
        dest_id = create_destination(session, name, description, base_cost)
        print(f"Destino creado exitosamente (ID: {dest_id}).")
    else:
        print("Opción inválida.")


def _manage_packages(session: dict):
    print("\n--- PAQUETES ---")
    print("1. Listar todos los paquetes")
    print("2. Crear nuevo paquete")
    sub = input("Elija una opción: ").strip()

    if sub == "1":
        packages = list_packages()
        if not packages:
            print("No hay paquetes registrados.")
        for p in packages:
            print(
                f"[{p.id}] {p.name} (${p.total_price:,.2f}) "
                f"| Fechas: {p.start_date} a {p.end_date} | Cupos: {p.available_spots}"
            )
    elif sub == "2":
        name = input("Nombre del paquete: ").strip()
        start_date = input("Fecha de inicio (YYYY-MM-DD): ").strip()
        end_date = input("Fecha de fin (YYYY-MM-DD): ").strip()
        total_price = float(input("Precio total: ").strip())
        available_spots = int(input("Cupos disponibles: ").strip())
        pkg_id = create_package(
            session, name, start_date, end_date, total_price, available_spots
        )
        print(f"Paquete creado exitosamente (ID: {pkg_id}).")
    else:
        print("Opción inválida.")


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
    """Displays all reservations along with the user who booked and passenger details."""
    print("\n--- TODAS LAS RESERVAS ---")
    items = list_all_reservations_detailed(session)
    if not items:
        print("No hay reservas registradas.")
        return

    for item in items:
        r = item["reservation"]
        print(
            f"\nReserva #{r.id} | Reservado por: {item['user_name']} ({item['user_email']}) [ID: {r.user_id}]"
            f"\n   Paquete ID: {r.package_id} | Fecha: {r.reservation_date} "
            f"| Estado: {r.status} | Etapa: {r.travel_stage} | Pasajeros: {r.passenger_count}"
        )
        if r.passengers_info:
            for idx, p in enumerate(r.passengers_info, start=1):
                print(
                    f"   Pasajero {idx}: {p['name']} ({p['age']} años) "
                    f"| Tel: {p['phone']} | Email: {p['email']}"
                )
        else:
            print("   Sin ficha detallada de pasajeros registrada.")


def _create_reservation(session: dict):
    """Prompts admin for client ID, package ID, and passenger details to create a reservation."""
    print("\n--- CREAR RESERVA ---")
    packages = list_packages()
    if not packages:
        print("No hay paquetes disponibles para reservar.")
        return

    print("Paquetes disponibles:")
    for p in packages:
        print(f"  [{p.id}] {p.name} - Cupos disponibles: {p.available_spots}")

    target_user_id = int(input("\nID del cliente que reserva: ").strip())
    package_id = int(input("ID del paquete: ").strip())
    passenger_count = int(input("Cantidad de pasajeros: ").strip())

    validate_reservation_request(target_user_id, package_id, passenger_count)

    passengers_info = []
    for index in range(1, passenger_count + 1):
        print(f"\nDatos del pasajero {index} de {passenger_count}:")
        name = input("  Nombre completo: ").strip()
        age = int(input("  Edad: ").strip())
        phone = input("  Teléfono de contacto: ").strip()
        email = input("  Correo electrónico: ").strip()

        passengers_info.append(
            {
                "name": name,
                "age": age,
                "phone": phone,
                "email": email,
            }
        )

    res_id = create_reservation_by_admin(
        session, target_user_id, package_id, passenger_count, passengers_info
    )
    print(f"\n¡Reserva creada con éxito! ID de reserva: #{res_id}.")


def _update_reservation(session: dict):
    print("\n--- ACTUALIZAR ESTADO DE RESERVACIÓN ---")
    res_id = int(input("ID de la reservación: ").strip())
    raw_status = input("Nuevo estado (confirmed / cancelled): ").strip().lower()
    status_map = {
        "confirmado": "confirmed",
        "cancelado": "cancelled",
    }
    status = status_map.get(raw_status, raw_status)
    update_reservation_status(session, res_id, status)
    print("Estado de la reservación actualizado.")


def _create_user(session: dict):
    print("\n--- CREAR USUARIO ---")
    name = input("Nombre completo: ").strip()
    email = input("Email: ").strip()
    password = getpass.getpass("Contraseña: ")
    role = input("Rol (admin / client) [client]: ").strip() or "client"

    user_id = create_user_by_admin(session, name, email, password, role)
    print(f"Usuario creado exitosamente (ID: {user_id}, Rol: {role}).")