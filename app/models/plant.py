import enum

from sqlalchemy import Column, Enum, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from ..db.base import Base


class SunRequirementEnum(str, enum.Enum):
    full_sun = "full_sun"
    partial_shade = "partial_shade"
    shade = "shade"


class WaterNeedEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class MaintenanceLevelEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class WindToleranceEnum(str, enum.Enum):
    exposed = "exposed"
    sheltered = "sheltered"
    both = "both"


class CostLevelEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


plant_soil = Table(
    "plant_soil",
    Base.metadata,
    Column("plant_id", ForeignKey("plants.id"), primary_key=True),
    Column("soil_type_id", ForeignKey("soil_types.id"), primary_key=True),
)


plant_climate = Table(
    "plant_climate",
    Base.metadata,
    Column("plant_id", ForeignKey("plants.id"), primary_key=True),
    Column("climate_zone_id", ForeignKey("climate_zones.id"), primary_key=True),
)


class Plant(Base):
    __tablename__ = "plants"

    id = Column(Integer, primary_key=True, index=True)
    name_tr = Column(String, nullable=False)
    name_latin = Column(String, nullable=False)
    sun_requirement = Column(Enum(SunRequirementEnum), nullable=False)
    water_need = Column(Enum(WaterNeedEnum), nullable=False)
    maintenance_level = Column(Enum(MaintenanceLevelEnum), nullable=False)
    wind_tolerance = Column(Enum(WindToleranceEnum), nullable=False)
    cost_level = Column(Enum(CostLevelEnum), nullable=False)
    description = Column(String, nullable=True)

    soil_types = relationship("SoilType", secondary=plant_soil, back_populates="plants")
    climate_zones = relationship(
        "ClimateZone", secondary=plant_climate, back_populates="plants"
    )


class SoilType(Base):
    __tablename__ = "soil_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    plants = relationship("Plant", secondary=plant_soil, back_populates="soil_types")


class ClimateZone(Base):
    __tablename__ = "climate_zones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    plants = relationship("Plant", secondary=plant_climate, back_populates="climate_zones")
