import getpass
from src.services.authentication import create_user_by_admin, delete_user_by_admin, list_users, update_user_by_admin
from src.services.destination_service import create_destination, delete_destination, list_destinations, update_destination
from src.services.package_service import assign_destination_to_package, create_package, delete_package, list_packages, update_package
from src.services.permissions import require_admin
from src.services.reservation_service import create_reservation_by_admin, delete_reservation, list_all_reservations_detailed, update_reservation_status, validate_reservation_request


def show_admin_menu(session: dict):
    require_admin(session)

    actions = {
        "1": _list_destinations,
        "2": _create_destination,
        "3": _update_destination,
        "4": _delete_destination,
        "5": _list_packages,
        "6": _create_package,
        "7": _update_package,
        "8": _delete_package,
        "9": _assign_destination,
        "10": _view_all_reservations,
        "11": _create_reservation,
        "12": _update_reservation,
        "13": _delete_reservation,
        "14": _list_users,
        "15": _create_user,
        "16": _update_user,
        "17": _delete_user,
    }

    while True:
        print("\n============================================")
        print(f"   PANEL DE ADMINISTRACIÓN - {session['name']}")
        print("============================================")

        print("\n[ DESTINOS ]")
        print(" 1. Listar destinos")
        print(" 2. Crear un destino")
        print(" 3. Actualizar un destino")
        print(" 4. Eliminar un destino")

        print("\n[ PAQUETES TURÍSTICOS ]")
        print(" 5. Listar paquetes turísticos")
        print(" 6. Crear un paquete turístico")
        print(" 7. Actualizar un paquete turístico")
        print(" 8. Eliminar un paquete turístico")
        print(" 9. Asignar destino a un paquete turístico")

        print("\n[ RESERVAS ]")
        print("10. Listar todas las reservas")
        print("11. Crear una reserva")
        print("12. Actualizar estado de una reserva")
        print("13. Eliminar una reserva")

        print("\n[ USUARIOS ]")
        print("14. Listar usuarios")
        print("15. Crear un usuario")
        print("16. Actualizar un usuario")
        print("17. Eliminar un usuario")

        print("\n--------------------------------------------")
        print("18. Cerrar sesión")
        print("============================================")

        option = input("Seleccione una opción: ").strip()

        if option == "18":
            print("Cerrando sesión...")
            break

        action = actions.get(option)
        if action is None:
            print("Opción inválida. Por favor, intente de nuevo.")
            continue

        try:
            action(session)
        except (ValueError, PermissionError) as e:
            print(f"\n[Error]: {e}")


def _list_destinations(session: dict):
    require_admin(session)
    print("\n--- LISTAR DESTINOS ---")
    destinations = list_destinations()
    if not destinations:
        print("No hay destinos registrados.")
        return
    for d in destinations:
        print(f"[{d.id}] {d.name} (${d.base_cost:,.2f}) - {d.description}")


def _create_destination(session: dict):
    print("\n--- CREAR UN DESTINO ---")
    name = input("Nombre del destino: ").strip()
    description = input("Descripción: ").strip()
    base_cost = float(input("Costo base: ").strip())
    dest_id = create_destination(session, name, description, base_cost)
    print(f"Destino creado exitosamente (ID: {dest_id}).")


def _update_destination(session: dict):
    print("\n--- ACTUALIZAR UN DESTINO ---")
    dest_id = int(input("ID del destino a actualizar: ").strip())
    name = input("Nuevo nombre: ").strip()
    description = input("Nueva descripción: ").strip()
    base_cost = float(input("Nuevo costo base: ").strip())
    update_destination(session, dest_id, name, description, base_cost)
    print("Destino actualizado exitosamente.")


def _delete_destination(session: dict):
    print("\n--- ELIMINAR UN DESTINO ---")
    dest_id = int(input("ID del destino a eliminar: ").strip())
    delete_destination(session, dest_id)
    print("Destino eliminado exitosamente.")


def _list_packages(session: dict):
    require_admin(session)
    print("\n--- LISTAR PAQUETES TURÍSTICOS ---")
    packages = list_packages()
    if not packages:
        print("No hay paquetes registrados.")
        return
    for p in packages:
        print(
            f"[{p.id}] {p.name} (${p.total_price:,.2f}) "
            f"| Fechas: {p.start_date} a {p.end_date} | Cupos: {p.available_spots}"
        )


