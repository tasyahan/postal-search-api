import pandas as pd

from src.database.session import SessionLocal

from src.areas.models import (
    Province,
    Region,
    PostalCode,
    RegionLevel
)


def import_data():

    print("🚀 Starting import process...")

    db = SessionLocal()

    try:

        df = pd.read_csv(
            "src/data/full.csv"
        )

        total_rows = len(df)

        print("📄 CSV loaded successfully")

        print(
            f"📦 Total rows found: "
            f"{total_rows}"
        )

        province_map = {}

        city_map = {}

        district_map = {}

        subdistrict_map = {}

        postal_batch = []

        for index, row in df.iterrows():

            province_id = int(
                row["prov_id"]
            )

            if province_id not in province_map:

                province = Province(
                    id_province=province_id,

                    province_name=str(
                        row["prov_name"]
                    ).strip()
                )

                db.add(province)

                province_map[
                    province_id
                ] = True

            city_external_id = int(
                row["city_id"]
            )

            city_key = (
                city_external_id,
                RegionLevel.CITY.value
            )

            if city_key not in city_map:

                city = Region(
                    external_id=
                    city_external_id,

                    province_id=
                    province_id,

                    parent_id=None,

                    level=
                    RegionLevel.CITY,

                    region_name=str(
                        row["city_name"]
                    ).strip()
                )

                db.add(city)

                db.flush()

                city_map[
                    city_key
                ] = city.id_region

            district_external_id = int(
                row["dis_id"]
            )

            district_key = (
                district_external_id,
                RegionLevel.DISTRICT.value
            )

            if district_key not in district_map:

                district = Region(
                    external_id=
                    district_external_id,

                    province_id=
                    province_id,

                    parent_id=
                    city_map[city_key],

                    level=
                    RegionLevel.DISTRICT,

                    region_name=str(
                        row["dis_name"]
                    ).strip()
                )

                db.add(district)

                db.flush()

                district_map[
                    district_key
                ] = district.id_region

            subdistrict_external_id = int(
                row["subdis_id"]
            )

            subdistrict_key = (
                subdistrict_external_id,
                RegionLevel.SUBDISTRICT.value
            )

            if (
                subdistrict_key
                not in subdistrict_map
            ):

                subdistrict = Region(
                    external_id=
                    subdistrict_external_id,

                    province_id=
                    province_id,

                    parent_id=
                    district_map[
                        district_key
                    ],

                    level=
                    RegionLevel.SUBDISTRICT,

                    region_name=str(
                        row["subdis_name"]
                    ).strip()
                )

                db.add(subdistrict)

                db.flush()

                subdistrict_map[
                    subdistrict_key
                ] = subdistrict.id_region

            postal = PostalCode(
                id_postal_code=int(
                    row["postal_id"]
                ),

                region_id=
                subdistrict_map[
                    subdistrict_key
                ],

                postal_code=str(
                    row["postal_code"]
                ).strip()
            )

            postal_batch.append(postal)

            if (index + 1) % 1000 == 0:

                db.bulk_save_objects(
                    postal_batch
                )

                db.commit()

                postal_batch = []

                print(
                    f"⏳ Processed "
                    f"{index + 1}/"
                    f"{total_rows} rows..."
                )

        if postal_batch:

            db.bulk_save_objects(
                postal_batch
            )

            db.commit()

        print(
            "✅ Import completed successfully"
        )

        print(
            f"🎉 Total imported rows: "
            f"{total_rows}"
        )

    except Exception as error:

        db.rollback()

        print("❌ Import failed")

        print(f"🔥 Error: {error}")

    finally:

        db.close()

        print(
            "🔒 Database connection closed"
        )


if __name__ == "__main__":
    import_data()