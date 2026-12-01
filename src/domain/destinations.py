class Destination:
    """Represents a travel destination with its base cost, details, and active status."""

    def __init__(
        self,
        id: int | None,
        name: str,
        description: str,
        base_cost: float,
        active: bool = True,
    ):
        if not name or not name.strip():
            raise ValueError("El nombre del destino no puede estar vacío.")
        if base_cost < 0:
            raise ValueError("El costo base no puede ser negativo.")

        self.id = id
        self.name = name.strip()
        self.description = description.strip() if description else ""
        self.base_cost = base_cost
        self.active = bool(active)

    def update_info(self, name: str, description: str, base_cost: float) -> None:
        """Updates the destination's name, description, and base cost."""
        if not name or not name.strip():
            raise ValueError("El nombre del destino no puede estar vacío.")
        if base_cost < 0:
            raise ValueError("El costo base no puede ser negativo.")

        self.name = name.strip()
        self.description = description.strip() if description else ""
        self.base_cost = base_cost

    def deactivate(self) -> None:
        """Marks the destination as inactive so it cannot be added to new packages."""
        if not self.active:
            raise ValueError("El destino ya está desactivado.")
        self.active = False

    def activate(self) -> None:
        """Marks the destination as active."""
        if self.active:
            raise ValueError("El destino ya está activo.")
        self.active = True

    def to_tuple(self) -> tuple:
        """Returns destination attributes as a tuple for database insertion."""
        return (self.name, self.description, self.base_cost, int(self.active))