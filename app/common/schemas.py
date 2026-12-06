from typing import TypeVar, Generic

from pydantic import BaseModel, ConfigDict


# 支持直接从 ORM 对象读取属性
class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


T=TypeVar("T")

# 通用分页结果
class PageResult(BaseSchema,Generic[T]):
    items:list[T]
    page:int
    page_size:int
    total:int
