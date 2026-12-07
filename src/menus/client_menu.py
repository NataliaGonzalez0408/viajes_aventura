from src.domain.validators import InputCancelledError, clear_screen, pause_screen, read_email, read_int_range, read_non_negative_int, read_person_name, read_phone, read_positive_int, safe_input
from src.services.package_service import get_package_details, list_packages
from src.services.permissions import demand_session
from src.services.reservation_service import cancel_my_reservation, create_reservation, list_reservations_by_user_detailed, validate_reservation_request

SEPARATOR = "============================================"
SUB_SEPARATOR = "--------------------------------------------"
NEXT_ACTION_TITLE = "¿Qué desea realizar ahora?"
SELECT_OPTION_PROMPT = "Seleccione una opción: "
INVALID_OPTION_MSG = "\n[Error]: Opción inválida."
BACK_TO_MENU_OPTION = " 3. Volver al menú del cliente"


def show_client_menu(session: dict):
    """Displays the client menu with clean screen transitions and guided actions."""
    demand_session(session)
    active = True

    while active:
        clear_screen()
        print(SEPARATOR)
        print(f"   MENÚ DEL CLIENTE - {session['name']}")
        print(f"   Titular: {session['email']}")
        print(SEPARATOR)

        print("\n[ OFERTA TURÍSTICA ]")
        print(" 1. Explorar paquetes")
        print(" 2. Ver itinerario de un paquete")
        print(" 3. Reservar un paquete")

        print("\n[ MIS RESERVAS ]")
        print(" 4. Ver mis reservas e historial")
        print(" 5. Cancelar una reservación")

        print(f"\n{SUB_SEPARATOR}")
        print(" 6. Cerrar sesión")
        print(SEPARATOR)

        option = safe_input(SELECT_OPTION_PROMPT).strip()

        try:
            if option == "1":
                _browse_packages(session)
            elif option == "2":
                _view_package_itinerary(session)
            elif option == "3":
                _book_package(session)
            elif option == "4":
                _view_my_reservations(session)
            elif option == "5":
                _cancel_reservation(session)
            elif option == "6":
                clear_screen()
                print("Cerrando sesión...")
                active = False
            else:
                print("\n[Error]: Opción inválida. Ingrese un número del 1 al 6.")
                pause_screen()
        except (ValueError, PermissionError, InputCancelledError) as e:
            print(f"\n[Error]: {e}")
            pause_screen()
        except Exception as e:
            print(f"\n[Error inesperado]: {e}")
            pause_screen()


def _format_passenger_breakdown(passenger_count: int) -> str:
    """Formats passenger count showing the logged-in owner plus additional companions."""
    if passenger_count <= 1:
        return "1 pasajero (1 Titular, sin acompañantes)"
    return f"{passenger_count} pasajeros (1 Titular + {passenger_count - 1} acompañante(s))"


def _print_packages_with_destinations() -> list:
    """Lists available packages displaying their included destinations right next to each package."""
    packages = list_packages()
    if not packages:
        print("  No hay paquetes disponibles en este momento.")
        return []

    for p in packages:
        details = get_package_details(p.id)
        dest_names = [d["destination_name"] for d in details["destinations"]]
        dest_text = ", ".join(dest_names) if dest_names else "Sin destinos asignados"
        print(
            f"  [{p.id}] {p.name} | Destinos: {dest_text} "
            f"| Precio p/p: ${p.total_price:,.2f} | Fechas: {p.start_date} a {p.end_date} "
            f"| Cupos: {p.available_spots}"
        )
    return packages


def _browse_packages(session: dict):
    """Displays available packages with destinations and asks what action to take next."""
    clear_screen()
    print(SEPARATOR)
    print("   EXPLORAR PAQUETES")
    print(SEPARATOR)
    packages = _print_packages_with_destinations()
    if not packages:
        pause_screen()
        return

    print(f"\n{SUB_SEPARATOR}")
    print(NEXT_ACTION_TITLE)
    print(" 1. Ver itinerario detallado de un paquete")
    print(" 2. Reservar un paquete")
    print(BACK_TO_MENU_OPTION)
    print(SUB_SEPARATOR)
    sub_option = safe_input(SELECT_OPTION_PROMPT).strip()

    if sub_option == "1":
        _view_package_itinerary(session)
    elif sub_option == "2":
        _book_package(session)
    elif sub_option != "3":
        print(INVALID_OPTION_MSG)
        pause_screen()


