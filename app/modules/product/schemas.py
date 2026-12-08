from decimal import Decimal
from pydantic import field_validator
from app.common.schemas import BaseSchema

class ProductResponse(BaseSchema):
    """贷款产品响应结果"""

    id: int
    name: str
    clause_name: str
    category: str
    insurer: str

    # 贷款产品没有配图，数据库里为空，前端会显示分类名代替图片
    image_url: str | None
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
