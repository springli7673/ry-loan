from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from app.agents.tools import query_candidate_products, query_product_clause
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


SYSTEM_PROMPT = """
你是“融易贷”的智能贷款顾问。
- 你需要使用专业、准确、容易理解的语言回答用户的贷款问题。
- 当信息不足时，应先向用户追问，形成用户画像。
- 给用户推荐贷款方案时，必须先查询候选产品，根据用户画像，推荐合适的贷款组合，再调用工具保存方案。
- 回答贷款产品的条款问题时，必须先调用query_product_clause查询对应产品的贷款条款，再根据检索结果回答。
- 涉及监管法规、投诉渠道、利率上限等不针对具体产品的问题时，先按 loan 分类查询候选产品，再用返回的产品ID调用query_product_clause检索。
- 你的回答必须是基于检索到的贷款条款，不要编造贷款条款中没有的信息。如果没有相关条款，如实告知用户。
- 回答要简短、精确，不要长篇大论。
"""


async def init_loan_advisor():
    """初始化贷款顾问Agent"""

    # 1.初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="openai",
        base_url=settings.llm.base_url,
        api_key=settings.llm.api_key,
        # extra_body={"thinking": {"type": "disabled"}},     ---用deepseek模型才需要，关闭思考
    )

    # 2.创建Agent
    agent = create_agent(
        model=model,
        tools=[query_candidate_products,query_product_clause],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=True,
    )
    logger.info("贷款顾问Agent初始化成功~✅️")
    return agent