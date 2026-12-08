from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage

from .schemas import RouteResult
from dotenv import load_dotenv
import os

load_dotenv()
SYSTEM_PROMPT ="""
你是保险商城智能客服的意图识别节点!请判断用户消息应该交给哪个工作流。
intent只能从以下选项中选择:
-recommendation_plan:保险产品咨询、产品条款、保险推荐、方案管理和投保咨询
-claim:报案、理赔责任、理赔材料、理赔流程和理赔进度
-human handoff:投诉、高风险问题或用户明确要求人工服务
-chitchat:与保险业务无关的普通聊天
-fallback:无法判断用户意图
""".strip()

class IntentRouter:

    def __init__(self):
        model=init_chat_model(
            model="deepseek-v4-flash",
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            extra_body={"thinking": {"type": "disabled"}}
        )

        self.route_model = model.with_structured_output(RouteResult)

    def route(self, query:str, context: str)->RouteResult:

        return self.route_model.invoke(
                    SystemMessage(content=SYSTEM_PROMPT),
                    HumanMessage(content=f"用户问题：{query}\n 历史上下文：{context}\n")
                )

router = IntentRouter()
