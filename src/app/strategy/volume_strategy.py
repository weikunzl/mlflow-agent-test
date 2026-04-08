"""Strategy Pattern — Geometric Volume Calculator

Demonstrates the Strategy pattern with two abstract methods:
  - match_type: determine whether this strategy can handle a given shape
  - calculate_volume: compute the volume and return a result dict
"""

from __future__ import annotations

import math
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .shapes import (
    ShapeData,
    SphereData,
    CylinderData,
    ConeData,
    CuboidData,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Strategy interface
# ---------------------------------------------------------------------------

class VolumeStrategy(ABC):
    """Abstract strategy with two responsibilities:
    1. match_type — decide whether this strategy handles the incoming shape
    2. calculate_volume — calculate volume and return a structured result
    """

    @abstractmethod
    def match_type(self, data: ShapeData) -> bool:
        """Return True if this strategy is responsible for *data*."""

    @abstractmethod
    def calculate_volume(self, data: ShapeData) -> Dict[str, Any]:
        """Compute volume and return ``{"shape": ..., "volume": ...}``."""


# ---------------------------------------------------------------------------
# Concrete strategies
# ---------------------------------------------------------------------------

class SphereVolumeStrategy(VolumeStrategy):
    """V = 4/3 * π * r³"""

    def match_type(self, data: ShapeData) -> bool:
        return data.shape_type == "sphere"

    def calculate_volume(self, data: ShapeData) -> Dict[str, Any]:
        assert isinstance(data, SphereData)
        volume = (4 / 3) * math.pi * data.radius ** 3
        logger.info("Sphere (r=%.4f) → volume=%.6f", data.radius, volume)
        return {
            "shape": "sphere",
            "params": {"radius": data.radius},
            "volume": round(volume, 6),
        }


class CylinderVolumeStrategy(VolumeStrategy):
    """V = π * r² * h"""

    def match_type(self, data: ShapeData) -> bool:
        return data.shape_type == "cylinder"

    def calculate_volume(self, data: ShapeData) -> Dict[str, Any]:
        assert isinstance(data, CylinderData)
        volume = math.pi * data.radius ** 2 * data.height
        logger.info(
            "Cylinder (r=%.4f, h=%.4f) → volume=%.6f",
            data.radius, data.height, volume,
        )
        return {
            "shape": "cylinder",
            "params": {"radius": data.radius, "height": data.height},
            "volume": round(volume, 6),
        }


class ConeVolumeStrategy(VolumeStrategy):
    """V = 1/3 * π * r² * h"""

    def match_type(self, data: ShapeData) -> bool:
        return data.shape_type == "cone"

    def calculate_volume(self, data: ShapeData) -> Dict[str, Any]:
        assert isinstance(data, ConeData)
        volume = (1 / 3) * math.pi * data.radius ** 2 * data.height
        logger.info(
            "Cone (r=%.4f, h=%.4f) → volume=%.6f",
            data.radius, data.height, volume,
        )
        return {
            "shape": "cone",
            "params": {"radius": data.radius, "height": data.height},
            "volume": round(volume, 6),
        }


class CuboidVolumeStrategy(VolumeStrategy):
    """V = l * w * h"""

    def match_type(self, data: ShapeData) -> bool:
        return data.shape_type == "cuboid"

    def calculate_volume(self, data: ShapeData) -> Dict[str, Any]:
        assert isinstance(data, CuboidData)
        volume = data.length * data.width * data.height
        logger.info(
            "Cuboid (l=%.4f, w=%.4f, h=%.4f) → volume=%.6f",
            data.length, data.width, data.height, volume,
        )
        return {
            "shape": "cuboid",
            "params": {
                "length": data.length,
                "width": data.width,
                "height": data.height,
            },
            "volume": round(volume, 6),
        }


# ---------------------------------------------------------------------------
# Context — holds and dispatches to the correct strategy
# ---------------------------------------------------------------------------

class VolumeCalculator:
    """Context that iterates registered strategies, finds the one whose
    ``match_type`` returns True, and delegates to its ``calculate_volume``.

    Usage::

        calc = VolumeCalculator()
        result = calc.calculate(SphereData(radius=3.0))
    """

    def __init__(self, strategies: Optional[List[VolumeStrategy]] = None) -> None:
        self._strategies: List[VolumeStrategy] = strategies or [
            SphereVolumeStrategy(),
            CylinderVolumeStrategy(),
            ConeVolumeStrategy(),
            CuboidVolumeStrategy(),
        ]

    def calculate(self, data: ShapeData) -> Dict[str, Any]:
        for strategy in self._strategies:
            if strategy.match_type(data):
                return strategy.calculate_volume(data)
        raise ValueError(f"No strategy registered for shape_type={data.shape_type!r}")


# ---------------------------------------------------------------------------
# Quick demo (python -m app.strategy.volume_strategy)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    calculator = VolumeCalculator()

    shapes: List[ShapeData] = [
        SphereData(radius=5.0),
        CylinderData(radius=3.0, height=10.0),
        ConeData(radius=3.0, height=10.0),
        CuboidData(length=4.0, width=5.0, height=6.0),
    ]

    for shape in shapes:
        result = calculator.calculate(shape)
        print(f"  {result['shape']:>10s}  volume = {result['volume']}")
