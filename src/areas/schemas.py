from pydantic import BaseModel
from typing import List, Optional


class AreaItemResponse(BaseModel):
    id_region: int
    province_name: str
    city: Optional[str] = None
    district: Optional[str] = None
    subdistrict: Optional[str] = None
    postal_code: Optional[str] = None

    class Config:
        from_attributes = True


class SearchResponse(BaseModel):
    message: str
    page: int
    page_size: int
    total_data: int
    data: List[AreaItemResponse]