from decimal import Decimal

from sqlalchemy import ARRAY, BigInteger, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.models import Base, CreateAtMixin, UpdateAtMixin


class Product(Base, CreateAtMixin, UpdateAtMixin):
    """贷款产品"""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    # 基础信息
    name: Mapped[str] = mapped_column(String(200))
    # 关联的资料文件，多份之间用 | 分隔
    clause_name: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(50))
    insurer: Mapped[str] = mapped_column(String(120))

    # 允许为空
    image_url: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)

    # 保费区间
    min_premium: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    max_premium: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))

    target_group: Mapped[str | None] = mapped_column(String(300))

    # PostgreSQL 文本数组
    highlights: Mapped[list[str] | None] = mapped_column(ARRAY(Text))

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        server_default="active",
    )
