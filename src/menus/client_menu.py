from src.domain.validators import InputCancelledError, read_email, read_int_range, read_person_name, read_phone, read_positive_int, safe_input
from src.services.destination_service import list_destinations
from src.services.package_service import get_package_details, list_packages
from src.services.permissions import demand_session
from src.services.reservation_service import cancel_my_reservation, create_reservation, list_reservations_by_user_detailed, validate_reservation_request


def show_client_menu(session: dict):
    demand_session(session)
    active = True

    while active:
        print("\n============================================")
        print(f"   MENÚ DEL CLIENTE - {session['name']}")
        print("============================================")

        print("\n[ OFERTA TURÍSTICA ]")
        print(" 1. Explorar destinos y paquetes")
        print(" 2. Ver itinerario de un paquete")
        print(" 3. Reservar un paquete")

        print("\n[ MIS RESERVAS ]")
        print(" 4. Ver mis reservas e historial")
        print(" 5. Cancelar una reservación")

        print("\n--------------------------------------------")
        print(" 6. Cerrar sesión")
        print("============================================")

        option = safe_input("Seleccione una opción: ").strip()

        try:
            if option == "1":
                _browse_offer()
            elif option == "2":
                _view_package_itinerary()
            elif option == "3":
                _book_package(session)
            elif option == "4":
                _view_my_reservations(session)
            elif option == "5":
                _cancel_reservation(session)
            elif option == "6":
                print("Cerrando sesión...")
                active = False
            else:
                print("[Error]: Opción inválida. Ingrese un número del 1 al 6.")
        except (ValueError, PermissionError, InputCancelledError) as e:
            print(f"\n[Error]: {e}")
        except Exception as e:
            print(f"\n[Error inesperado]: {e}")


def _browse_offer():
    print("\n--- OFERTA TURÍSTICA DISPONIBLE ---")
    destinations = list_destinations()
    print("\nDestinos disponibles:")
    if not destinations:
        print("  No hay destinos registrados en este momento.")
    for d in destinations:
        print(f"  [{d.id}] {d.name} (${d.base_cost:,.2f}) - {d.description}")

    packages = list_packages()
    print("\nPaquetes de viaje:")
    if not packages:
        print("  No hay paquetes disponibles en este momento.")
        return

    for p in packages:
        print(
            f"  [{p.id}] {p.name} - ${p.total_price:,.2f} "
            f"| Fechas: {p.start_date} a {p.end_date} | Cupos disponibles: {p.available_spots}"
        )


def _view_package_itinerary():
    package_id = read_positive_int("\nIngrese el ID del paquete para ver detalles: ")
    details = get_package_details(package_id)

    print(
        f"\nPaquete: {details['name']} (${details['total_price']:,.2f}) "
        f"| Cupos disponibles: {details['available_spots']}"
    )
    print(f"Fechas: {details['start_date']} a {details['end_date']}")
    print("Destinos incluidos:")
    if not details["destinations"]:
        print("  - Aún no hay destinos asignados.")
    for item in details["destinations"]:
        print(
            f"  * {item['destination_name']} (${item['base_cost']:,.2f}) "
            f"- {item['description']}"
        )


def _book_package(session: dict):
    print("\n--- RESERVAR UN PAQUETE ---")
    packages = list_packages()
    if not packages:
        print("No hay paquetes disponibles para reservar.")
        return

    print("Paquetes disponibles:")
    for p in packages:
        print(
            f"  [{p.id}] {p.name} - ${p.total_price:,.2f} "
            f"| Cupos disponibles: {p.available_spots}"
        )

    package_id = read_positive_int("\nIngrese el ID del paquete a reservar: ")
    passenger_count = read_positive_int("Cantidad de pasajeros: ")

    user_id = int(session.get("id", session.get("user_id", 0)))
    validate_reservation_request(user_id, package_id, passenger_count)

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

    res_id = create_reservation(session, package_id, passenger_count, passengers_info)
    print(f"\n¡Reservación creada con éxito! El ID de tu reservación es #{res_id}.")


def _print_reservation_item(item: dict) -> None:
    r = item["reservation"]
    print(
        f"\nReservación #{r.id} | Paquete: {item['package_name']} (ID: {r.package_id}) "
        f"| Viaje: {item['start_date']} a {item['end_date']}"
        f"\n   Fecha de reserva: {r.reservation_date} | Estado: {r.status} "
        f"| Etapa: {r.travel_stage} | Pasajeros: {r.passenger_count}"
    )
    if r.passengers_info:
        for idx, p in enumerate(r.passengers_info, start=1):
            print(
                f"   Pasajero {idx}: {p['name']} ({p['age']} años) "
                f"| Tel: {p['phone']} | Email: {p['email']}"
            )
    else:
        print("   Sin ficha detallada de pasajeros registrada.")


def _view_my_reservations(session: dict):
    print("\n--- MIS RESERVAS E HISTORIAL ---")
    items = list_reservations_by_user_detailed(session)
    if not items:
        print("Aún no tienes reservaciones registradas.")
        return

    active_items = [
        item for item in items
        if item["reservation"].status == "confirmed" and item["reservation"].travel_stage != "completed"
    ]
    history_items = [
        item for item in items
        if item["reservation"].status == "cancelled" or item["reservation"].travel_stage == "completed"
    ]

    print("\n>> RESERVAS ACTIVAS:")
    if not active_items:
        print("  No tienes reservas activas actualmente.")
    for item in active_items:
        _print_reservation_item(item)

    print("\n>> HISTORIAL DE RESERVAS (Canceladas / Completadas):")
    if not history_items:
        print("  No tienes reservas anteriores en tu historial.")
    for item in history_items:
        _print_reservation_item(item)


def _cancel_reservation(session: dict):
    res_id = read_positive_int("\nIngrese el ID de la reservación a cancelar: ")
    cancel_my_reservation(session, res_id)
    print(f"La reservación #{res_id} ha sido cancelada y los cupos fueron liberados.")