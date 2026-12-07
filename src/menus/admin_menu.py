from src.domain.validators import InputCancelledError, clear_screen, pause_screen, read_date, read_descriptive_text, read_email, read_int_range, read_non_negative_float, read_non_negative_int, read_password, read_person_name, read_phone, read_positive_int, read_role, safe_input
from src.services.authentication import create_user_by_admin, delete_user_by_admin, list_users, update_user_by_admin
from src.services.destination_service import create_destination, delete_destination, list_destinations, update_destination
from src.services.package_service import assign_destination_to_package, create_package, delete_package, get_package_details, list_packages, update_package
from src.services.permissions import require_admin
from src.services.reservation_service import create_reservation_by_admin, delete_reservation, list_all_reservations_detailed, update_reservation_status, validate_reservation_request

SEPARATOR = "============================================"
SUB_SEPARATOR = "--------------------------------------------"
SELECT_OPTION_PROMPT = "Seleccione una opción: "
START_DATE_PROMPT = "Fecha de inicio (YYYY-MM-DD): "
END_DATE_PROMPT = "Fecha de fin (YYYY-MM-DD): "
PACKAGE_NAME_LABEL = "El nombre del paquete"
DEST_NAME_LABEL = "El nombre del destino"
DESCRIPTION_LABEL = "La descripción"


def show_admin_menu(session: dict):
    """Displays the administrator panel with clean screen transitions."""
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
        clear_screen()
        print(SEPARATOR)
        print(f"   PANEL DE ADMINISTRACIÓN - {session['name']}")
        print(SEPARATOR)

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

        print(f"\n{SUB_SEPARATOR}")
        print("18. Cerrar sesión")
        print(SEPARATOR)

        option = safe_input(SELECT_OPTION_PROMPT).strip()

        if option == "18":
            clear_screen()
            print("Cerrando sesión...")
            break

        action = actions.get(option)
        if action is None:
            print("\n[Error]: Opción inválida. Ingrese un número del 1 al 18.")
            pause_screen()
            continue

        try:
            action(session)
        except (ValueError, PermissionError, InputCancelledError) as e:
            print(f"\n[Error]: {e}")
            pause_screen()
        except Exception as e:
            print(f"\n[Error inesperado]: {e}")
            pause_screen()


def _list_destinations(session: dict):
    require_admin(session)
    clear_screen()
    print(SEPARATOR)
    print("   LISTAR DESTINOS")
    print(SEPARATOR)
    destinations = list_destinations()
    if not destinations:
        print("No hay destinos registrados.")
        pause_screen()
        return
    for d in destinations:
        print(f"[{d.id}] {d.name} (${d.base_cost:,.2f}) - {d.description}")
    pause_screen()


