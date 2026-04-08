"""Geometric Volume Calculator — WITHOUT Strategy Pattern

Same functionality as volume_strategy.py but implemented with a single
function that uses if/elif branching to dispatch by shape_type.

This serves as a contrast to the Strategy Pattern version, highlighting
the trade-offs: simpler to read for a small number of shapes, but harder
to extend — every new shape requires modifying the existing function.
"""

from __future__ import annotations

import math
import logging
from typing import Any, Dict, List

from .shapes import (
    ShapeData,
    SphereData,
    CylinderData,
    ConeData,
    CuboidData,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# All logic condensed into one function with if/elif branching
# ---------------------------------------------------------------------------

def calculate_volume(data: ShapeData) -> Dict[str, Any]:
    """Determine shape type and compute volume in a single function."""

    if data.shape_type == "sphere":
        assert isinstance(data, SphereData)
        volume = (4 / 3) * math.pi * data.radius ** 3
        logger.info("Sphere (r=%.4f) → volume=%.6f", data.radius, volume)
        return {
            "shape": "sphere",
            "params": {"radius": data.radius},
            "volume": round(volume, 6),
        }

    elif data.shape_type == "cylinder":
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

    elif data.shape_type == "cone":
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

    elif data.shape_type == "cuboid":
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

    else:
        raise ValueError(f"Unsupported shape_type={data.shape_type!r}")


# ---------------------------------------------------------------------------
# Quick demo (python -m app.strategy.volume_no_strategy)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    shapes: List[ShapeData] = [
        SphereData(radius=5.0),
        CylinderData(radius=3.0, height=10.0),
        ConeData(radius=3.0, height=10.0),
        CuboidData(length=4.0, width=5.0, height=6.0),
    ]

    for shape in shapes:
        result = calculate_volume(shape)
        print(f"  {result['shape']:>10s}  volume = {result['volume']}")