def _create_package(session: dict):
    print("\n--- CREAR UN PAQUETE TURÍSTICO ---")
    name = input("Nombre del paquete: ").strip()
    start_date = input("Fecha de inicio (YYYY-MM-DD): ").strip()
    end_date = input("Fecha de fin (YYYY-MM-DD): ").strip()
    total_price = float(input("Precio total: ").strip())
    available_spots = int(input("Cupos disponibles: ").strip())
    pkg_id = create_package(
        session, name, start_date, end_date, total_price, available_spots
    )
    print(f"Paquete turístico creado exitosamente (ID: {pkg_id}).")


def _update_package(session: dict):
    print("\n--- ACTUALIZAR UN PAQUETE TURÍSTICO ---")
    package_id = int(input("ID del paquete turístico a actualizar: ").strip())
    name = input("Nuevo nombre: ").strip()
    start_date = input("Nueva fecha de inicio (YYYY-MM-DD): ").strip()
    end_date = input("Nueva fecha de fin (YYYY-MM-DD): ").strip()
    total_price = float(input("Nuevo precio total: ").strip())
    available_spots = int(input("Nuevos cupos disponibles: ").strip())
    update_package(
        session, package_id, name, start_date, end_date, total_price, available_spots
    )
    print("Paquete turístico actualizado exitosamente.")


def _delete_package(session: dict):
    print("\n--- ELIMINAR UN PAQUETE TURÍSTICO ---")
    package_id = int(input("ID del paquete turístico a eliminar: ").strip())
    delete_package(session, package_id)
    print("Paquete turístico eliminado exitosamente.")


def _assign_destination(session: dict):
    print("\n--- ASIGNAR DESTINO A UN PAQUETE TURÍSTICO ---")
    package_id = int(input("ID del paquete: ").strip())
    destination_id = int(input("ID del destino: ").strip())
    start_date = input("Fecha de inicio (YYYY-MM-DD): ").strip()
    end_date = input("Fecha de fin (YYYY-MM-DD): ").strip()

    assign_destination_to_package(
        session, package_id, destination_id, start_date, end_date
    )
    print("Destino asignado al paquete turístico exitosamente.")


def _view_all_reservations(session: dict):
    """Displays all reservations along with the user who booked and passenger details."""
    print("\n--- LISTAR TODAS LAS RESERVAS ---")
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
    print("\n--- CREAR UNA RESERVA ---")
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
    print("\n--- ACTUALIZAR ESTADO DE UNA RESERVA ---")
    res_id = int(input("ID de la reserva: ").strip())
    raw_status = input("Nuevo estado (confirmed / cancelled): ").strip().lower()
    status_map = {
        "confirmado": "confirmed",
        "cancelado": "cancelled",
    }
    status = status_map.get(raw_status, raw_status)
    update_reservation_status(session, res_id, status)
    print("Estado de la reserva actualizado.")


def _delete_reservation(session: dict):
    print("\n--- ELIMINAR UNA RESERVA ---")
    res_id = int(input("ID de la reserva a eliminar: ").strip())
    delete_reservation(session, res_id)
    print("Reserva eliminada exitosamente.")


def _list_users(session: dict):
    print("\n--- LISTAR USUARIOS ---")
    users = list_users(session)
    if not users:
        print("No hay usuarios registrados.")
        return
    for u in users:
        print(f"[{u.id}] {u.name} - {u.email} | Rol: {u.role}")


def _create_user(session: dict):
    print("\n--- CREAR UN USUARIO ---")
    name = input("Nombre completo: ").strip()
    email = input("Email: ").strip()
    password = getpass.getpass("Contraseña: ")
    role = input("Rol (admin / client): ").strip() or "client"

    user_id = create_user_by_admin(session, name, email, password, role)
    print(f"Usuario creado exitosamente (ID: {user_id}, Rol: {role}).")


def _update_user(session: dict):
    print("\n--- ACTUALIZAR UN USUARIO ---")
    user_id = int(input("ID del usuario a actualizar: ").strip())
    name = input("Nuevo nombre completo: ").strip()
    email = input("Nuevo email: ").strip()
    role = input("Nuevo rol (admin / client): ").strip()
    update_user_by_admin(session, user_id, name, email, role)
    print("Usuario actualizado exitosamente.")


def _delete_user(session: dict):
    print("\n--- ELIMINAR UN USUARIO ---")
    user_id = int(input("ID del usuario a eliminar: ").strip())
    delete_user_by_admin(session, user_id)
    print("Usuario eliminado exitosamente.")