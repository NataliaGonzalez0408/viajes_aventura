from src.domain.validators import validate_descriptive_text


class Destination:
    """Represents a travel destination with its base cost, details, and active status."""

    def __init__(
        self,
        id: int | None,
        name: str,
        description: str,
        base_cost: float,
        active: bool = True,
        strict: bool = True,
    ):
        if isinstance(base_cost, bool) or not isinstance(base_cost, (int, float)) or base_cost < 0:
            raise ValueError("El costo base debe ser un número mayor o igual a 0.")

        self.id = id
        if strict:
            self.name = validate_descriptive_text(
                name, field_label="El nombre del destino", min_length=3
            )
            self.description = validate_descriptive_text(
                description, field_label="La descripción del destino", min_length=5
            )
        else:
            self.name = str(name).strip()
            self.description = str(description).strip()

        self.base_cost = float(base_cost)
        self.active = bool(active)

    def update_info(self, name: str, description: str, base_cost: float) -> None:
        """Updates the destination's name, description, and base cost."""
        if isinstance(base_cost, bool) or not isinstance(base_cost, (int, float)) or base_cost < 0:
            raise ValueError("El costo base debe ser un número mayor o igual a 0.")

        self.name = validate_descriptive_text(
            name, field_label="El nombre del destino", min_length=3
        )
        self.description = validate_descriptive_text(
            description, field_label="La descripción del destino", min_length=5
        )
        self.base_cost = float(base_cost)

    def deactivate(self) -> None:
        if not self.active:
            raise ValueError("El destino ya está desactivado.")
        self.active = False

    def activate(self) -> None:
        if self.active:
            raise ValueError("El destino ya está activo.")
        self.active = True

    def to_tuple(self) -> tuple:
        return (self.name, self.description, self.base_cost, int(self.active))