from decimal import Decimal

from fastapi.encoders import jsonable_encoder
from langchain.tools import tool

from app.infra.database import AsyncSessionFactory
from app.modules.product.models import Product
from app.modules.product.service import ProductService


@tool
# 查询候选贷款产品
async def query_candidate_products(
    categories: list[str],
    premium_min: Decimal | None = None,
    limit_per_category: int = 5
):
    """
    根据贷款类型查询可用于推荐的候选贷款产品。当用户咨询具体贷款产品或需要贷款产品推荐时使用。

    Args:
        categories: 贷款类型列表，可选值为 consumer（消费贷）、mortgage（住房贷款）、auto（汽车贷款）、
            business（经营贷款）、education（助学贷款）、rural（涉农贷款）、commercial（商业用房贷款）、
            loan（贷款通用资料，不是具体产品）。
        premium_min: 最低贷款金额上限，可选参数，一般不传。
        limit_per_category: 每种贷款类型最多返回的产品数量，可选参数，默认5。
    """

    async with AsyncSessionFactory() as session:
        # 1.初始化Service
        service = ProductService(session)
        # 2.调用Service，得到候选产品
        products: list[Product] = await service.list_candidates(
            categories,
            premium_min,
            limit_per_category
        )
        # 3.返回给AI，最好把Product处理成json返回
        return jsonable_encoder(products)



@tool
# 查询贷款产品条款
async def query_product_clause(
        query: str,
        k: int,
        product_id: int,
) -> str:
    """查询指定贷款产品的条款内容。

    Args:
        query: 需要从贷款条款中查询的问题。
        product_id: 贷款产品ID。
    """
    from app.rag import retriever

    chunks = await retriever.retrieve(query, k, product_id)
    if not chunks:
        return "没有查询到相关贷款条款。"

    return "\n\n".join(
        f"章节：{' > '.join(chunk.section_path)}\n"
        f"内容：{chunk.content}"
        for chunk in chunks
    )