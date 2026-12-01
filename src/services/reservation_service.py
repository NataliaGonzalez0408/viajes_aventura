from datetime import date

from src.domain.reservations import Reservation
from src.persistence.packages_dao import PackagesDAO
from src.persistence.reservations_dao import ReservationsDAO
from src.persistence.users_dao import UsersDAO
from src.services.permissions import require_admin

VALID_STATUSES = ("confirmed", "cancelled")

def _session_user_id(session: dict) -> int:
    """Extracts the user ID from the active session ('id' or 'user_id')."""
    user_id = session.get("id", session.get("user_id"))
    if user_id is None:
        raise PermissionError("Sesion invalida: no se encontró el ID de usuario.")
    return int(user_id)


def validate_reservation_request(
    target_user_id: int,
    package_id: int,
    passenger_count: int,
) -> None:
    """Validates user, package, and available spots before collecting passenger details."""
    if passenger_count < 1:
        raise ValueError("El número de pasajeros debe ser al menos 1.")

    user_dao = UsersDAO()
    if user_dao.get_by_id(target_user_id) is None:
        raise ValueError(f"El usuario {target_user_id} no existe.")

    pkg_dao = PackagesDAO()
    package = pkg_dao.get_by_id(package_id)
    if package is None:
        raise ValueError(f"El paquete {package_id} no existe.")

    if package.available_spots < passenger_count:
        raise ValueError("No hay suficientes plazas disponibles para este paquete.")


def create_reservation(
    session: dict,
    package_id: int,
    passenger_count: int = 1,
    passengers_info: list[dict] | None = None,
) -> int:
    """Creates a confirmed reservation with passenger details and updates available spots."""
    user_id = _session_user_id(session)

    pkg_dao = PackagesDAO()
    package = pkg_dao.get_by_id(package_id)
    if package is None:
        raise ValueError(f"El paquete {package_id} no existe.")

    if passenger_count < 1:
        raise ValueError("El número de pasajeros debe ser al menos 1.")
    if package.available_spots < passenger_count:
        raise ValueError("No hay suficientes plazas disponibles para este paquete.")

    reservation = Reservation(
        id=None,
        user_id=user_id,
        package_id=package_id,
        reservation_date=date.today().isoformat(),
        status="confirmed",
        passenger_count=passenger_count,
        passengers_info=passengers_info,
        travel_stage="pending",
    )

    res_dao = ReservationsDAO()
    created = res_dao.create(reservation)
    pkg_dao.update_spots(package_id, package.available_spots - passenger_count)
    return created.id


def create_reservation_by_admin(
    session: dict,
    target_user_id: int,
    package_id: int,
    passenger_count: int = 1,
    passengers_info: list[dict] | None = None,
) -> int:
    """Allows an administrator to create a confirmed reservation for a specific user."""
    require_admin(session)
    validate_reservation_request(target_user_id, package_id, passenger_count)

    pkg_dao = PackagesDAO()
    package = pkg_dao.get_by_id(package_id)
    if package is None:
        raise ValueError(f"El paquete {package_id} no existe.")

    reservation = Reservation(
        id=None,
        user_id=target_user_id,
        package_id=package_id,
        reservation_date=date.today().isoformat(),
        status="confirmed",
        passenger_count=passenger_count,
        passengers_info=passengers_info,
        travel_stage="pending",
    )

    res_dao = ReservationsDAO()
    created = res_dao.create(reservation)
    pkg_dao.update_spots(package_id, package.available_spots - passenger_count)
    return created.id


def list_reservations_by_user(session: dict) -> list[Reservation]:
    """Returns all reservations belonging to the active user session."""
    user_id = _session_user_id(session)
    res_dao = ReservationsDAO()
    return res_dao.get_by_user(user_id)

def list_reservations_by_user_detailed(session: dict) -> list[dict]:
    """Returns all reservations for the active user enriched with package details."""
    user_id = _session_user_id(session)
    res_dao = ReservationsDAO()
    pkg_dao = PackagesDAO()

    detailed = []
    for r in res_dao.get_by_user(user_id):
        package = pkg_dao.get_by_id(r.package_id)
        detailed.append(
            {
                "reservation": r,
                "package_name": package.name if package else f"Paquete #{r.package_id}",
                "start_date": package.start_date if package else "N/A",
                "end_date": package.end_date if package else "N/A",
                "total_price": package.total_price if package else 0.0,
            }
        )
    return detailed



def cancel_my_reservation(session: dict, reservation_id: int) -> None:
    """Cancels an active reservation owned by the current user and restores package spots."""
    user_id = _session_user_id(session)

    res_dao = ReservationsDAO()
    reservation = res_dao.get_by_id(reservation_id)
    if reservation is None or reservation.user_id != user_id:
        raise ValueError(f"La reserva {reservation_id} no se encontró en tu cuenta.")

    reservation.cancel()
    res_dao.update_status(reservation_id, reservation.status)

    pkg_dao = PackagesDAO()
    package = pkg_dao.get_by_id(reservation.package_id)
    if package is not None:
        pkg_dao.update_spots(
            reservation.package_id,
            package.available_spots + reservation.passenger_count,
        )


def list_all_reservations(session: dict) -> list[Reservation]:
    """Returns all reservations in the system for administrators."""
    require_admin(session)
    res_dao = ReservationsDAO()
    return res_dao.get_all()


def list_all_reservations_detailed(session: dict) -> list[dict]:
    """Returns all reservations enriched with the booker's name and email."""
    require_admin(session)
    res_dao = ReservationsDAO()
    user_dao = UsersDAO()

    detailed_reservations = []
    for r in res_dao.get_all():
        user = user_dao.get_by_id(r.user_id)
        detailed_reservations.append(
            {
                "reservation": r,
                "user_name": user.name if user else "Unknown",
                "user_email": user.email if user else "N/A",
            }
        )
    return detailed_reservations


def update_reservation_status(session: dict, reservation_id: int, status: str) -> None:
    """Updates the status of an existing reservation."""
    require_admin(session)

    clean_status = status.strip().lower()
    if clean_status not in VALID_STATUSES:
        raise ValueError(f"El estado debe ser uno de: {', '.join(VALID_STATUSES)}.")

    res_dao = ReservationsDAO()
    reservation = res_dao.get_by_id(reservation_id)
    if reservation is None:
        raise ValueError(f"La reserva {reservation_id} no existe.")

    res_dao.update_status(reservation_id, clean_status)



def delete_reservation(session: dict, reservation_id: int) -> None:
    """Deletes a reservation and restores package spots if it was confirmed."""
    require_admin(session)

    res_dao = ReservationsDAO()
    reservation = res_dao.get_by_id(reservation_id)
    if reservation is None:
        raise ValueError(f"Reservation {reservation_id} does not exist.")

    if reservation.status == "confirmed":
        pkg_dao = PackagesDAO()
        package = pkg_dao.get_by_id(reservation.package_id)
        if package is not None:
            pkg_dao.update_spots(
                reservation.package_id,
                package.available_spots + reservation.passenger_count,
            )

    res_dao.delete(reservation_id)    