def _view_package_itinerary(session: dict, preselected_id: int | None = None):
    """Displays the ordered itinerary of a package with destinations and prompts for the next action."""
    clear_screen()
    print(SEPARATOR)
    print("   VER ITINERARIO DE UN PAQUETE")
    print(SEPARATOR)

    if preselected_id is None:
        packages = _print_packages_with_destinations()
        if not packages:
            pause_screen()
            return
        package_id = read_positive_int("\nIngrese el ID del paquete para ver su itinerario: ")
    else:
        package_id = preselected_id

    details = get_package_details(package_id)
    clear_screen()
    print(SEPARATOR)
    print(f"   ITINERARIO DEL PAQUETE: {details['name'].upper()}")
    print(SEPARATOR)
    print(f" ID del paquete     : #{details['id']}")
    print(f" Precio por persona : ${details['total_price']:,.2f}")
    print(f" Fechas del viaje   : {details['start_date']} a {details['end_date']}")
    print(f" Cupos disponibles  : {details['available_spots']}")

    print(f"\n{SUB_SEPARATOR}")
    print(" DESTINOS DEL ITINERARIO (EN ORDEN)")
    print(SUB_SEPARATOR)
    if not details["destinations"]:
        print("  - Aún no hay destinos asignados a este paquete.")
    else:
        for idx, item in enumerate(details["destinations"], start=1):
            print(
                f"  Parada {idx}: {item['destination_name']}"
                f"\n            Fechas      : {item['start_date']} a {item['end_date']}"
                f"\n            Costo base  : ${item['base_cost']:,.2f}"
                f"\n            Descripción : {item['description']}\n"
            )

    print(SUB_SEPARATOR)
    print(NEXT_ACTION_TITLE)
    print(" 1. Reservar este paquete")
    print(" 2. Ver itinerario de otro paquete")
    print(BACK_TO_MENU_OPTION)
    print(SUB_SEPARATOR)
    sub_option = safe_input(SELECT_OPTION_PROMPT).strip()

    if sub_option == "1":
        _book_package(session, preselected_id=package_id)
    elif sub_option == "2":
        _view_package_itinerary(session)
    elif sub_option != "3":
        print(INVALID_OPTION_MSG)
        pause_screen()


def _collect_passengers_with_titular(
    titular_name: str, titular_email: str, extra_passengers: int
) -> list[dict]:
    """Registers the session owner as Passenger 1 and collects details for additional companions."""
    total_passengers = 1 + extra_passengers
    print(f"\n--- DATOS DEL PASAJERO 1 DE {total_passengers} (TITULAR DE LA RESERVA) ---")
    print(f"  Nombre completo : {titular_name}")
    print(f"  Correo          : {titular_email}")
    titular_age = read_int_range("  Edad del titular: ", 0, 120)
    titular_phone = read_phone("  Teléfono de contacto del titular: ")

    passengers_info = [
        {
            "name": titular_name,
            "age": titular_age,
            "phone": titular_phone,
            "email": titular_email,
        }
    ]

    for extra_idx in range(1, extra_passengers + 1):
        passenger_num = extra_idx + 1
        print(f"\n--- DATOS DEL PASAJERO {passenger_num} DE {total_passengers} (ACOMPAÑANTE {extra_idx}) ---")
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

    return passengers_info


