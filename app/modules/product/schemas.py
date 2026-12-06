from decimal import Decimal
from pydantic import field_validator
from app.common.schemas import BaseSchema

class ProductResponse(BaseSchema):
    """保险产品响应结果"""

    id: int
    name: str
    clause_name: str
    category: str
    insurer: str

    # 数据库允许为空，这里要求必填
    image_url: str
    description: str

    min_premium: Decimal | None
    max_premium: Decimal | None
    target_group: str | None

    highlights: list[str]
    status: str

    # 把 None 转成空列表
    @field_validator("highlights",mode="before")
    @classmethod
    def normalize_highlights(cls,value:list[str]|None)->list[str]:
        return value or[]
