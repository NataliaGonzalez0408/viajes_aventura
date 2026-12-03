from src.domain.destinations import Destination
from src.domain.validators import validate_date_str, validate_descriptive_text


class Package:
    """Represents a travel package with dates, pricing, and spot availability."""

    def __init__(
        self,
        id: int | None,
        name: str,
        start_date: str,
        end_date: str,
        total_price: float = 0.0,
        available_spots: int = 0,
    ):
        clean_start = validate_date_str(start_date, label="La fecha de inicio")
        clean_end = validate_date_str(end_date, label="La fecha de finalización")
        if clean_end < clean_start:
            raise ValueError("La fecha de finalización no puede ser anterior a la fecha de inicio.")
        if isinstance(total_price, bool) or not isinstance(total_price, (int, float)) or total_price < 0:
            raise ValueError("El precio total no puede ser negativo.")
        if isinstance(available_spots, bool) or not isinstance(available_spots, int) or available_spots < 0:
            raise ValueError("Los lugares disponibles no pueden ser negativos.")

        self.id = id
        self.name = validate_descriptive_text(name, field_label="El nombre del paquete", min_length=3)
        self.start_date = clean_start
        self.end_date = clean_end
        self.total_price = float(total_price)
        self.available_spots = int(available_spots)

    def calculate_total_price(self, destinations: list[Destination]) -> float:
        """Calculates and updates the package total price based on its destinations."""
        self.total_price = sum(dest.base_cost for dest in destinations)
        return self.total_price

    def validate_itinerary(self, destinations: list[Destination]) -> None:
        """Validates that the package has at least 2 destinations."""
        if len(destinations) < 2:
            raise ValueError("Un paquete debe incluir al menos 2 destinos.")

    def has_available_spots(self, quantity: int = 1) -> bool:
        """Checks if there are enough spots available in the package."""
        if quantity < 1:
            raise ValueError("La cantidad debe ser al menos 1.")
        return self.available_spots >= quantity

    def reserve_spot(self, quantity: int = 1) -> None:
        """Decrements available spots by quantity if enough spots are available."""
        if not self.has_available_spots(quantity):
            raise ValueError("No hay suficientes lugares disponibles para este paquete.")
        self.available_spots -= quantity

    def release_spots(self, quantity: int = 1) -> None:
        """Increments available spots by quantity (e.g., when a reservation is cancelled)."""
        if quantity < 1:
            raise ValueError("La cantidad debe ser al menos 1.")
        self.available_spots += quantity

    def to_tuple(self) -> tuple:
        """Returns package attributes as a tuple for database insertion."""
        return (
            self.name,
            self.start_date,
            self.end_date,
            self.total_price,
            self.available_spots,
        )