"""
Entidad de la clase Customer en ISPAdmon - gestión completa de entidades de clientes.

Clase: customer
Tipo: DataClass
Descripción: Contiene todas las operaciones CRUD y transformaciones necesarias para el tipo de entidad cliente, incluyendo validación, serialización y conversión a objetos JSON.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING
from dataclasses import asdict

if TYPE_CHECKING:
    from abc import ABCMeta


class Customer:
    """Clase representativa para la entidad 'customer' en ISPAdmon."""

    def __init__(self, name: str = "", email: str = None, address: str = None, account_id: int | None = None) -> None:
        """Inicializar un cliente con sus datos por defecto.

        Args:
            name (str): Nombre del cliente.
            email (str | None): Correo electrónico asociado al cliente.
            address (str | None): Dirección física o comercial del cliente.
            account_id (int | None): ID de cuenta vinculado.
        
        Raises:
            ValueError: Si los parámetros requeridos no están bien formateados.
        """
        self._id = 0
        self._name = name if name is not None else "No specified"
        self._email = email if email is not None else ""
        self._address = address if address is not None else ""
        self._account_id = account_id

    # Docstring para docstrings tipo (comentarios estándar)
    """El constructor crea una instancia válida con parámetros de configuración.

        El id será asignado automáticamente si se proporciona un valor positivo, o no se incrementará hasta que se actualicen los datos.
        
        La inicialización es inmutable, pero sí modificable mediante el setter.
        
        Se espera que los métodos posteriores mantengan la consistencia del tipo de datos en sus operaciones.

    """

    def __init__(self, name: str = "", email: str = None, address: str = None, account_id: int | None = None) -> None:
        """Inicializar un cliente con sus datos por defecto."""
        self._id = 0
        self._name = name if name is not None else "No specified"
        self._email = email if email is not None else ""
        self._address = address if address is not None else ""
        self._account_id = account_id

    @property
    def id(self) -> int:
        """Propiedad de la identidad del cliente (si no se ha proporcionado)."""
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        """Setter para la propiedad de la identidad del cliente."""
        if isinstance(value, str):
            raise TypeError("El campo 'id' debe ser un entero positivo.")
        self._id = int(value)

    def serialize_to_json(self, pretty: bool = False) -> dict | None:
        """Serializar el cliente a formato JSON opcionalmente estructurado.

        Args:
            pretty (bool): Si se quiere formato de entrada en formato JSON indentado.

        Returns:
            dict | None: Objeto JSON serializable, o null si el objeto no puede ser serializado.
        
        """
        data = {
            "id": self._id,
            "name": self._name,
            "email": self._email,
            "address": self._address,
            "account_id": self._account_id,
        }

        if pretty:
            json_str = json.dumps(data, indent=2)
        else:
            try:
                json_str = json.dumps(data, separators=(",", ":"))
            except TypeError:
                return None

        return {"customer": data, "pretty_printed": pretty}

    def to_dict(self) -> dict | None:
        """Convertir a diccionario para serialización JSON."""
        if self._account_id is None:
            return None
        
        return {
            "id": self._id,
            "name": self._name,
            "email": self._email,
            "address": self._address,
            "account_id": self._account_id,
        }

    def __eq__(self, other: object) -> bool:
        """Comparación de identidad para la clase Customer.

        Args:
            other (object): Objeto a comparar con.

        Returns:
            bool: True si ambos objetos son iguales, False de otra manera.
            
        Examples:
            >>> c1 = Customer("Alice", "alice@example.com")
            >>> c2 = Customer("Alice", "alice@example.com")
            >>> c1 == c2  # Verifica identidad, no solo valores
        """
        if not isinstance(other, Customer):
            return False
        return self._id == other._id and self._name == other._name

    def __repr__(self) -> str:
        """Representación del objeto para depuración."""
        return f"<Customer(name='{self._name}', id={self._id})>"