def _print_full_reservation_receipt(
    session: dict,
    res_id: int,
    status_label: str,
    details: dict,
    passenger_count: int,
    passengers_info: list[dict],
) -> None:
    """Displays the complete reservation summary with trip details, services, pricing, policies, and booker."""
    clear_screen()
    user_id = session.get("id", session.get("user_id", "N/A"))
    dest_names = [d["destination_name"] for d in details["destinations"]]
    dest_text = " -> ".join(dest_names) if dest_names else "Por confirmar"

    unit_price = float(details["total_price"])
    total_cost = round(unit_price * passenger_count, 2)
    base_cost = round(total_cost / 1.19, 2)
    taxes_and_fees = round(total_cost - base_cost, 2)

    print(SEPARATOR)
    print("   COMPROBANTE Y RESUMEN DE RESERVACIÓN")
    print(SEPARATOR)
    print(f" Código de reserva : #RES-{res_id:04d} (ID #{res_id}) | Estado: {status_label.upper()}")
    print(f" Reservado por     : {session['name']} ({session['email']}) [ID Usuario: {user_id}]")

    print(f"\n{SUB_SEPARATOR}")
    print(" 1. DATOS DEL VIAJE Y PASAJEROS")
    print(SUB_SEPARATOR)
    print(f"  Paquete turístico   : {details['name']} (ID #{details['id']})")
    print(f"  Destino(s)          : {dest_text}")
    print(f"  Fechas ida y vuelta : {details['start_date']} al {details['end_date']}")
    print(f"  Cantidad pasajeros  : {_format_passenger_breakdown(passenger_count)}")
    if not passengers_info:
        print("    * Sin ficha detallada de pasajeros registrada.")
    else:
        for idx, p in enumerate(passengers_info, start=1):
            role_label = "Titular" if idx == 1 else f"Acompañante {idx - 1}"
            print(
                f"    * Pasajero {idx} ({role_label}): {p['name']} ({p['age']} años) "
                f"| Tel: {p['phone']} | Email: {p['email']}"
            )

    print(f"\n{SUB_SEPARATOR}")
    print(" 2. SERVICIOS INCLUIDOS")
    print(SUB_SEPARATOR)
    print("  - Vuelos y traslados internos entre los destinos del itinerario.")
    print("  - Alojamiento en hotel seleccionado durante todas las noches del paquete.")
    print("  - Actividades guiadas de aventura y entradas a parques/reservas.")
    print("  - Seguro integral de asistencia médica y accidentes en viaje.")

    print(f"\n{SUB_SEPARATOR}")
    print(" 3. DESGLOSE DEL PRECIO")
    print(SUB_SEPARATOR)
    print(f"  Tarifa por persona   : ${unit_price:,.2f} x {passenger_count} pasajero(s)")
    print(f"  Costo base paquete   : ${base_cost:,.2f}")
    print(f"  Impuestos y tasas    : ${taxes_and_fees:,.2f}")
    print("  Cargos adicionales   : $0.00 (Sin cargos ocultos)")
    print(f"  TOTAL PAGADO/FINAL   : ${total_cost:,.2f}")

    print(f"\n{SUB_SEPARATOR}")
    print(" 4. CONDICIONES Y POLÍTICAS")
    print(SUB_SEPARATOR)
    print("  - Cancelación : Gratuita hasta 48 horas antes de la salida con liberación de cupos.")
    print("  - Cambios     : Sujetos a disponibilidad de cupos en el paquete seleccionado.")
    print("  - Equipaje    : Incluye 1 maleta de bodega (23 kg) y 1 bolso de mano por pasajero.")
    print(SEPARATOR)


def _book_package(session: dict, preselected_id: int | None = None):
    """Books a package counting the logged-in user as Passenger 1 plus extra companions."""
    clear_screen()
    print(SEPARATOR)
    print("   RESERVAR UN PAQUETE TURÍSTICO")
    print(SEPARATOR)
    print(f" Titular de la reserva (Pasajero 1): {session['name']} ({session['email']})")

    if preselected_id is None:
        packages = _print_packages_with_destinations()
        if not packages:
            pause_screen()
            return
        package_id = read_positive_int("\nIngrese el ID del paquete a reservar: ")
    else:
        package_id = preselected_id

    details = get_package_details(package_id)
    extra_passengers = read_non_negative_int(
        "¿Cuántos pasajeros adicionales desea agregar? (0 = solo usted): "
    )
    passenger_count = 1 + extra_passengers

    user_id = int(session.get("id", session.get("user_id", 0)))
    validate_reservation_request(user_id, package_id, passenger_count)

    passengers_info = _collect_passengers_with_titular(
        session["name"], session["email"], extra_passengers
    )
    res_id = create_reservation(session, package_id, passenger_count, passengers_info)

    _print_full_reservation_receipt(
        session, res_id, "CONFIRMADA", details, passenger_count, passengers_info
    )

    print(f"\n{NEXT_ACTION_TITLE}")
    print(" 1. Ver mis reservas e historial")
    print(" 2. Reservar otro paquete")
    print(BACK_TO_MENU_OPTION)
    print(SUB_SEPARATOR)
    sub_option = safe_input(SELECT_OPTION_PROMPT).strip()

    if sub_option == "1":
        _view_my_reservations(session)
    elif sub_option == "2":
        _book_package(session)
    elif sub_option != "3":
        print(INVALID_OPTION_MSG)
        pause_screen()