def _create_destination(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   CREAR UN DESTINO")
    print(SEPARATOR)
    name = read_descriptive_text("Nombre del destino: ", field_label=DEST_NAME_LABEL, min_length=3)
    description = read_descriptive_text("Descripción: ", field_label=DESCRIPTION_LABEL, min_length=5)
    base_cost = read_non_negative_float("Costo base: ")
    dest_id = create_destination(session, name, description, base_cost)
    print(f"\nDestino creado exitosamente (ID: {dest_id}).")
    pause_screen()


def _update_destination(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ACTUALIZAR UN DESTINO")
    print(SEPARATOR)
    dest_id = read_positive_int("ID del destino a actualizar: ")
    name = read_descriptive_text("Nuevo nombre: ", field_label=DEST_NAME_LABEL, min_length=3)
    description = read_descriptive_text("Nueva descripción: ", field_label=DESCRIPTION_LABEL, min_length=5)
    base_cost = read_non_negative_float("Nuevo costo base: ")
    update_destination(session, dest_id, name, description, base_cost)
    print("\nDestino actualizado exitosamente.")
    pause_screen()


def _delete_destination(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ELIMINAR UN DESTINO")
    print(SEPARATOR)
    dest_id = read_positive_int("ID del destino a eliminar: ")
    delete_destination(session, dest_id)
    print("\nDestino eliminado exitosamente.")
    pause_screen()


def _list_packages(session: dict):
    require_admin(session)
    clear_screen()
    print(SEPARATOR)
    print("   LISTAR PAQUETES TURÍSTICOS")
    print(SEPARATOR)
    packages = list_packages()
    if not packages:
        print("No hay paquetes registrados.")
        pause_screen()
        return
    for p in packages:
        print(
            f"[{p.id}] {p.name} (${p.total_price:,.2f}) "
            f"| Fechas: {p.start_date} a {p.end_date} | Cupos: {p.available_spots}"
        )
    pause_screen()


def _create_package(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   CREAR UN PAQUETE TURÍSTICO")
    print(SEPARATOR)
    name = read_descriptive_text("Nombre del paquete: ", field_label=PACKAGE_NAME_LABEL, min_length=3)
    start_date = read_date(START_DATE_PROMPT)
    end_date = read_date(END_DATE_PROMPT)
    total_price = read_non_negative_float("Precio total: ")
    available_spots = read_positive_int("Cupos disponibles: ")
    pkg_id = create_package(
        session, name, start_date, end_date, total_price, available_spots
    )
    print(f"\nPaquete turístico creado exitosamente (ID: {pkg_id}).")
    pause_screen()


def _update_package(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ACTUALIZAR UN PAQUETE TURÍSTICO")
    print(SEPARATOR)
    package_id = read_positive_int("ID del paquete turístico a actualizar: ")
    name = read_descriptive_text("Nuevo nombre: ", field_label=PACKAGE_NAME_LABEL, min_length=3)
    start_date = read_date("Nueva fecha de inicio (YYYY-MM-DD): ")
    end_date = read_date("Nueva fecha de fin (YYYY-MM-DD): ")
    total_price = read_non_negative_float("Nuevo precio total: ")
    available_spots = read_non_negative_int("Nuevos cupos disponibles: ")
    update_package(
        session, package_id, name, start_date, end_date, total_price, available_spots
    )
    print("\nPaquete turístico actualizado exitosamente.")
    pause_screen()


def _delete_package(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ELIMINAR UN PAQUETE TURÍSTICO")
    print(SEPARATOR)
    package_id = read_positive_int("ID del paquete turístico a eliminar: ")
    delete_package(session, package_id)
    print("\nPaquete turístico eliminado exitosamente.")
    pause_screen()


def _assign_destination(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ASIGNAR DESTINO A UN PAQUETE TURÍSTICO")
    print(SEPARATOR)
    packages = list_packages()
    destinations = list_destinations()
    if not packages or not destinations:
        print("Debe haber al menos un paquete y un destino registrados.")
        pause_screen()
        return

    print("\nPaquetes disponibles:")
    for p in packages:
        print(f"  [{p.id}] {p.name} | Fechas válidas: {p.start_date} a {p.end_date}")

    print("\nDestinos disponibles:")
    for d in destinations:
        print(f"  [{d.id}] {d.name} (${d.base_cost:,.2f})")

    package_id = read_positive_int("\nID del paquete: ")
    destination_id = read_positive_int("ID del destino: ")
    start_date = read_date(START_DATE_PROMPT)
    end_date = read_date(END_DATE_PROMPT)

    assign_destination_to_package(
        session, package_id, destination_id, start_date, end_date
    )
    print("\nDestino asignado al paquete turístico exitosamente.")
    pause_screen()


def _fetch_package_fallback(package_id: int) -> dict:
    """Safely fetches package details dictionary, returning fallback values if not found."""
    try:
        details = get_package_details(package_id)
        return {
            "package_name": details["name"],
            "destinations": [d["destination_name"] for d in details["destinations"]],
            "start_date": details["start_date"],
            "end_date": details["end_date"],
            "unit_price": float(details["total_price"]),
        }
    except ValueError:
        return {
            "package_name": f"Paquete #{package_id}",
            "destinations": [],
            "start_date": "N/A",
            "end_date": "N/A",
            "unit_price": 0.0,
        }


def _resolve_admin_reservation_package_info(item: dict) -> tuple[str, str, str, str, float]:
    """Resolves package name, destinations, dates, and unit price for an admin reservation item."""
    r = item["reservation"]
    dest_list = list(item.get("destinations") or [])
    raw_price = item.get("unit_price") or item.get("total_price")
    unit_price = float(raw_price) if raw_price else 0.0

    data = {
        "package_name": item.get("package_name"),
        "destinations": dest_list,
        "start_date": item.get("start_date"),
        "end_date": item.get("end_date"),
        "unit_price": unit_price,
    }

    if not all(data.values()):
        fallback = _fetch_package_fallback(r.package_id)
        for key, value in fallback.items():
            if not data[key]:
                data[key] = value

    dest_text = ", ".join(data["destinations"]) if data["destinations"] else "Sin destinos"
    return (
        data["package_name"],
        dest_text,
        data["start_date"],
        data["end_date"],
        data["unit_price"],
    )

def _print_admin_reservation_card(item: dict, show_passengers: bool = True) -> None:
    """Prints a reservation card showing the package right next to the reservation ID."""
    r = item["reservation"]
    package_name, dest_text, start_date, end_date, unit_price = _resolve_admin_reservation_package_info(item)
    total_cost = round(unit_price * r.passenger_count, 2)

    print(f"  #RES-{r.id:04d} (ID #{r.id}) | Paquete: {package_name} (ID #{r.package_id})")
    print(f"    Cliente   : {item['user_name']} ({item['user_email']}) [Usuario ID #{r.user_id}]")
    print(f"    Destinos  : {dest_text}")
    print(f"    Fechas    : {start_date} al {end_date} (Reservado: {r.reservation_date})")
    print(f"    Estado    : {r.status.upper()} | Etapa: {r.travel_stage} | Pasajeros: {r.passenger_count}")
    print(f"    Costo     : ${total_cost:,.2f} (${unit_price:,.2f} p/p)")

    if show_passengers:
        if r.passengers_info:
            for idx, p in enumerate(r.passengers_info, start=1):
                role_label = "Titular" if idx == 1 else f"Acompañante {idx - 1}"
                print(
                    f"      * Pasajero {idx} ({role_label}): {p['name']} ({p['age']} años) "
                    f"| Tel: {p['phone']} | Email: {p['email']}"
                )
        else:
            print("      * Sin ficha detallada de pasajeros registrada.")
    print(SUB_SEPARATOR)


def _view_all_reservations(session: dict):
    """Displays all reservations along with the package right next to each reservation."""
    clear_screen()
    print(SEPARATOR)
    print("   LISTAR TODAS LAS RESERVAS")
    items = list_all_reservations_detailed(session)
    confirmed_count = sum(1 for it in items if it["reservation"].status == "confirmed")
    cancelled_count = sum(1 for it in items if it["reservation"].status == "cancelled")
    print(f"   Total: {len(items)} | Confirmed: {confirmed_count} | Cancelled: {cancelled_count}")
    print(SEPARATOR)

    if not items:
        print("\nNo hay reservas registradas.")
        pause_screen()
        return

    print()
    for item in items:
        _print_admin_reservation_card(item, show_passengers=True)

    pause_screen()


def _create_reservation(session: dict):
    """Prompts admin for client ID, package ID, and passenger details to create a reservation."""
    clear_screen()
    print(SEPARATOR)
    print("   CREAR UNA RESERVA")
    print(SEPARATOR)
    packages = list_packages()
    if not packages:
        print("No hay paquetes disponibles para reservar.")
        pause_screen()
        return

    print("Paquetes disponibles:")
    for p in packages:
        print(f"  [{p.id}] {p.name} - Cupos disponibles: {p.available_spots}")

    target_user_id = read_positive_int("\nID del cliente que reserva: ")
    package_id = read_positive_int("ID del paquete: ")
    passenger_count = read_positive_int("Cantidad de pasajeros: ")

    validate_reservation_request(target_user_id, package_id, passenger_count)

    passengers_info = []
    for index in range(1, passenger_count + 1):
        print(f"\nDatos del pasajero {index} de {passenger_count}:")
        name = read_person_name("  Nombre completo (Nombre y Apellido): ")
        age = read_int_range("  Edad: ", 0, 120)
        phone = read_phone("  Teléfono de contacto: ")
        email = read_email("  Correo electrónico: ")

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
    pause_screen()


def _update_reservation(session: dict):
    """Displays reservations and updates status via numbered choices (1. confirmed, 2. cancelled)."""
    clear_screen()
    print(SEPARATOR)
    print("   ACTUALIZAR ESTADO DE UNA RESERVA")
    print(SEPARATOR)

    items = list_all_reservations_detailed(session)
    if not items:
        print("\nNo hay reservas registradas para actualizar.")
        pause_screen()
        return

    print("\n[ RESERVAS REGISTRADAS ]")
    print(SUB_SEPARATOR)
    for item in items:
        _print_admin_reservation_card(item, show_passengers=False)

    res_id = read_positive_int("\nID de la reserva a actualizar: ")
    selected = next((it for it in items if it["reservation"].id == res_id), None)
    if selected is None:
        raise ValueError(f"La reserva #{res_id} no existe.")

    clear_screen()
    print(SEPARATOR)
    print("   ACTUALIZAR ESTADO DE UNA RESERVA")
    print(SEPARATOR)
    _print_admin_reservation_card(selected, show_passengers=False)

    print("\nSeleccione el nuevo estado:")
    print(" 1. confirmed")
    print(" 2. cancelled")
    print(SUB_SEPARATOR)
    status_choice = safe_input(SELECT_OPTION_PROMPT).strip()

    status_options = {
        "1": "confirmed",
        "2": "cancelled",
    }
    new_status = status_options.get(status_choice)
    if new_status is None:
        print("\n[Error]: Opción inválida. Presione 1 para confirmed o 2 para cancelled.")
        pause_screen()
        return

    update_reservation_status(session, res_id, new_status)
    print(f"\nEstado de la reserva #RES-{res_id:04d} actualizado a '{new_status}'.")
    pause_screen()


def _delete_reservation(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ELIMINAR UNA RESERVA")
    print(SEPARATOR)
    res_id = read_positive_int("ID de la reserva a eliminar: ")
    delete_reservation(session, res_id)
    print("\nReserva eliminada exitosamente.")
    pause_screen()


def _list_users(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   LISTAR USUARIOS")
    print(SEPARATOR)
    users = list_users(session)
    if not users:
        print("No hay usuarios registrados.")
        pause_screen()
        return
    for u in users:
        print(f"[{u.id}] {u.name} - {u.email} | Rol: {u.role}")
    pause_screen()


def _create_user(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   CREAR UN USUARIO")
    print(SEPARATOR)
    name = read_person_name("Nombre completo (Nombre y Apellido): ")
    email = read_email("Email: ")
    password = read_password("Contraseña (mínimo 6 caracteres): ")
    role = read_role("Rol (admin / client) [Enter = client]: ", allow_default=True)

    user_id = create_user_by_admin(session, name, email, password, role)
    print(f"\nUsuario creado exitosamente (ID: {user_id}, Rol: {role}).")
    pause_screen()


def _update_user(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ACTUALIZAR UN USUARIO")
    print(SEPARATOR)
    user_id = read_positive_int("ID del usuario a actualizar: ")
    name = read_person_name("Nuevo nombre completo (Nombre y Apellido): ")
    email = read_email("Nuevo email: ")
    role = read_role("Nuevo rol (admin / client): ", allow_default=False)
    update_user_by_admin(session, user_id, name, email, role)
    print("\nUsuario actualizado exitosamente.")
    pause_screen()


def _delete_user(session: dict):
    clear_screen()
    print(SEPARATOR)
    print("   ELIMINAR UN USUARIO")
    print(SEPARATOR)
    user_id = read_positive_int("ID del usuario a eliminar: ")
    delete_user_by_admin(session, user_id)
    print("\nUsuario eliminado exitosamente.")
    pause_screen()