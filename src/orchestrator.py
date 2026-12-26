import os 
import sys
from pathlib import Path    
from dotenv import load_dotenv
from typing import Annotated, TypedDict, List

from langchain_core.messages import BaseMessage,SystemMessage,HumanMessage,AIMessage
from langgraph.graph import StateGraph, START,END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langchain_ollama import ChatOllama
from typing import Annotated, Optional, TypedDict


##########################
# setup project directory and load environment variables
##########################
script_dir = Path(__file__).parent #points to experiment/phase-0
project_dir = Path(__file__).parent.parent #climbs up 1 level to project root directory

if str(project_dir) not in sys.path:
    sys.path.append(str(project_dir)) #add project root directory to sys.path

from src.agent_tools import query_telemetry_data,search_compliance_sop,fetch_corridor_condition

load_dotenv(dotenv_path=project_dir / '.env') #load environment variables from .env file


# ==========================================
# 4. SYSTEM PROMPT LOADER
# ==========================================
_SYSTEM_INSTRUCTIONS_CACHE: Optional[str] = None
_PROMPT_FALLBACK = (
    "You are a Senior Data Scientist for cold-chain logistics. "
    "Only answer questions about fleet telemetry, corridor conditions, and compliance SOPs."
)


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages,"List of messages exchanged between the agent and the user"]


##########################
#Factory initializing the state graph for the agent
##########################

llm = ChatOllama(model=os.getenv('OLLAMA_MODEL', 'ollama/llama2')) #initialize the LLM with the model specified in the .env file or default to ollama/llama2

fde_tools = [query_telemetry_data,fetch_corridor_condition,search_compliance_sop]

llm_with_tools = llm.bind_tools(fde_tools)

################
##Graph
################

def reasoning_node(state:AgentState):
    response = llm_with_tools.invoke(state['messages'])
    return {"messages":[response]}

print("Compiling the graph")
graph_builder = StateGraph(AgentState)
graph_builder.add_node("reasoner",reasoning_node)
graph_builder.add_node("tools",ToolNode(fde_tools))

graph_builder.add_edge(START,"reasoner")
graph_builder.add_conditional_edges("reasoner",tools_condition)
graph_builder.add_edge("tools","reasoner")

fde_agent = graph_builder.compile(checkpointer=MemorySaver())



def load_system_instructions() -> str:
    """Load system prompt text from disk (cached after first successful read)."""
    global _SYSTEM_INSTRUCTIONS_CACHE
    if _SYSTEM_INSTRUCTIONS_CACHE is not None:
        return _SYSTEM_INSTRUCTIONS_CACHE

    prompt_path = project_dir / "src" / "prompts" / "system_prompt.txt"
    try:
        _SYSTEM_INSTRUCTIONS_CACHE = prompt_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Error: Could not find {prompt_path}")
        _SYSTEM_INSTRUCTIONS_CACHE = _PROMPT_FALLBACK
    return _SYSTEM_INSTRUCTIONS_CACHE


def get_system_message() -> SystemMessage:
    """Return a SystemMessage with the hardened cold-chain scope instructions."""
    return SystemMessage(content=load_system_instructions())



if __name__ == "__main__":
    system_instructions = open("src/prompts/system_prompt.txt","r").read()

    system_prompt = SystemMessage(content=system_instructions)

    thread_config= {"configurable":{"thread_id":"prd_test_1"}}
    fde_agent.invoke({"messages":[system_prompt]},config=thread_config)


    while True:
        user_input = input("\nDispatcher >")
        if user_input.lower() in ['exit','quit']:
            break

        events = fde_agent.stream({"messages":[("user",user_input)]},config=thread_config)
        for event in events:
            for node_name , node_state in event.items():
                if node_name == 'tools':
                    print(" [System] Retrieving external data elements via ToolNode..")
                elif node_name =='reasoner':
                    latest_msg = node_state["messages"][-1]
                    if latest_msg.content:
                        print("FDE Agent:",latest_msg.content)

