# # backend/agents/tool_agent.py
# # from langchain_community.agent_toolkits import initialize_agent, AgentType
# from langchain.agents import initialize_agent, AgentType

# from typing import List

# def create_tool_agent(llm, tools):
#     """
#     tools: list of LangChain-style tools (callable objects)
#     We'll wrap our simple tools into simple callables for the agent,
#     but our tool_loader returns metadata + callables compatible with this.
#     """
#     # convert our tool entries to objects expected by LangChain
#     lc_tools = []
#     for t in tools:
#         # t is a dict {"name":..., "func":..., "description":...}
#         try:
#             from langchain.tools import Tool
#             lc_tools.append(Tool(name=t["name"], func=t["func"], description=t.get("description", "")))
#         except Exception:
#             # fallback: create simple wrapper object
#             def _make_fn(fn):
#                 def _fn(*args, **kwargs):
#                     return fn(**(kwargs or {}))
#                 return _fn
#             fn = _make_fn(t["func"])
#             lc_tools.append({"name": t["name"], "func": fn, "description": t.get("description", "")})
#     # initialize agent
#     try:
#         agent = initialize_agent(lc_tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=False)
#         return agent
#     except Exception as e:
#         # fallback: simple wrapper with run()
#         class SimpleAgent:
#             def __init__(self, llm_, tools_):
#                 self.llm = llm_
#                 self.tools = {t["name"]: t["func"] for t in tools_}
#             def run(self, prompt):
#                 # naive: if tool name appears in prompt, call it with no args
#                 for name, fn in self.tools.items():
#                     if name in prompt.lower():
#                         try:
#                             return fn()
#                         except Exception as ex:
#                             return f"Tool {name} failed: {ex}"
#                 # fallback to LLM generate
#                 if hasattr(self.llm, "call_as_llm"):
#                     return self.llm.call_as_llm(prompt)
#                 try:
#                     return self.llm(prompt)
#                 except Exception:
#                     return "No tool matched and LLM call failed."
#         return SimpleAgent(llm, tools)

