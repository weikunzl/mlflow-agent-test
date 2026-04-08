"""Pydantic data models for geometric shapes.

Shared by both the Strategy-pattern and non-Strategy-pattern volume calculators.
"""

from __future__ import annotations

from pydantic import BaseModel, field_validator


class ShapeData(BaseModel):
    """Base payload carried by every shape request."""
    shape_type: str


class SphereData(ShapeData):
    """Sphere defined by its radius."""
    shape_type: str = "sphere"
    radius: float

    @field_validator("radius")
    @classmethod
    def positive_radius(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("radius must be positive")
        return v


class CylinderData(ShapeData):
    """Cylinder defined by radius and height."""
    shape_type: str = "cylinder"
    radius: float
    height: float

    @field_validator("radius", "height")
    @classmethod
    def positive_values(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("radius and height must be positive")
        return v


class ConeData(ShapeData):
    """Cone defined by radius and height."""
    shape_type: str = "cone"
    radius: float
    height: float

    @field_validator("radius", "height")
    @classmethod
    def positive_values(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("radius and height must be positive")
        return v


class CuboidData(ShapeData):
    """Cuboid (rectangular prism) defined by length, width, and height."""
    shape_type: str = "cuboid"
    length: float
    width: float
    height: float

    @field_validator("length", "width", "height")
    @classmethod
    def positive_values(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("length, width, and height must be positive")
        return v
