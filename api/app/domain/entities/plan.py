"""Entidad de dominio Plan.

Refleja la tabla `planes` de PostgreSQL. El campo `id` es un `int`
porque la base de datos usa `BIGSERIAL`. El `precio_mensual` es
`Decimal` para evitar errores de redondeo al calcular totales.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Plan:
    """Plan comercial ofrecido a los clientes del ISP.

    Attributes:
        id: Identificador del plan. Puede ser None antes de persistir.
        nombre: Nombre comercial del plan.
        velocidad_bajada_mbps: Velocidad de bajada en Mbps.
        velocidad_subida_mbps: Velocidad de subida en Mbps.
        precio_mensual: Precio mensual del plan.
        activo: Indica si el plan está disponible para nuevos servicios.
    """

    nombre: str
    velocidad_bajada_mbps: int
    velocidad_subida_mbps: int
    precio_mensual: Decimal
    activo: bool = True
    id: int | None = None

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise ValueError("El nombre del plan no puede estar vacío.")
        if self.velocidad_bajada_mbps <= 0:
            raise ValueError("La velocidad de bajada debe ser positiva.")
        if self.velocidad_subida_mbps <= 0:
            raise ValueError("La velocidad de subida debe ser positiva.")
        if self.precio_mensual < 0:
            raise ValueError("El precio mensual no puede ser negativo.")
        if not isinstance(self.precio_mensual, Decimal):
            self.precio_mensual = Decimal(str(self.precio_mensual))
