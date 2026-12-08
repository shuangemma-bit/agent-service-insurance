from langchain_core import messages
from langchain_core.messages import AIMessage, BaseMessage
from langgraph.graph import StateGraph, START,END
from langgraph.types import Command
from zmq.backend.cffi import context

from .schemas import InsuranceAgentState,Intent
from .intent_router import router

#1.定义节点
#1.1意图识别节点
def route_node(state:InsuranceAgentState)->Command[Intent]:
    #双一轮的路由结果
    previous_workflow = state.get("active_workflow","")

    messages = state["messages"]

    previous_ai_message = find_previous_ai_message(messages)

    context= f"上一轮工作流:{previous_workflow}\n 上一轮ai回复信息：{previous_ai_message}"
    result = router.route(messages[-1].text,context)

    #如果识别出是寒暄，直接固定回复结果
    if isinstance(result,str):

        return Command(
            update={
                "active_workflow": "chitchat",
                "previous_workflow": previous_workflow,
                "messages":[AIMessage(content=result)]
            },
            goto= END
        )

    return Command(
        update={"active_workflow": result.intent,
                "previous_workflow":previous_workflow},
        goto= result.intent
    )

def find_previous_ai_message(messages: list[BaseMessage])->str:
    """查找本轮用户消息之前最近一条可展示ai回复"""
    for message in reversed[BaseMessage](messages[:-1]):
        if not isinstance(message,AIMessage):
            continue
        if message.tool_calls:
            continue
        if message.text:
            return message.text

    return ""

#1.2保险方案推荐咨询节点
def recommendation_node(state:InsuranceAgentState):
    return {"messages":[AIMessage("尚未完成")]}
#1.3理赔咨询节点
def claim_node(state:InsuranceAgentState):
    return {"messages": [AIMessage("尚未完成")]}
#1.4闲聊节点
def chitchat_node(state:InsuranceAgentState):
    return {"messages": [AIMessage("尚未完成")]}
#1.5转人工节点
def human_handoff_node(state:InsuranceAgentState):
    return {"messages": [AIMessage("尚未完成")]}
#1.6意图识别失败节点
def fallback_node(state:InsuranceAgentState):
    return {"messages": [AIMessage("尚未完成")]}

#2.创建graph，用edge连接node
# 2. 创建Graph，用Edge连接Node
def init_insurance_agent():
    # 创建器
    builder = StateGraph(InsuranceAgentState)

    # 添加节点
    builder.add_node("route", route_node)
    builder.add_node("recommendation_plan", recommendation_node)
    builder.add_node("claim", claim_node)
    builder.add_node("chitchat", chitchat_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    # 添加Edge，连Node
    builder.add_edge(START, "route")
    builder.add_edge("recommendation_plan", END)

    #这个位置没添加checkpointer
    return builder.compile()
