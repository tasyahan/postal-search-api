# src/areas/repository.py

from sqlalchemy import or_
from sqlalchemy.orm import Session, aliased

from src.areas.models import (
    Province,
    Region,
    PostalCode,
    RegionLevel
)


PAGE_SIZE = 25


def search_areas_repository(
    db: Session,
    q: str,
    page: int = 1
):
    keyword = f"%{q}%"

    city_alias = aliased(Region)

    district_alias = aliased(Region)

    subdistrict_alias = aliased(Region)

    query = (
        db.query(
            subdistrict_alias.id_region.label(
                "id_region"
            ),

            Province.province_name.label(
                "province_name"
            ),

            city_alias.region_name.label(
                "city"
            ),

            district_alias.region_name.label(
                "district"
            ),

            subdistrict_alias.region_name.label(
                "subdistrict"
            ),

            PostalCode.postal_code.label(
                "postal_code"
            )
        )

        .join(
            Province,
            Province.id_province ==
            subdistrict_alias.province_id
        )

        .join(
            district_alias,
            district_alias.id_region ==
            subdistrict_alias.parent_id
        )

        .join(
            city_alias,
            city_alias.id_region ==
            district_alias.parent_id
        )

        .outerjoin(
            PostalCode,
            PostalCode.region_id ==
            subdistrict_alias.id_region
        )

        .filter(
            subdistrict_alias.level ==
            RegionLevel.SUBDISTRICT
        )

        .filter(
            or_(
                Province.province_name.ilike(keyword),

                city_alias.region_name.ilike(keyword),

                district_alias.region_name.ilike(keyword),

                subdistrict_alias.region_name.ilike(keyword),

                PostalCode.postal_code.ilike(keyword)
            )
        )
    )

    total = query.count()

    results = (
        query
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )

    return {
        "message": "Data retrieved successfully",
        "page": page,
        "page_size": PAGE_SIZE,
        "total_data": total,
        "data": results
    }