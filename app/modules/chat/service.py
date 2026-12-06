from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schema import ChatRequest
from app.modules.chat_threads.exceptions import ChatThreadNotFoundError
from app.modules.chat_threads.repository import ChatThreadRepository


class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,
    ) -> str:
        # 1.校验会话是否属于当前用户
        thread = await self.repository.find_owned(
            request.thread_id,
            user_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError

        _input = {"messages": [HumanMessage(content=request.message)]}
        config = {"configurable": {"thread_id": str(request.thread_id)}}

        # 2.2.使用v3协议获取异步事件流
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3",
        )

        # async for event in stream:
        #     method = event['method']
        #     # 判断事件类型，可以是messages、interrupts等等
        #     if method == 'messages':
        #         data = event['params']['data'][0]
        #         if isinstance(data, AIMessage):
        #             yield ServerSentEvent(data=data.text, event="message")
        #         elif data.get('delta') and data['delta'].get('text'):
        #             yield ServerSentEvent(data=data['delta'].get('text'), event="message")
        sent_any = False
        async for message in stream.messages:
            # 意图识别是内部调用，不展示给用户
            if message.node == "route":
                continue

            async for text in message.text:
                if text:
                    sent_any = True
                    yield ServerSentEvent(data=text, event="message")

        # 子图或普通节点没有产生流式消息时，读取最终状态补发
        if not sent_any:
            snapshot = await self.agent.aget_state(config)
            messages = snapshot.values.get("messages", [])

            for message in reversed(messages):
                if isinstance(message, AIMessage) and message.text:
                    yield ServerSentEvent(data=message.text, event="message")
                    break

        # 2.4.返回结束标识
        yield ServerSentEvent(data="[DONE]", event="done")