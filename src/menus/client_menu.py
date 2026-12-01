from src.services.package_service import get_package_details, list_packages
from src.services.permissions import demand_session
from src.services.reservation_service import cancel_my_reservation, create_reservation, list_reservations_by_user


def show_client_menu(session: dict):
    demand_session(session)
    active = True

    while active:
        print("\n====================================")
        print(f"   MENU DEL CLIENTE - {session['name']}")
        print("====================================")
        print("1. Explorar Paquetes de Viaje")
        print("2. Ver Itinerario del Paquete (Destinos y Fechas)")
        print("3. Reservar un Paquete")
        print("4. Mis Reservaciones")
        print("5. Cancelar una Reservacion")
        print("6. Cerrar sesión")

        option = input("Seleccione una opcion: ").strip()

        try:
            if option == "1":
                _browse_packages()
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
                print("Opcion invalida. Por favor, intente de nuevo.")
        except (ValueError, PermissionError) as e:
            print(f"\n[Error]: {e}")


def _browse_packages():
    print("\n--- EXPLORAR PAQUETES DE VIAJE ---")
    packages = list_packages()
    if not packages:
        print("No hay paquetes disponibles en este momento.")
        return

    for p in packages:
        print(f"[{p.id}] {p.name} - ${p.price:,.2f}")
        print(f"    {p.description}")


def _view_package_itinerary():
    package_id = int(input("\nIngrese el ID del paquete para ver el itinerario: ").strip())
    details = get_package_details(package_id)

    print(f"\nPaquete: {details['name']} (${details['price']:,.2f})")
    print(f"Descripcion: {details['description']}")
    print("Destinos Incluidos:")
    if not details["destinations"]:
        print("  - Aun no se han asignado destinos.")
    for item in details["destinations"]:
        print(
            f"  * {item['destination_name']} ({item['start_date']} to"
            f" {item['end_date']})"
        )


def _book_package(session: dict):
    """Prompts for package ID, passenger count, and contact details for each passenger."""
    print("\n--- RESERVAR UN PAQUETE ---")
    package_id = int(input("Ingrese el ID del paquete a reservar: ").strip())
    passenger_count = int(input("Cantidad de pasajeros: ").strip())

    if passenger_count < 1:
        raise ValueError("Passenger count must be at least 1.")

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

    res_id = create_reservation(session, package_id, passenger_count, passengers_info)
    print(f"\n¡Reserva creada con éxito! El ID de tu reserva es #{res_id}.")


def _view_my_reservations(session: dict):
    """Displays the current user's reservations along with registered passenger details."""
    print("\n--- MIS RESERVAS ---")
    reservations = list_reservations_by_user(session)
    if not reservations:
        print("Aún no tienes reservas registradas.")
        return

    for r in reservations:
        print(
            f"\nReserva #{r.id} | Paquete ID: {r.package_id} "
            f"| Fecha: {r.reservation_date} | Estado: {r.status} "
            f"| Etapa: {r.travel_stage} | Pasajeros: {r.passenger_count}"
        )
        if r.passengers_info:
            for idx, p in enumerate(r.passengers_info, start=1):
                print(
                    f"   Pasajero {idx}: {p['name']} ({p['age']} años) "
                    f"| Tel: {p['phone']} | Email: {p['email']}"
                )

def _cancel_reservation(session: dict):
    res_id = int(input("\nIngrese el ID de la reservacion que desea cancelar: ").strip())
    cancel_my_reservation(session, res_id)
    print(f"Reservacion #{res_id} ha sido cancelada.")