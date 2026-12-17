# 自己做一個 40 行的「迷你 LangGraph」：狀態、節點、邊、條件邊、checkpoint、人工中斷
# 目的：看懂 LangGraph 在迴圈外面多包了哪些東西。真正的 LangGraph 版本在下方 Colab 程式。
import copy

THRESHOLD = 8        # 審稿分數門檻（滿分 10）
MAX_REVISIONS = 3    # 最多改幾次稿
HUMAN_APPROVES = True

END = "__end__"

class MiniGraph:
    def __init__(self):
        self.nodes, self.edges, self.routers = {}, {}, {}
    def add_node(self, name, fn):           self.nodes[name] = fn
    def add_edge(self, a, b):               self.edges[a] = b
    def add_conditional_edges(self, a, fn): self.routers[a] = fn
    def invoke(self, state, start, interrupt_before=(), checkpoints=None):
        node = start
        while node != END:
            if node in interrupt_before:                      # 人工中斷：暫停並交回控制權
                return {"paused_at": node, "state": state}
            update = self.nodes[node](state)                  # 節點只回傳「要改的欄位」
            state = {**state, **update,
                     "log": state["log"] + update.get("log", [])}   # log 欄位用「附加」合併
            if checkpoints is not None:
                checkpoints.append((node, copy.deepcopy(state)))   # 每步存一份快照
            node = self.routers[node](state) if node in self.routers else self.edges[node]
        return {"paused_at": None, "state": state}

# ── 節點：每個都是「讀狀態 → 回傳更新」的普通函式 ──
def write(s):
    return {"draft": "初稿", "score": 5, "log": ["write：寫出初稿"]}
def review(s):
    return {"log": [f"review：{s['draft']} 得 {s['score']} 分"]}
def revise(s):
    n = s["revisions"] + 1
    return {"draft": f"第{n}版", "score": s["score"] + 2, "revisions": n,
            "log": [f"revise：改成第{n}版"]}
def publish(s):
    return {"log": ["publish：發布！"]}

def route(s):   # 條件邊：決定 review 之後去哪
    if s["score"] >= THRESHOLD or s["revisions"] >= MAX_REVISIONS:
        return "publish"
    return "revise"

g = MiniGraph()
for name, fn in [("write", write), ("review", review), ("revise", revise), ("publish", publish)]:
    g.add_node(name, fn)
g.add_edge("write", "review")
g.add_conditional_edges("review", route)
g.add_edge("revise", "review")          # ← 迴圈就是一條指回去的邊
g.add_edge("publish", END)

cps = []
init = {"draft": "", "score": 0, "revisions": 0, "log": []}
r = g.invoke(init, "write", interrupt_before=("publish",), checkpoints=cps)
print("暫停在：", r["paused_at"], "｜目前稿件：", r["state"]["draft"], r["state"]["score"], "分")
if HUMAN_APPROVES:
    r = g.invoke(r["state"], "publish")          # 人看過後，從暫停處接著跑
print("\n".join(r["state"]["log"]))
print("checkpoint 數：", len(cps), "｜第 3 份快照停在節點：", cps[2][0], "，稿件：", cps[2][1]["draft"])
