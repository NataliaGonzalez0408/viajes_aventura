import math

from src.domain.packages import Package
from src.persistence.conexion import get_connection
from src.persistence.destinations_dao import DestinationsDAO
from src.persistence.packages_dao import PackagesDAO
from src.services.permissions import require_admin


def list_packages() -> list[Package]:
    """Returns all registered travel packages ordered by ID."""
    dao = PackagesDAO()
    return dao.get_all()


def get_package_details(package_id: int) -> dict:
    """Returns full details and assigned destinations for a given package ID."""
    if package_id <= 0:
        raise ValueError("El ID del paquete debe ser un entero positivo.")

    dao = PackagesDAO()
    package = dao.get_by_id(package_id)
    if package is None:
        raise ValueError(f"El paquete con ID {package_id} no existe.")

    destinations = dao.get_destinations_for_package(package_id)
    return {
        "id": package.id,
        "name": package.name,
        "start_date": package.start_date,
        "end_date": package.end_date,
        "total_price": package.total_price,
        "available_spots": package.available_spots,
        "destinations": [
            {
                "destination_id": d.id,
                "destination_name": d.name,
                "description": d.description,
                "base_cost": d.base_cost,
                "start_date": package.start_date,
                "end_date": package.end_date,
            }
            for d in destinations
        ],
    }


def create_package(
    session: dict | None,
    name: str,
    start_date: str,
    end_date: str,
    total_price: float = 0.0,
    available_spots: int = 10,
    destination_ids: list[int] | None = None,
) -> int:
    """Creates a new package after validating admin permissions and package data."""
    require_admin(session)

    dest_ids = destination_ids or []
    dest_dao = DestinationsDAO()
    destinations = []
    for dest_id in dest_ids:
        dest = dest_dao.get_by_id(dest_id)
        if dest is None:
            raise ValueError(f"El destino con ID {dest_id} no existe.")
        destinations.append(dest)

    package = Package(
        id=None,
        name=name,
        start_date=start_date,
        end_date=end_date,
        total_price=float(total_price),
        available_spots=int(available_spots),
    )

    if destinations and math.isclose(float(total_price), 0.0, abs_tol=1e-9):
        package.calculate_total_price(destinations)

    pkg_dao = PackagesDAO()
    created = pkg_dao.create(package, dest_ids)
    return created.id


def assign_destination_to_package(
    session: dict | None,
    package_id: int,
    destination_id: int,
    start_date: str | None = None,
    end_date: str | None = None,
) -> None:
    """Links an existing destination to an existing package and updates total price."""
    require_admin(session)

    if start_date and end_date and end_date < start_date:
        raise ValueError("La fecha de finalización no puede ser anterior a la fecha de inicio.")

    pkg_dao = PackagesDAO()
    package = pkg_dao.get_by_id(package_id)
    if package is None:
        raise ValueError(f"El paquete con ID {package_id} no existe.")

    if start_date and start_date < package.start_date:
        raise ValueError("La fecha de inicio del destino no puede ser anterior a la fecha de inicio del paquete.")
    if end_date and end_date > package.end_date:
        raise ValueError("La fecha de finalización del destino no puede ser posterior a la fecha de finalización del paquete.")

    dest_dao = DestinationsDAO()
    destination = dest_dao.get_by_id(destination_id)
    if destination is None:
        raise ValueError(f"El destino con ID {destination_id} no existe.")

    current_destinations = pkg_dao.get_destinations_for_package(package_id)
    if any(d.id == destination_id for d in current_destinations):
        raise ValueError("Este destino ya está asignado al paquete.")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO package_destinations (package_id, destination_id)
            VALUES (?, ?);
            """,
            (package_id, destination_id),
        )
        new_total = package.total_price + destination.base_cost
        cursor.execute(
            "UPDATE packages SET total_price = ? WHERE id = ?;",
            (new_total, package_id),
        )
        conn.commit()



def update_package(
    session: dict | None,
    package_id: int,
    name: str,
    start_date: str,
    end_date: str,
    total_price: float,
    available_spots: int,
) -> Package:
    """Updates an existing travel package after validating admin permissions and values."""
    require_admin(session)

    pkg_dao = PackagesDAO()
    if pkg_dao.get_by_id(package_id) is None:
        raise ValueError(f"Package with ID {package_id} does not exist.")

    updated = Package(
        id=package_id,
        name=name,
        start_date=start_date,
        end_date=end_date,
        total_price=float(total_price),
        available_spots=int(available_spots),
    )
    return pkg_dao.update(updated)


def delete_package(session: dict | None, package_id: int) -> None:
    """Deletes a travel package if it has no associated reservations."""
    require_admin(session)

    pkg_dao = PackagesDAO()
    if pkg_dao.get_by_id(package_id) is None:
        raise ValueError(f"Package with ID {package_id} does not exist.")

    if pkg_dao.has_reservations(package_id):
        raise ValueError("Cannot delete a package that has existing reservations.")

    pkg_dao.delete(package_id)    
    