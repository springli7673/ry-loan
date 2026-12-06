
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Product


class ProductRepository:
    def __init__(self,session:AsyncSession):
        self.session = session

    async def query_by_category(
            self,
            category: str | None = None,
    ) -> list[Product]:
        # 动态条件查询已上架的商品
        conditions = [Product.status == 'active']
        if category:
            conditions.append(Product.category == category)

        result=await self.session.execute(
            select(Product)
            .where(*conditions)
            .order_by(Product.id.asc())
        )

        return result.scalars().all()

    # 根据分类和最低保费查询有限数量的产品
    async def find_limited_by_category(
        self,
        category: str,
        premium_min: Decimal | None,
        limit: int,
    ) -> list[Product]:
        conditions = [
            Product.status == "active",
            Product.category == category,
        ]
        if premium_min is not None:
            conditions.append(Product.min_premium < premium_min)

        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            # 最低保费升序，NULL 排最后
            .order_by(
                Product.min_premium.asc().nullslast(),
                Product.id.asc(),
            )
            .limit(limit)
        )
        return products.all()
