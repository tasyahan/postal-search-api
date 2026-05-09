from sqlalchemy import (
    Column,
    BigInteger,
    String,
    ForeignKey,
    Enum,
    Index,
    UniqueConstraint
)

from sqlalchemy.orm import relationship

from src.database.base import Base
from src.database.mixins import TimestampMixin

import enum


class RegionLevel(str, enum.Enum):
    CITY = "CITY"
    DISTRICT = "DISTRICT"
    SUBDISTRICT = "SUBDISTRICT"


class Province(Base,TimestampMixin):
    __tablename__ = "provinces"

    id_province = Column(
        BigInteger,
        primary_key=True
    )

    province_name = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True
    )

    regions = relationship(
        "Region",
        back_populates="province"
    )


class Region(Base, TimestampMixin):
    __tablename__ = "regions"

    id_region = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    external_id = Column(
        BigInteger,
        nullable=False
    )

    province_id = Column(
        BigInteger,
        ForeignKey("provinces.id_province"),
        nullable=False
    )

    parent_id = Column(
        BigInteger,
        ForeignKey("regions.id_region"),
        nullable=True
    )

    level = Column(
        Enum(RegionLevel),
        nullable=False
    )

    region_name = Column(
        String(255),
        nullable=False
    )

    province = relationship(
        "Province",
        back_populates="regions"
    )

    parent = relationship(
        "Region",
        remote_side=[id_region],
        backref="children"
    )

    postal_codes = relationship(
        "PostalCode",
        back_populates="region"
    )

    __table_args__ = (

        UniqueConstraint(
            "external_id",
            "level",
            name="uq_external_level"
        ),

        Index(
            "idx_region_parent_level",
            "parent_id",
            "level"
        ),

        Index(
            "idx_region_name",
            "region_name"
        ),
    )


class PostalCode(Base,TimestampMixin):
    __tablename__ = "postal_codes"

    id_postal_code = Column(
        BigInteger,
        primary_key=True
    )

    region_id = Column(
        BigInteger,
        ForeignKey("regions.id_region"),
        nullable=False
    )

    postal_code = Column(
        String(10),
        nullable=False
    )

    region = relationship(
        "Region",
        back_populates="postal_codes"
    )

    __table_args__ = (
        Index(
            "idx_postal_code",
            "postal_code"
        ),
    )