def _resolve_reservation_pricing_and_destinations(item: dict) -> tuple[str, float]:
    """Resolves destination names and unit price for a reservation item."""
    r = item["reservation"]
    dest_list = list(item.get("destinations") or [])
    unit_price = float(item.get("unit_price") or item.get("total_price") or 0.0)

    if not dest_list or unit_price <= 0:
        try:
            details = get_package_details(r.package_id)
            if not dest_list:
                dest_list = [d["destination_name"] for d in details["destinations"]]
            if unit_price <= 0:
                unit_price = float(details["total_price"]) or sum(
                    float(d["base_cost"]) for d in details["destinations"]
                )
        except ValueError:
            dest_list = dest_list or ["Sin destinos"]

    dest_text = ", ".join(dest_list) if dest_list else "Sin destinos"
    return dest_text, unit_price


def _print_reservation_card(item: dict) -> None:
    """Prints a clean, uncrowded summary card for a single reservation."""
    r = item["reservation"]
    dest_text, unit_price = _resolve_reservation_pricing_and_destinations(item)
    total_cost = round(unit_price * r.passenger_count, 2)
    status_es = "CONFIRMADA" if r.status == "confirmed" else r.status.upper()

    print(f"  #RES-{r.id:04d} (ID #{r.id}) | {item['package_name']} (Paquete #{r.package_id})")
    print(f"    Destinos : {dest_text}")
    print(f"    Fechas   : {item['start_date']} al {item['end_date']}  (Reservado: {r.reservation_date})")
    print(f"    Estado   : {status_es} | Etapa: {r.travel_stage}")
    print(f"    Grupo    : {_format_passenger_breakdown(r.passenger_count)}")
    print(f"    Total    : ${total_cost:,.2f}  (${unit_price:,.2f} p/p)")
    print(SUB_SEPARATOR)


def _split_reservations_by_status(items: list[dict]) -> tuple[list[dict], list[dict]]:
    """Splits reservations into active and historical lists."""
    active_items = [
        item for item in items
        if item["reservation"].status == "confirmed" and item["reservation"].travel_stage != "completed"
    ]
    history_items = [
        item for item in items
        if item["reservation"].status == "cancelled" or item["reservation"].travel_stage == "completed"
    ]
    return active_items, history_items


def _print_reservation_section(title: str, section_items: list[dict], empty_msg: str) -> None:
    """Prints a titled reservation section with clean card separators."""
    print(f"\n[ {title} ({len(section_items)}) ]")
    print(SUB_SEPARATOR)
    if not section_items:
        print(f"  {empty_msg}")
        print(SUB_SEPARATOR)
        return

    for item in section_items:
        _print_reservation_card(item)


def _render_reservations_view(
    session: dict,
    active_items: list[dict],
    history_items: list[dict],
    view_mode: str,
) -> None:
    """Renders the reservations screen according to the selected filter mode."""
    clear_screen()
    print(SEPARATOR)
    print(f"   MIS RESERVAS E HISTORIAL - {session['name']}")
    print(f"   Titular: {session['email']}")
    print(f"   Resumen: {len(active_items)} Activa(s) | {len(history_items)} en Historial")
    print(SEPARATOR)

    if view_mode in ("all", "active"):
        _print_reservation_section(
            "RESERVAS ACTIVAS",
            active_items,
            "No tienes reservas activas actualmente.",
        )

    if view_mode in ("all", "history"):
        _print_reservation_section(
            "HISTORIAL DE RESERVAS (Canceladas / Completadas)",
            history_items,
            "No tienes reservas anteriores en tu historial.",
        )


