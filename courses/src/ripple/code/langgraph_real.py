# 在 Colab 執行：先跑一格  %pip install -q langgraph
# 同一個「寫稿 → 審稿 → 修改」迴圈，用真正的 LangGraph 寫。
import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

THRESHOLD, MAX_REVISIONS = 8, 3

class State(TypedDict):
    draft: str
    score: int
    revisions: int
    log: Annotated[list, operator.add]   # reducer：這個欄位用「相加」合併，其他欄位直接覆蓋

def write(s):   return {"draft": "初稿", "score": 5, "log": ["write：寫出初稿"]}
def review(s):  return {"log": [f"review：{s['draft']} 得 {s['score']} 分"]}
def revise(s):
    n = s["revisions"] + 1
    return {"draft": f"第{n}版", "score": s["score"] + 2, "revisions": n,
            "log": [f"revise：改成第{n}版"]}
def publish(s):
    ok = interrupt({"請確認稿件": s["draft"]})      # 暫停，等人回覆
    return {"log": ["publish：發布！" if ok else "publish：人工退回"]}

def route(s):
    if s["score"] >= THRESHOLD or s["revisions"] >= MAX_REVISIONS:
        return "publish"
    return "revise"

b = StateGraph(State)
b.add_node("write", write); b.add_node("review", review)
b.add_node("revise", revise); b.add_node("publish", publish)
b.add_edge(START, "write")
b.add_edge("write", "review")
b.add_conditional_edges("review", route, ["publish", "revise"])
b.add_edge("revise", "review")
b.add_edge("publish", END)
graph = b.compile(checkpointer=InMemorySaver())   # checkpointer：每一步自動存檔

cfg = {"configurable": {"thread_id": "demo-1"}}
out = graph.invoke({"draft": "", "score": 0, "revisions": 0, "log": []}, cfg)
print("中斷內容：", out["__interrupt__"][0].value)
out = graph.invoke(Command(resume=True), cfg)     # 人回覆「同意」，從中斷處繼續
print("\n".join(out["log"]))
history = list(graph.get_state_history(cfg))
print("存檔數：", len(history))
print("每份存檔的下一步：", [h.next for h in reversed(history)])
