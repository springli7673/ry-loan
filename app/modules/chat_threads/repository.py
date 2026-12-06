from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import ChatThread


# 会话仓库
class ChatThreadRepository:
    def __init__(self, session:AsyncSession):
        self.session = session

    # 添加会话
    async def add(self, chat_thread: ChatThread):
        # 加入待插入队列，commit 时写库
        self.session.add(chat_thread)

    # 根据用户ID列表用户会话
    async def list_by_user(self, user_id: int) -> list[ChatThread]:
        result = await self.session.scalars(
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            # 最近更新的会话排前面
            .order_by(
                ChatThread.updated_at.desc(),
                ChatThread.created_at.desc(),
            )
        )
        return list(result.all())

    # 查询用户拥有的会话
    async def find_owned(
        self,
        thread_id: UUID,
        user_id: int,
    ) -> ChatThread | None:
        return await self.session.scalar(
            select(ChatThread).where(
                ChatThread.id == thread_id,
                ChatThread.user_id == user_id,
            )
        )
    # 删除会话
    async def delete(self, thread: ChatThread) -> None:
        await self.session.delete(thread)