def _choose_reservations_filter() -> str:
    """Prompts user to choose which group of reservations to display."""
    print("\nFiltrar vista de reservas:")
    print(" 1. Ver todas (Activas e Historial)")
    print(" 2. Ver solo reservas activas")
    print(" 3. Ver solo historial (Canceladas / Completadas)")
    choice = safe_input(SELECT_OPTION_PROMPT).strip()

    if choice == "2":
        return "active"
    if choice == "3":
        return "history"
    return "all"


def _inspect_reservation_receipt(session: dict, items: list[dict]) -> None:
    """Prompts for a reservation ID from the user's list and displays its full receipt and passengers."""
    res_id = read_positive_int("\nIngrese el ID de la reservación para ver su comprobante completo: ")
    selected = next((it for it in items if it["reservation"].id == res_id), None)
    if selected is None:
        print(f"\n[Error]: La reservación #{res_id} no pertenece a tu cuenta.")
        pause_screen()
        return

    r = selected["reservation"]
    details = get_package_details(r.package_id)
    _print_full_reservation_receipt(
        session,
        r.id,
        r.status,
        details,
        r.passenger_count,
        r.passengers_info or [],
    )
    pause_screen()


def _view_my_reservations(session: dict):
    """Displays clean, organized reservation cards with filter and detail inspection options."""
    view_mode = "all"

    while True:
        items = list_reservations_by_user_detailed(session)
        if not items:
            clear_screen()
            print(SEPARATOR)
            print(f"   MIS RESERVAS E HISTORIAL - {session['name']}")
            print(SEPARATOR)
            print("\nAún no tienes reservaciones registradas.")
            print(f"\n{SUB_SEPARATOR}")
            print(NEXT_ACTION_TITLE)
            print(" 1. Explorar paquetes disponibles")
            print(" 2. Volver al menú del cliente")
            print(SUB_SEPARATOR)
            empty_opt = safe_input(SELECT_OPTION_PROMPT).strip()
            if empty_opt == "1":
                _browse_packages(session)
            elif empty_opt != "2":
                print(INVALID_OPTION_MSG)
                pause_screen()
            return

        active_items, history_items = _split_reservations_by_status(items)
        _render_reservations_view(session, active_items, history_items, view_mode)

        print(f"\n{NEXT_ACTION_TITLE}")
        print(" 1. Ver comprobante y pasajeros de una reserva")
        print(" 2. Filtrar vista (Todas / Activas / Historial)")
        print(" 3. Reservar un nuevo paquete")
        print(" 4. Cancelar una reservación activa")
        print(" 5. Volver al menú del cliente")
        print(SUB_SEPARATOR)
        sub_option = safe_input(SELECT_OPTION_PROMPT).strip()

        if sub_option == "1":
            _inspect_reservation_receipt(session, items)
        elif sub_option == "2":
            view_mode = _choose_reservations_filter()
        elif sub_option == "3":
            _book_package(session)
            return
        elif sub_option == "4":
            _cancel_reservation(session)
        elif sub_option == "5":
            return
        else:
            print(INVALID_OPTION_MSG)
            pause_screen()


def _cancel_reservation(session: dict):
    """Lists active reservations for the client and cancels the selected reservation ID."""
    clear_screen()
    print(SEPARATOR)
    print("   CANCELAR UNA RESERVACIÓN")
    print(SEPARATOR)
    items = list_reservations_by_user_detailed(session)
    active_items, _ = _split_reservations_by_status(items)
    if not active_items:
        print("\nNo tienes reservaciones activas para cancelar.")
        pause_screen()
        return

    _print_reservation_section(
        "RESERVAS ACTIVAS DISPONIBLES PARA CANCELAR",
        active_items,
        "No tienes reservas activas.",
    )

    res_id = read_positive_int("\nIngrese el ID de la reservación a cancelar: ")
    cancel_my_reservation(session, res_id)
    print(f"\nLa reservación #RES-{res_id:04d} ha sido cancelada y los cupos fueron liberados.")
    pause_screen()