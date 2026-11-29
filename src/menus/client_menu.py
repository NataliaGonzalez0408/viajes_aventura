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
        print("No paquetes disponibles en este momento.")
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
    print("\n--- RESERVAR UN PAQUETE ---")
    package_id = int(input("Ingrese el ID del paquete que desea reservar: ").strip())
    res_id = create_reservation(session, package_id)
    print(f"Reservacion creada! Su ID de reservacion es {res_id}.")

def _view_my_reservations(session: dict):
    print("\n--- MIS RESERVACIONES ---")
    reservations = list_reservations_by_user(session)
    if not reservations:
        print("No tiene reservaciones pendientes.")
        return

    for r in reservations:
        print(
            f"Reservacion #{r.id} | ID del Paquete: {r.package_id} "
            f"| Fecha: {r.reservation_date} | Estado: {r.status}"
        )


def _cancel_reservation(session: dict):
    res_id = int(input("\nIngrese el ID de la reservacion que desea cancelar: ").strip())
    cancel_my_reservation(session, res_id)
    print(f"Reservacion #{res_id} ha sido cancelada.")