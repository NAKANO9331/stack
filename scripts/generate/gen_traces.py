#!/usr/bin/env python3
"""產生「逐步軌跡演示」的資料：src/data/patterns/traces/<id>.json

用法：python3 scripts/generate/gen_traces.py          # 重新產生所有軌跡
      python3 scripts/generate/gen_traces.py --check  # 只檢查檔案是否與目前的產生結果一致（CI 用）

每個軌跡都是「把模板演算法一步一步跑一遍，每個 `# @phase` 標記行對應一個步驟」，
最後的結果會和 code/<技巧>/ 裡真正的範例程式比對（tests/patterns/test_traces.py）。
"""
import heapq
import json
import sys
from collections import deque
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "traces"


class Trace:
    def __init__(self, id, problem, statement, cells, legend, phases, row2_label=None):
        self.d = {
            "id": id,
            "problem": problem,
            "statement": statement,
            "cells": list(cells),
            "legend": legend,
            "phases": {k: {"label": v[0], "tone": v[1]} for k, v in phases.items()},
            "steps": [],
        }
        if row2_label:
            self.d["row2Label"] = row2_label

    def step(self, phase, note, state, answer, marks=(), cls=None, row2=None, aux=None, cells=None):
        s = {
            "phase": phase,
            "marks": [{"at": a, "label": l, **({"pos": p} if p else {})} for a, l, p in
                      [(m + (None,))[:3] if len(m) == 2 else m for m in marks]],
            "cls": {str(k): v for k, v in (cls or {}).items()},
            "note": note,
            "state": state,
            "answer": answer,
        }
        if row2 is not None:
            s["row2"] = [str(x) for x in row2]
        if aux is not None:
            s["aux"] = aux
        if cells is not None:
            s["cells"] = list(cells)
        self.d["steps"].append(s)

    def finish(self, result):
        self.d["result"] = result
        return self.d


# ---------------------------------------------------------------- 雙指標
def opposite_sum():
    nums, target = [1, 2, 4, 7, 11, 15], 15
    t = Trace("opposite-sum", "LC 167 · 兩數之和 II", f"有序陣列 {nums}，找兩個數的和等於 {target}。", nums,
              "藍色是還在考慮的範圍，紅色是已經排除的數，粗框是目前的左右兩端，綠色是答案。",
              {"loop": ("兩端還沒碰頭", "gray"), "calc": ("算兩端的和", "orange"), "found": ("找到了", "green"),
               "left": ("和太小・左端右移", "blue"), "right": ("和太大・右端左移", "red"), "done": ("完成", "dark")})
    left, right = 0, len(nums) - 1
    result = [-1, -1]

    def cls(l, r, extra=None):
        c = {i: "x" for i in range(len(nums)) if i < l or i > r}
        c.update({i: "a" for i in range(l, r + 1)})
        c[l] = "hot"
        c[r] = "hot"
        c.update(extra or {})
        return c

    while left < right:
        marks = [(left, "L"), (right, "R")]
        t.step("loop", f"left = {left}、right = {right}，兩端還沒碰頭，繼續。", f"left = {left}，right = {right}", "尚未找到", marks, cls(left, right))
        s = nums[left] + nums[right]
        t.step("calc", f"兩端的和：{nums[left]} + {nums[right]} = {s}，和 target = {target} 比。", f"和 = {s}", "尚未找到", marks, cls(left, right))
        if s == target:
            result = [left, right]
            t.step("found", f"{s} == {target}，找到了：索引 {left} 和 {right}。", f"和 = {s}", f"答案 = [{left}, {right}]", marks,
                   cls(left, right, {left: "b", right: "b"}))
            break
        if s < target:
            t.step("left", f"{s} < {target}：和太小。左端已經是最小的選擇，只能換成更大的數，left += 1。", f"和 = {s}（太小）", "尚未找到", marks, cls(left, right))
            left += 1
        else:
            t.step("right", f"{s} > {target}：和太大。右端已經是最大的選擇，只能換成更小的數，right -= 1。", f"和 = {s}（太大）", "尚未找到", marks, cls(left, right))
            right -= 1
    t.step("done", f"回傳 {result}。", "結束", f"答案 = {result}", [(result[0], "L"), (result[1], "R")] if result[0] >= 0 else [],
           {result[0]: "b", result[1]: "b"} if result[0] >= 0 else {})
    return t.finish(result)


def opposite_shrink():
    h = [2, 5, 3, 8, 4, 6]
    t = Trace("opposite-shrink", "LC 11 · 盛最多水的容器", f"柱子高度 {h}，選兩根柱子圍出最大的面積（寬度 × 較矮的高度）。", h,
              "藍色是還在考慮的柱子，紅色是已經排除的，粗框是目前的左右兩端。",
              {"loop": ("兩端還沒碰頭", "gray"), "calc": ("算面積", "orange"), "update": ("更新最大面積", "green"),
               "left": ("左邊較矮・左端右移", "blue"), "right": ("右邊較矮・右端左移", "red"), "done": ("完成", "dark")})
    left, right, best = 0, len(h) - 1, 0
    best_pair = None

    def cls(l, r):
        c = {i: "x" for i in range(len(h)) if i < l or i > r}
        c.update({i: "a" for i in range(l, r + 1)})
        c[l] = "hot"
        c[r] = "hot"
        return c

    while left < right:
        marks = [(left, "L"), (right, "R")]
        t.step("loop", f"left = {left}、right = {right}，兩端還沒碰頭，繼續。", f"left = {left}，right = {right}", f"最大面積 = {best}", marks, cls(left, right))
        area = min(h[left], h[right]) * (right - left)
        t.step("calc", f"面積 = min({h[left]}, {h[right]}) × ({right} − {left}) = {area}。", f"面積 = {area}", f"最大面積 = {best}", marks, cls(left, right))
        prev = best
        if area > best:
            best, best_pair = area, (left, right)
        t.step("update", f"max({prev}, {area}) = {best}，最大面積 = {best}。", f"面積 = {area}", f"最大面積 = {best}", marks, cls(left, right))
        if h[left] < h[right]:
            t.step("left", f"左邊 {h[left]} 較矮，它是瓶頸：右邊不管多高，面積都被它限制，而且寬度只會更小。所以換掉左端，left += 1。", f"面積 = {area}", f"最大面積 = {best}", marks, cls(left, right))
            left += 1
        else:
            t.step("right", f"右邊 {h[right]} 不比左邊 {h[left]} 高，換掉右端，right -= 1。", f"面積 = {area}", f"最大面積 = {best}", marks, cls(left, right))
            right -= 1
    t.step("done", f"兩端碰頭，回傳最大面積 {best}。", "結束", f"最大面積 = {best}", [(best_pair[0], "L"), (best_pair[1], "R")],
           {best_pair[0]: "b", best_pair[1]: "b"})
    return t.finish(best)


def same_direction():
    nums = [0, 0, 1, 1, 1, 2]
    arr = list(nums)
    t = Trace("same-direction", "LC 26 · 刪除有序陣列中的重複項", f"有序陣列 {nums}，原地刪除重複的數，回傳新長度。", nums,
              "藍色是已經保留的部分（slow 之前），粗框是 fast 正在看的數，綠色是寫入後的位置。",
              {"loop": ("fast 往前看", "gray"), "check": ("判斷要不要保留", "orange"), "write": ("寫入並前進", "green"), "done": ("完成", "dark")})
    slow = 0

    def cls(fast, extra=None):
        c = {i: "a" for i in range(slow)}
        c[fast] = "hot"
        c.update(extra or {})
        return c

    for fast in range(len(arr)):
        marks = [(slow, "slow"), (fast, "fast", "top")] if slow != fast else [(slow, "slow=fast")]
        t.step("loop", f"fast = {fast}，看 nums[{fast}] = {arr[fast]}。", f"slow = {slow}", f"新長度 = {slow}", marks, cls(fast), cells=arr)
        keep = slow == 0 or arr[fast] != arr[slow - 1]
        why = "slow == 0，第一個數一定保留" if slow == 0 else f"{arr[fast]} {'≠' if keep else '='} 已保留的最後一個 {arr[slow - 1]}"
        t.step("check", f"{why}，{'保留' if keep else '重複，跳過'}。", f"slow = {slow}", f"新長度 = {slow}", marks, cls(fast), cells=arr)
        if keep:
            arr[slow] = arr[fast]
            slow += 1
            t.step("write", f"把 {arr[slow - 1]} 寫到位置 {slow - 1}，slow 前進到 {slow}。", f"slow = {slow}", f"新長度 = {slow}",
                   [(slow, "slow"), (fast, "fast", "top")] if slow != fast else [(slow, "slow=fast")], cls(fast, {slow - 1: "b"}), cells=arr)
    t.step("done", f"fast 走完了，slow = {slow} 就是新長度，前 {slow} 個是 {arr[:slow]}。", "結束", f"新長度 = {slow}", [(slow, "slow")] if slow < len(arr) else [],
           {i: "b" for i in range(slow)}, cells=arr)
    return t.finish(slow)


# ---------------------------------------------------------------- 單調堆疊
def next_greater():
    nums = [3, 1, 4, 2, 5]
    t = Trace("next-greater", "LC 739 · 每日溫度（下一個更大元素）", f"陣列 {nums}，對每個位置找右邊第一個比它大的數的索引。", nums,
              "藍色是還在堆疊裡等待答案的位置，粗框是目前的 i，綠色是剛找到答案的位置。",
              {"loop": ("看下一個數", "gray"), "check": ("比較堆疊頂端", "orange"), "pop": ("彈出堆疊頂端", "red"), "record": ("記下答案", "green"),
               "push": ("推入堆疊", "blue"), "done": ("完成", "dark")},
              row2_label="答案 ans（右邊第一個更大數的索引，沒有是 −1）")
    ans = [-1] * len(nums)
    known = [False] * len(nums)
    stack = []

    def row2():
        return [str(ans[i]) if known[i] else "" for i in range(len(nums))]

    def aux():
        return "stack（索引）= [" + ", ".join(map(str, stack)) + "]　對應的值 = [" + ", ".join(str(nums[j]) for j in stack) + "]"

    def cls(i, extra=None):
        c = {j: "a" for j in stack}
        c[i] = "hot"
        c.update(extra or {})
        return c

    for i, x in enumerate(nums):
        t.step("loop", f"i = {i}，x = {x}。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), row2(), aux())
        while True:
            if stack and nums[stack[-1]] < x:
                t.step("check", f"堆疊頂端 nums[{stack[-1]}] = {nums[stack[-1]]} < {x}：x 就是它的下一個更大元素。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), row2(), aux())
                j = stack.pop()
                t.step("pop", f"堆疊頂端 {j} 找到答案了，彈出。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i, {j: "x"}), row2(), aux())
                ans[j] = i
                known[j] = True
                t.step("record", f"ans[{j}] = {i}。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i, {j: "b"}), row2(), aux())
            else:
                why = "堆疊是空的" if not stack else f"堆疊頂端 {nums[stack[-1]]} 不比 {x} 小"
                t.step("check", f"{why}，不用再彈。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), row2(), aux())
                break
        stack.append(i)
        t.step("push", f"{i} 推入堆疊，開始等它的下一個更大元素。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), row2(), aux())
    for j in stack:
        known[j] = True
    t.step("done", f"走完了。還留在堆疊裡的位置右邊沒有更大的數，答案維持 −1。ans = {ans}。", "結束", f"ans = {ans}", [], {j: "x" for j in stack}, row2(), aux())
    return t.finish(ans)


def rectangle():
    h = [2, 1, 5, 6, 2]
    seq = h + [0]
    t = Trace("rectangle", "LC 84 · 柱狀圖中最大的矩形", f"柱子高度 {h}（最後補一根高度 0 的哨兵），找最大的矩形面積。", seq,
              "藍色是堆疊裡的柱子（高度由低到高），粗框是目前的 i，綠色是剛彈出的柱子。最後一格是補上的哨兵 0。",
              {"loop": ("看下一根柱子", "gray"), "check": ("比較堆疊頂端", "orange"), "pop": ("彈出堆疊頂端", "red"), "calc": ("算寬度", "orange"),
               "record": ("更新最大面積", "green"), "push": ("推入堆疊", "blue"), "done": ("完成", "dark")})
    stack, best = [], 0

    def aux():
        return "stack（索引）= [" + ", ".join(map(str, stack)) + "]　對應的高度 = [" + ", ".join(str(seq[j]) for j in stack) + "]"

    def cls(i, extra=None):
        c = {j: "a" for j in stack}
        c[i] = "hot"
        c.update(extra or {})
        return c

    for i, v in enumerate(seq):
        m = [(i, "i", "top")]
        t.step("loop", f"i = {i}，高度 {v}。", f"i = {i}", f"最大面積 = {best}", m, cls(i), aux=aux())
        while True:
            if stack and seq[stack[-1]] >= v:
                j = stack[-1]
                t.step("check", f"堆疊頂端高度 {seq[j]} ≥ {v}：堆疊頂端的右邊界就是 i = {i}（右邊第一根不比它高的柱子）。", f"i = {i}", f"最大面積 = {best}", m, cls(i), aux=aux())
                stack.pop()
                t.step("pop", f"彈出 {j}（高度 {seq[j]}），讓它當「最矮的那根」。", f"i = {i}", f"最大面積 = {best}", m, cls(i, {j: "b"}), aux=aux())
                left = stack[-1] if stack else -1
                width = i - left - 1
                t.step("calc", f"左邊界是新堆疊頂端 {left}，右邊界是 {i}，寬度 = {i} − {left} − 1 = {width}，面積 = {seq[j]} × {width} = {seq[j] * width}。", f"i = {i}", f"最大面積 = {best}", m, cls(i, {j: "b"}), aux=aux())
                best = max(best, seq[j] * width)
                t.step("record", f"最大面積 = {best}。", f"i = {i}", f"最大面積 = {best}", m, cls(i, {j: "b"}), aux=aux())
            else:
                why = "堆疊是空的" if not stack else f"堆疊頂端高度 {seq[stack[-1]]} < {v}"
                t.step("check", f"{why}，不用再彈。", f"i = {i}", f"最大面積 = {best}", m, cls(i), aux=aux())
                break
        stack.append(i)
        t.step("push", f"{i} 推入堆疊。", f"i = {i}", f"最大面積 = {best}", m, cls(i), aux=aux())
    t.step("done", f"回傳最大面積 {best}。", "結束", f"最大面積 = {best}", [], {}, aux=aux())
    return t.finish(best)


def lexicographic():
    num, k0 = "1432219", 3
    t = Trace("lexicographic", "LC 402 · 移掉 K 位數字", f"數字 {num}，移掉 {k0} 位，讓剩下的數最小。", list(num),
              "藍色是目前留在堆疊裡的數字，粗框是正在看的數字，紅色是被刪掉的數字。",
              {"loop": ("看下一個數字", "gray"), "check": ("比較堆疊頂端", "orange"), "pop": ("刪掉堆疊頂端", "red"), "push": ("推入堆疊", "blue"), "done": ("完成", "dark")})
    stack, k = [], k0
    removed = set()
    idx = []                                        # 堆疊裡每個字元對應的原始索引

    def aux():
        return "stack = " + "".join(stack) + f"　還能刪 k = {k}"

    def cls(i, extra=None):
        c = {j: "x" for j in removed}
        c.update({j: "a" for j in idx})
        c[i] = "hot"
        c.update(extra or {})
        return c

    for i, ch in enumerate(num):
        m = [(i, "i", "top")]
        t.step("loop", f"看第 {i} 個數字 {ch}。", f"k = {k}", "進行中", m, cls(i), aux=aux())
        while True:
            if k and stack and stack[-1] > ch:
                t.step("check", f"堆疊頂端 {stack[-1]} > {ch}，而且還能刪（k = {k}）：把大的堆疊頂端刪掉，高位會變小。", f"k = {k}", "進行中", m, cls(i), aux=aux())
                stack.pop()
                j = idx.pop()
                removed.add(j)
                k -= 1
                t.step("pop", f"刪掉 {num[j]}，k 變成 {k}。", f"k = {k}", "進行中", m, cls(i), aux=aux())
            else:
                why = "已經不能再刪了（k = 0）" if not k else ("堆疊是空的" if not stack else f"堆疊頂端 {stack[-1]} ≤ {ch}")
                t.step("check", f"{why}，不用再刪。", f"k = {k}", "進行中", m, cls(i), aux=aux())
                break
        stack.append(ch)
        idx.append(i)
        t.step("push", f"{ch} 推入堆疊。", f"k = {k}", "進行中", m, cls(i), aux=aux())
    if k:
        stack = stack[:-k]
    res = "".join(stack).lstrip("0") or "0"
    t.step("done", f"回傳 {res}。（若 k 還有剩，要從尾巴刪；前導 0 要去掉。）", "結束", f"答案 = {res}", [], {j: "b" for j in idx[:len(stack)]}, aux=aux())
    return t.finish(res)


def monotone_queue():
    nums, k = [5, 3, 4, 1, 2, 0], 3
    t = Trace("monotone-queue", "LC 239 · 滑動視窗最大值", f"陣列 {nums}，視窗長度 k = {k}，求每個視窗的最大值。", nums,
              "藍色是佇列裡的位置（對應的值由隊首到隊尾遞減），粗框是剛進視窗的 i，綠色是目前視窗的最大值。",
              {"loop": ("右端進視窗", "gray"), "check": ("比較隊尾", "orange"), "pop": ("丟掉隊尾", "red"), "push": ("入隊尾", "blue"),
               "expire": ("丟掉過期的隊首", "red"), "record": ("記錄最大值", "green"), "done": ("完成", "dark")},
              row2_label="答案：每個視窗的最大值")
    dq, ans = deque(), []

    def aux():
        return "queue（索引）= [" + ", ".join(map(str, dq)) + "]　對應的值 = [" + ", ".join(str(nums[j]) for j in dq) + "]"

    def cls(i, extra=None):
        c = {j: "a" for j in dq}
        c[i] = "hot"
        c.update(extra or {})
        return c

    def r2():
        return ans + [""] * (len(nums) - k + 1 - len(ans))

    for i, x in enumerate(nums):
        m = [(i, "i", "top")]
        t.step("loop", f"i = {i}，x = {x} 進視窗。", f"視窗 = [{max(0, i - k + 1)}, {i}]", "進行中", m, cls(i), r2(), aux())
        while True:
            if dq and nums[dq[-1]] <= x:
                t.step("check", f"隊尾 nums[{dq[-1]}] = {nums[dq[-1]]} ≤ {x}：它比 x 小又更早離開，永遠不可能再當最大值。", f"視窗 = [{max(0, i - k + 1)}, {i}]", "進行中", m, cls(i), r2(), aux())
                j = dq.pop()
                t.step("pop", f"從隊尾丟掉 {j}。", f"視窗 = [{max(0, i - k + 1)}, {i}]", "進行中", m, cls(i, {j: "x"}), r2(), aux())
            else:
                why = "佇列是空的" if not dq else f"隊尾 {nums[dq[-1]]} > {x}"
                t.step("check", f"{why}，不用再丟。", f"視窗 = [{max(0, i - k + 1)}, {i}]", "進行中", m, cls(i), r2(), aux())
                break
        dq.append(i)
        t.step("push", f"{i} 進隊尾。", f"視窗 = [{max(0, i - k + 1)}, {i}]", "進行中", m, cls(i), r2(), aux())
        if dq[0] <= i - k:
            j = dq.popleft()
            t.step("expire", f"隊首 {j} 已經滑出視窗（視窗從 {i - k + 1} 開始），從隊首丟掉。", f"視窗 = [{i - k + 1}, {i}]", "進行中", m, cls(i, {j: "x"}), r2(), aux())
        if i >= k - 1:
            ans.append(nums[dq[0]])
            t.step("record", f"視窗湊滿了，隊首 {dq[0]} 就是最大值 {nums[dq[0]]}。", f"視窗 = [{i - k + 1}, {i}]", f"目前答案 = {ans}", m, cls(i, {dq[0]: "b"}), r2(), aux())
    t.step("done", f"回傳 {ans}。", "結束", f"答案 = {ans}", [], {}, r2(), aux())
    return t.finish(ans)


# ---------------------------------------------------------------- 前綴和與差分
def prefix_range():
    nums = [3, -2, 5, 1, 4]
    left, right = 1, 3
    t = Trace("prefix-range", "LC 303 · 區域和檢索", f"陣列 {nums}，先建前綴和，再查區間 [{left}, {right}] 的和。", nums,
              "第二列是前綴和 s：s[i] = 前 i 個數的和（s[0] = 0）。藍色是目前加進去的數；查詢時藍色是要查的區間。",
              {"loop": ("往右一格", "gray"), "build": ("累加前綴和", "green"), "query": ("兩個前綴和相減", "orange")},
              row2_label="前綴和 s（s[i] = 前 i 個數的和）")
    s = [0]
    nums_len = len(nums)

    def row2():
        return [str(v) for v in s] + [""] * (nums_len + 1 - len(s))

    for i, x in enumerate(nums):
        t.step("loop", f"看 nums[{i}] = {x}。", f"已建 s[0..{i}]", "建立前綴和", [(i, "i", "top")], {i: "hot", **{j: "a" for j in range(i)}}, row2())
        s.append(s[-1] + x)
        t.step("build", f"s[{i + 1}] = s[{i}] + {x} = {s[i]} + {x} = {s[i + 1]}。", f"已建 s[0..{i + 1}]", "建立前綴和", [(i, "i", "top")], {i: "hot", **{j: "a" for j in range(i)}}, row2())
    q = s[right + 1] - s[left]
    t.step("query", f"查 [{left}, {right}]：s[{right + 1}] − s[{left}] = {s[right + 1]} − {s[left]} = {q}。不論區間多長，都只要一次減法。", f"query({left}, {right})", f"答案 = {q}",
           [(left, "l"), (right, "r")], {i: "a" for i in range(left, right + 1)}, row2())
    return t.finish(q)


def prefix_hash():
    nums, k = [1, 1, 1, 2], 2
    t = Trace("prefix-hash", "LC 560 · 和為 K 的子陣列", f"陣列 {nums}，數有幾個連續子陣列的和等於 k = {k}。", nums,
              "粗框是目前結尾的位置，藍色是已經處理過的數。下方的 count 是「前綴和 → 出現次數」的雜湊表。",
              {"loop": ("往右一格", "gray"), "prefix": ("更新前綴和", "orange"), "query": ("查雜湊表", "green"), "store": ("記進雜湊表", "blue"), "done": ("完成", "dark")})
    count = {0: 1}
    s = ans = 0

    def aux():
        return "count = {" + ", ".join(f"{a}: {b}" for a, b in count.items()) + "}"

    for i, x in enumerate(nums):
        c = {i: "hot", **{j: "a" for j in range(i)}}
        t.step("loop", f"看 nums[{i}] = {x}。", f"s = {s}", f"個數 = {ans}", [(i, "i", "top")], c, aux=aux())
        s += x
        t.step("prefix", f"前綴和 s = {s - x} + {x} = {s}。", f"s = {s}", f"個數 = {ans}", [(i, "i", "top")], c, aux=aux())
        got = count.get(s - k, 0)
        ans += got
        t.step("query", f"要讓子陣列和 = {k}，前面要有前綴和 = s − k = {s} − {k} = {s - k}；雜湊表裡有 {got} 個，所以多了 {got} 個子陣列。", f"s = {s}", f"個數 = {ans}", [(i, "i", "top")], c, aux=aux())
        count[s] = count.get(s, 0) + 1
        t.step("store", f"把前綴和 {s} 記進去（現在出現 {count[s]} 次），留給後面的人查。", f"s = {s}", f"個數 = {ans}", [(i, "i", "top")], c, aux=aux())
    t.step("done", f"回傳 {ans}。", "結束", f"個數 = {ans}", [], {j: "a" for j in range(len(nums))}, aux=aux())
    return t.finish(ans)


def difference_array():
    n, updates = 5, [(1, 3, 2), (2, 4, 3)]
    t = Trace("difference-array", "LC 1109 · 航班預訂統計（區間加法）", f"長度 {n} 的陣列全是 0，依序對 {updates} 這些 (l, r, v) 區間加上 v，求最後的陣列。", [0] * n,
              "第二列是差分陣列 diff。上面是結果陣列：先全是 0，最後用前綴和一格一格還原。",
              {"loop": ("下一個操作", "gray"), "add": ("起點加 v", "green"), "cancel": ("終點的下一格扣 v", "red"), "restore": ("前綴和還原", "blue"), "done": ("完成", "dark")},
              row2_label="差分陣列 diff（多留一格）")
    diff = [0] * (n + 1)
    res = [0] * n

    def r2():
        return list(diff)

    for l, r, v in updates:
        t.step("loop", f"操作 ({l}, {r}, {v})：把 [{l}, {r}] 都加 {v}。如果真的逐格加，要走 {r - l + 1} 格；差分只改兩個位置。", "處理操作", "還沒還原", [(l, "l"), (r, "r")], {i: "a" for i in range(l, r + 1)}, r2(), cells=res)
        diff[l] += v
        t.step("add", f"diff[{l}] += {v}：從 {l} 開始，之後每一格都多 {v}。", "處理操作", "還沒還原", [(l, "l")], {l: "hot"}, r2(), cells=res)
        diff[r + 1] -= v
        t.step("cancel", f"diff[{r + 1}] −= {v}：到 {r + 1} 這格要把多出來的 {v} 扣回去。", "處理操作", "還沒還原", [(r, "r")], {i: "a" for i in range(l, r + 1)}, r2(), cells=res)
    cur = 0
    for i in range(n):
        cur += diff[i]
        res[i] = cur
        t.step("restore", f"cur += diff[{i}] → {cur}，所以第 {i} 格 = {cur}。", f"cur = {cur}", f"已還原 {i + 1} 格", [(i, "i", "top")], {i: "b", **{j: "a" for j in range(i)}}, r2(), cells=res)
    t.step("done", f"回傳 {res}。", "結束", f"答案 = {res}", [], {i: "b" for i in range(n)}, r2(), cells=res)
    return t.finish(res)


# ---------------------------------------------------------------- 堆積
def top_k():
    nums, k = [3, 2, 1, 5, 6, 4], 2
    t = Trace("top-k", "LC 215 · 陣列中的第 K 個最大元素", f"陣列 {nums}，找第 {k} 大的數。", nums,
              "藍色是目前還留在堆積裡的數，粗框是正在看的數，紅色是剛被丟掉的數。",
              {"loop": ("看下一個數", "gray"), "push": ("放進堆積", "blue"), "check": ("檢查堆積的大小", "orange"),
               "pop": ("丟掉最小的", "red"), "done": ("完成", "dark")})
    heap = []  # (值, 索引)

    def aux():
        return f"最小堆積（大小上限 {k}）= [" + ", ".join(str(v) for v, _ in heap) + "]　堆積頂端（最小）= " + (str(heap[0][0]) if heap else "—")

    def cls(i, extra=None):
        c = {j: "a" for _, j in heap}
        c[i] = "hot"
        c.update(extra or {})
        return c

    for i, x in enumerate(nums):
        t.step("loop", f"i = {i}，x = {x}。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
        heapq.heappush(heap, (x, i))
        t.step("push", f"{x} 先放進堆積。", f"堆積大小 = {len(heap)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
        if len(heap) > k:
            t.step("check", f"堆積有 {len(heap)} 個，超過 k = {k}：最小的一定不在前 {k} 大裡。", f"堆積大小 = {len(heap)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
            v, j = heapq.heappop(heap)
            t.step("pop", f"丟掉堆積頂端 {v}。", f"堆積大小 = {len(heap)}", "進行中", [(i, "i", "top")], cls(i, {j: "x"}), aux=aux())
        else:
            t.step("check", f"堆積有 {len(heap)} 個，還沒超過 k = {k}，不用丟。", f"堆積大小 = {len(heap)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
    ans = heap[0][0]
    t.step("done", f"堆積裡留著最大的 {k} 個數，堆積頂端 {ans} 就是第 {k} 大。", "結束", f"答案 = {ans}", [], {j: "b" for _, j in heap}, aux=aux())
    return t.finish(ans)


def greedy_heap():
    stones = [2, 7, 4, 1, 8, 1]
    n = len(stones)
    t = Trace("greedy-heap", "LC 1046 · 最後一塊石頭的重量", f"石頭 {stones}，每次取最重的兩塊互相撞擊，剩下的放回去。", stones,
              "格子裡是目前堆積裡的石頭（由重到輕排好方便看），紅色是這一輪取出的兩塊，綠色是剛放回的。",
              {"loop": ("還有兩塊以上", "gray"), "pop": ("取出最重的兩塊", "red"), "check": ("比較兩塊", "orange"),
               "push": ("把剩下的放回", "blue"), "done": ("完成", "dark")})
    pool = sorted(stones, reverse=True)

    def show(p):
        return list(p) + [""] * (n - len(p))

    def aux(p):
        return "最大堆積（取負數實作）內容 = [" + ", ".join(map(str, sorted(p, reverse=True))) + "]"

    while len(pool) > 1:
        t.step("loop", f"堆積裡還有 {len(pool)} 塊，可以再撞一次。", f"剩 {len(pool)} 塊", "進行中", [], {}, cells=show(pool), aux=aux(pool))
        a, b = pool[0], pool[1]
        t.step("pop", f"取出最重的 {a} 和次重的 {b}。", f"剩 {len(pool)} 塊", "進行中", [], {0: "x", 1: "x"}, cells=show(pool), aux=aux(pool))
        pool = pool[2:]
        if a != b:
            t.step("check", f"{a} ≠ {b}：撞完會剩下 {a - b}。", f"剩 {len(pool)} 塊", "進行中", [], {}, cells=show(pool), aux=aux(pool))
            pool = sorted(pool + [a - b], reverse=True)
            t.step("push", f"把 {a - b} 放回堆積裡。", f"剩 {len(pool)} 塊", "進行中", [], {pool.index(a - b): "b"}, cells=show(pool), aux=aux(pool))
        else:
            t.step("check", f"{a} = {b}：兩塊都碎光，什麼也不用放回。", f"剩 {len(pool)} 塊", "進行中", [], {}, cells=show(pool), aux=aux(pool))
    ans = pool[0] if pool else 0
    t.step("done", f"只剩 {len(pool)} 塊，答案 = {ans}。", "結束", f"答案 = {ans}", [], {0: "b"} if pool else {}, cells=show(pool), aux=aux(pool))
    return t.finish(ans)


def sweep_heap():
    iv = sorted([[0, 30], [5, 10], [15, 20], [20, 25]])
    n = len(iv)
    labels = [f"{s}-{e}" for s, e in iv]
    t = Trace("sweep-heap", "LC 253 · 會議室 II", f"會議 {labels}（已依開始時間排序），最少需要幾間會議室？", labels,
              "藍色是已經安排的會議，粗框是正在看的會議；下面一列是處理完這場後，同時使用的會議室數。",
              {"loop": ("看下一場會議", "gray"), "check": ("看最早結束的會議室", "orange"), "pop": ("沿用那一間", "red"),
               "push": ("佔用一間", "blue"), "done": ("完成", "dark")},
              row2_label="處理完後，使用中的會議室數")
    ends = []
    r2 = [""] * n

    def aux():
        return "最小堆積（使用中會議室的結束時間）= [" + ", ".join(map(str, sorted(ends))) + "]"

    for i, (s, e) in enumerate(iv):
        c = {j: "a" for j in range(i)}
        c[i] = "hot"
        t.step("loop", f"第 {i + 1} 場：{s} 開始、{e} 結束。", f"i = {i}", "進行中", [(i, "i", "top")], c, list(r2), aux())
        if ends and min(ends) <= s:
            t.step("check", f"最早結束的是 {min(ends)} ≤ 開始時間 {s}：那間已經空出來了。", f"i = {i}", "進行中", [(i, "i", "top")], c, list(r2), aux())
            m = min(ends)
            ends.remove(m)
            t.step("pop", f"沿用那間會議室，拿掉舊的結束時間 {m}。", f"i = {i}", "進行中", [(i, "i", "top")], c, list(r2), aux())
        else:
            why = "目前沒有使用中的會議室" if not ends else f"最早結束的是 {min(ends)} > 開始時間 {s}：每間都還在用"
            t.step("check", f"{why}，要再開一間。", f"i = {i}", "進行中", [(i, "i", "top")], c, list(r2), aux())
        ends.append(e)
        r2[i] = str(len(ends))
        t.step("push", f"這場會議結束時間 {e} 放進堆積。現在有 {len(ends)} 間在使用。", f"i = {i}", "進行中", [(i, "i", "top")], c, list(r2), aux())
    t.step("done", f"堆積裡剩 {len(ends)} 個結束時間，就是需要的會議室數：{len(ends)}。", "結束", f"答案 = {len(ends)}", [], {j: "b" for j in range(n)}, list(r2), aux())
    return t.finish(len(ends))


# ---------------------------------------------------------------- 並查集
def _uf_state(n):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x

    return parent, find, root


def uf_count():
    n, edges = 6, [(0, 1), (1, 2), (3, 4), (2, 0)]
    t = Trace("uf-count", "LC 547 · 省份數量（連通分量個數）", f"{n} 個點（編號 0 到 {n - 1}），邊 {edges}，有幾個連通分量？", list(range(n)),
              "下面一列是每個點的 parent（指向自己的就是根）。粗框是正在處理的邊兩端，藍色是已經被合併過的點。",
              {"loop": ("看下一條邊", "gray"), "find": ("各自找根", "orange"), "check": ("比較兩個根", "blue"),
               "union": ("合併", "green"), "done": ("完成", "dark")},
              row2_label="parent[x]")
    parent, find, root = _uf_state(n)
    count = n
    touched = set()

    def r2():
        return [str(p) for p in parent]

    def cls(a, b):
        c = {x: "a" for x in touched}
        c[a] = "hot"
        c[b] = "hot"
        return c

    for a, b in edges:
        mk = [(a, "a", "top"), (b, "b", "bottom")] if a != b else [(a, "a,b", "top")]
        t.step("loop", f"看邊 ({a}, {b})。目前 {count} 組。", f"count = {count}", "進行中", mk, cls(a, b), r2())
        ra, rb = find(a), find(b)
        t.step("find", f"{a} 的根是 {ra}，{b} 的根是 {rb}。", f"count = {count}", "進行中", mk, cls(a, b), r2())
        if ra != rb:
            t.step("check", f"根不同（{ra} ≠ {rb}）：原本不在同一組。", f"count = {count}", "進行中", mk, cls(a, b), r2())
            parent[ra] = rb
            count -= 1
            touched |= {a, b}
            t.step("union", f"parent[{ra}] = {rb}，合併成一組。剩 {count} 組。", f"count = {count}", "進行中", mk, cls(a, b), r2())
        else:
            t.step("check", f"根相同（都是 {ra}）：早就連通了，什麼也不用做。", f"count = {count}", "進行中", mk, cls(a, b), r2())
    t.step("done", f"所有邊都看完，共 {count} 個連通分量。", "結束", f"答案 = {count}", [], {x: "b" for x in range(n)}, r2())
    return t.finish(count)


def uf_group():
    s, pairs = "dcab", [[0, 3], [1, 2]]
    n = len(s)
    t = Trace("uf-group", "LC 1202 · 交換字串中的元素", f"字串 \"{s}\"，可以交換的位置對 {pairs}，求字典序最小的結果。", list(s),
              "下面一列是每個位置所屬那組的「根」。粗框是正在處理的位置，綠色是已經排好的組。",
              {"union": ("把可互換的位置併成一組", "orange"), "group": ("依根分組", "blue"), "fill": ("組內排序後放回", "green"), "done": ("完成", "dark")},
              row2_label="所屬組的根")
    parent, find, root = _uf_state(n)
    res = list(s)

    def r2():
        return [str(root(i)) for i in range(n)]

    for a, b in pairs:
        parent[find(a)] = find(b)
        t.step("union", f"位置 {a} 和 {b} 可以互換，併成同一組。", "分組中", "進行中", [(a, "a", "top"), (b, "b", "top")], {a: "hot", b: "hot"}, r2())
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
        t.step("group", f"位置 {i} 的根是 {find(i)}，放進那一組。", "分組中", "進行中", [(i, "i", "top")], {i: "hot"}, r2())
    done = set()
    for r, idxs in groups.items():
        chars = sorted(res[i] for i in idxs)
        for i, c in zip(idxs, chars):
            res[i] = c
        done |= set(idxs)
        t.step("fill", f"位置 {idxs} 這一組：字元排序成 {chars}，依序放回去。", "排序中", "進行中", [], {i: "b" for i in done}, r2(), cells=list(res))
    out = "".join(res)
    t.step("done", f"每一組都排好了，答案 \"{out}\"。", "結束", f"答案 = {out}", [], {i: "b" for i in range(n)}, r2(), cells=list(res))
    return t.finish(out)


def uf_size():
    n, edges = 7, [(0, 1), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6)]
    t = Trace("uf-size", "按大小合併（最大連通分量）", f"{n} 個點，邊 {edges}，最大的連通分量有幾個點？", list(range(n)),
              "下面一列是每個點所在那一組的大小。粗框是正在處理的邊兩端，藍色是已經合併過的點。",
              {"loop": ("看下一條邊", "gray"), "find": ("各自找根", "orange"), "check": ("比較兩個根", "blue"),
               "union": ("小的掛到大的下面", "green"), "size": ("更新大小", "green"), "done": ("完成", "dark")},
              row2_label="所在組的大小")
    parent, find, root = _uf_state(n)
    size = [1] * n
    best = 1
    touched = set()

    def r2():
        return [str(size[root(i)]) for i in range(n)]

    def cls(a, b):
        c = {x: "a" for x in touched}
        c[a] = "hot"
        c[b] = "hot"
        return c

    for a, b in edges:
        mk = [(a, "a", "top"), (b, "b", "bottom")]
        st = f"最大 = {best}"
        t.step("loop", f"看邊 ({a}, {b})。", st, "進行中", mk, cls(a, b), r2())
        ra, rb = find(a), find(b)
        t.step("find", f"{a} 的根是 {ra}（大小 {size[ra]}），{b} 的根是 {rb}（大小 {size[rb]}）。", st, "進行中", mk, cls(a, b), r2())
        if ra != rb:
            t.step("check", "根不同，要合併。", st, "進行中", mk, cls(a, b), r2())
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            t.step("union", f"{rb} 這組（較小）掛到 {ra} 底下。", st, "進行中", mk, cls(a, b), r2())
            size[ra] += size[rb]
            best = max(best, size[ra])
            touched |= {a, b}
            t.step("size", f"size[{ra}] = {size[ra]}。目前最大的組有 {best} 個點。", f"最大 = {best}", "進行中", mk, cls(a, b), r2())
        else:
            t.step("check", f"根相同（都是 {ra}）：早就在同一組，不用合併。", st, "進行中", mk, cls(a, b), r2())
    t.step("done", f"最大的連通分量有 {best} 個點。", "結束", f"答案 = {best}", [], {x: "b" for x in range(n)}, r2())
    return t.finish(best)


# ---------------------------------------------------------------- 動態規劃
def dp_linear():
    nums = [2, 7, 9, 3, 1]
    n = len(nums)
    t = Trace("dp-linear", "LC 198 · 打家劫舍", f"房子裡的錢 {nums}，相鄰的房子不能同時偷，最多能偷多少？", ["∅"] + nums,
              "第一列是每間房（∅ 是 0 間房）；下面一列是 dp：只考慮前 i 間房最多能偷多少。藍色是已經算好的格子，粗框是這一步要算的格子。",
              {"base": ("起點", "gray"), "loop": ("算下一格", "orange"), "transition": ("轉移", "green"), "done": ("完成", "dark")},
              row2_label="dp[i]：前 i 間房最多能偷多少")
    dp = [0] * (n + 1)
    known = [True] + [False] * n

    def r2():
        return [str(dp[i]) if known[i] else "" for i in range(n + 1)]

    def cls(i):
        c = {j: "a" for j in range(n + 1) if known[j]}
        c[i] = "hot"
        return c

    dp[1] = nums[0]
    known[1] = True
    t.step("base", f"0 間房 dp[0] = 0；只有一間房，直接偷：dp[1] = {nums[0]}。", "起點", "進行中", [], {0: "a", 1: "a"}, r2())
    for i in range(2, n + 1):
        t.step("loop", f"要算 dp[{i}]：前 {i} 間房。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), r2())
        skip, take = dp[i - 1], dp[i - 2] + nums[i - 1]
        dp[i] = max(skip, take)
        known[i] = True
        t.step("transition", f"不偷第 {i} 間：dp[{i - 1}] = {skip}；偷它：dp[{i - 2}] + {nums[i - 1]} = {take}。取較大的 {dp[i]}。", f"i = {i}", "進行中", [(i, "i", "top")], cls(i), r2())
    t.step("done", f"答案是 dp[{n}] = {dp[n]}。", "結束", f"答案 = {dp[n]}", [], {j: "b" for j in range(n + 1)}, r2())
    return t.finish(dp[n])


def knapsack():
    nums = [1, 5, 11, 5]
    target = 11
    t = Trace("knapsack", "LC 416 · 分割等和子集合（0/1 背包）", f"{nums} 的總和是 {sum(nums)}，能不能分成和各為 {target} 的兩堆？即：能不能挑一些數湊出 {target}。", list(range(target + 1)),
              "第一列是「要湊的和」0 到 11；下面一列 T 表示湊得出。藍色是目前湊得出的和，綠色是這一輪新增的。",
              {"init": ("起點", "gray"), "loop": ("放入下一個物品", "orange"), "update": ("更新 dp（由大到小）", "green"), "done": ("完成", "dark")},
              row2_label="dp[j]：湊得出和 j 嗎？（T = 可以）")
    dp = [False] * (target + 1)
    dp[0] = True

    def r2():
        return ["T" if v else "·" for v in dp]

    def cls(new=()):
        c = {j: "a" for j in range(target + 1) if dp[j]}
        c.update({j: "b" for j in new})
        return c

    t.step("init", "什麼都不選，和是 0：dp[0] = T。", "起點", "進行中", [], cls(), r2())
    for x in nums:
        t.step("loop", f"放入物品 {x}。", f"物品 = {x}", "進行中", [(x, "x", "top")] if x <= target else [], cls(), r2())
        new = []
        for j in range(target, x - 1, -1):
            if not dp[j] and dp[j - x]:
                dp[j] = True
                new.append(j)
        shown = "、".join(map(str, sorted(new))) or "沒有"
        t.step("update", f"j 從 {target} 往下到 {x}：dp[j] = dp[j] 或 dp[j − {x}]。新增湊得出的和：{shown}。（由大到小，所以 {x} 不會被用兩次）", f"物品 = {x}", "進行中", [(x, "x", "top")] if x <= target else [], cls(new), r2())
    t.step("done", f"dp[{target}] = {'T' if dp[target] else '·'}，答案：{'可以' if dp[target] else '不行'}。", "結束", f"答案 = {dp[target]}", [(target, "目標", "top")], {target: "b"}, r2())
    return t.finish(dp[target])


def seq_dp():
    a, b = "abcde", "ace"
    n, m = len(a), len(b)
    t = Trace("seq-dp", "LC 1143 · 最長共同子序列", f"a = \"{a}\"，b = \"{b}\"，求最長共同子序列的長度。", ["∅"] + list(b),
              "第一列是 b 的每個字（∅ 是空字串）；下面一列是目前這一列 i 的 dp 值，dp[i][j] = a 的前 i 個字、b 的前 j 個字的答案。粗框是正在算的格子。",
              {"loop": ("換下一個字", "gray"), "check": ("比較兩個字", "orange"), "match": ("一樣：左上角 + 1", "green"), "skip": ("不一樣：取上方或左方較大的", "blue"), "done": ("完成", "dark")},
              row2_label="目前這一列 dp[i][j]")
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        row = [str(dp[i][j]) if j == 0 else "" for j in range(m + 1)]
        t.step("loop", f"a 的第 {i} 個字是 \"{a[i - 1]}\"。上一列：{dp[i - 1]}。", f"i = {i}", "進行中", [], {}, list(row), f"a[{i - 1}] = \"{a[i - 1]}\"　上一列 dp[{i - 1}] = {dp[i - 1]}")
        for j in range(1, m + 1):
            mk = [(j, "j", "top")]
            t.step("check", f"a[{i - 1}] = \"{a[i - 1]}\"，b[{j - 1}] = \"{b[j - 1]}\"：{'一樣' if a[i - 1] == b[j - 1] else '不一樣'}。", f"i = {i}，j = {j}", "進行中", mk, {j: "hot"}, list(row), f"上一列 dp[{i - 1}] = {dp[i - 1]}")
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                row[j] = str(dp[i][j])
                t.step("match", f"dp[{i}][{j}] = dp[{i - 1}][{j - 1}] + 1 = {dp[i][j]}。", f"i = {i}，j = {j}", "進行中", mk, {j: "b"}, list(row), f"上一列 dp[{i - 1}] = {dp[i - 1]}")
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                row[j] = str(dp[i][j])
                t.step("skip", f"dp[{i}][{j}] = max(上方 {dp[i - 1][j]}，左方 {dp[i][j - 1]}) = {dp[i][j]}。", f"i = {i}，j = {j}", "進行中", mk, {j: "a"}, list(row), f"上一列 dp[{i - 1}] = {dp[i - 1]}")
    ans = dp[n][m]
    t.step("done", f"答案是 dp[{n}][{m}] = {ans}。", "結束", f"答案 = {ans}", [(m, "答案", "top")], {m: "b"}, [str(v) for v in dp[n]], f"最後一列 dp[{n}] = {dp[n]}")
    return t.finish(ans)


# ---------------------------------------------------------------- 貪心
def sort_match():
    g, s = [7, 1, 10, 2], [9, 1, 5, 3]
    g, s = sorted(g), sorted(s)
    t = Trace("sort-match", "LC 455 · 分發餅乾", f"孩子的胃口（由小到大）{g}，餅乾大小（由小到大）{s}，最多能滿足幾個孩子？", s,
              "格子是每塊餅乾（由小到大）；下面一列是這塊餅乾餵給了哪個胃口的孩子。粗框是正在看的餅乾，藍色是已經餵出去的餅乾。",
              {"loop": ("看下一塊餅乾", "gray"), "check": ("夠不夠餵？", "orange"), "assign": ("餵給他", "green"), "done": ("完成", "dark")},
              row2_label="這塊餅乾餵給誰（胃口）")
    n = len(s)
    r2 = [""] * n
    i = 0
    used = set()

    def aux():
        nxt = f"下一個要餵的孩子胃口 = {g[i]}" if i < len(g) else "孩子都餵完了"
        return f"孩子（由小到大）= {g}　已滿足 {i} 個　{nxt}"

    for k, x in enumerate(s):
        c = {j: "a" for j in used}
        c[k] = "hot"
        t.step("loop", f"餅乾 {x}。", f"滿足 {i} 個", "進行中", [(k, "餅乾", "top")], c, list(r2), aux())
        if i < len(g) and g[i] <= x:
            t.step("check", f"{x} ≥ 胃口 {g[i]}：夠。", f"滿足 {i} 個", "進行中", [(k, "餅乾", "top")], c, list(r2), aux())
            r2[k] = str(g[i])
            i += 1
            used.add(k)
            c = {j: "a" for j in used}
            c[k] = "b"
            t.step("assign", f"餵給胃口 {g[i - 1]} 的孩子。已滿足 {i} 個。", f"滿足 {i} 個", "進行中", [(k, "餅乾", "top")], c, list(r2), aux())
        else:
            why = "孩子都滿足了" if i >= len(g) else f"{x} < 胃口 {g[i]}：太小，這塊餅乾誰也餵不了（比它大的孩子更不行）"
            t.step("check", why + "。", f"滿足 {i} 個", "進行中", [(k, "餅乾", "top")], c, list(r2), aux())
    t.step("done", f"餅乾都看完了，共滿足 {i} 個孩子。", "結束", f"答案 = {i}", [], {j: "b" for j in used}, list(r2), aux())
    return t.finish(i)


def greedy_interval():
    iv = [[1, 2], [2, 3], [3, 4], [1, 3]]
    srt = sorted(iv, key=lambda x: x[1])
    n = len(srt)
    labels = [f"{a}-{b}" for a, b in srt]
    t = Trace("greedy-interval", "LC 435 · 無重疊區間", f"區間 {iv}，最少要移除幾個，剩下的才互不重疊？", labels,
              "格子是依「結束時間」排序後的區間；下面一列是保留（✓）或移除（✗）。粗框是正在看的區間，藍色是保留的。",
              {"sort": ("依結束時間排序", "gray"), "loop": ("看下一個區間", "gray"), "check": ("跟上一個保留的重疊嗎？", "orange"),
               "keep": ("保留", "green"), "done": ("完成", "dark")},
              row2_label="保留 ✓ / 移除 ✗")
    r2 = [""] * n
    t.step("sort", f"依結束時間排序：{srt}。結束得越早，越不會擋到後面的區間。", "排序後", "進行中", [], {}, list(r2), "end = −∞，keep = 0")
    end, keep = float("-inf"), 0
    kept = set()
    for k, (a, b) in enumerate(srt):
        shown = "−∞" if end == float("-inf") else str(end)
        c = {j: "a" for j in kept}
        c[k] = "hot"
        t.step("loop", f"看區間 [{a}, {b}]。", f"keep = {keep}", "進行中", [(k, "i", "top")], c, list(r2), f"end = {shown}，keep = {keep}")
        if a >= end:
            t.step("check", f"開始 {a} ≥ end {shown}：不重疊。", f"keep = {keep}", "進行中", [(k, "i", "top")], c, list(r2), f"end = {shown}，keep = {keep}")
            keep += 1
            end = b
            kept.add(k)
            r2[k] = "✓"
            c = {j: "a" for j in kept}
            c[k] = "b"
            t.step("keep", f"保留它。keep = {keep}，end = {end}。", f"keep = {keep}", "進行中", [(k, "i", "top")], c, list(r2), f"end = {end}，keep = {keep}")
        else:
            r2[k] = "✗"
            t.step("check", f"開始 {a} < end {shown}：重疊，這個區間要移除。", f"keep = {keep}", "進行中", [(k, "i", "top")], {**{j: "a" for j in kept}, k: "x"}, list(r2), f"end = {shown}，keep = {keep}")
    ans = n - keep
    t.step("done", f"保留 {keep} 個，要移除 {n} − {keep} = {ans} 個。", "結束", f"答案 = {ans}", [], {j: "b" for j in kept}, list(r2), f"end = {end}，keep = {keep}")
    return t.finish(ans)


def greedy_reach():
    nums = [3, 2, 1, 0, 4]
    n = len(nums)
    t = Trace("greedy-reach", "LC 55 · 跳躍遊戲", f"每格的數字是最多能往右跳幾格：{nums}，能不能從第 0 格跳到最後一格？", nums,
              "藍色是目前到得了的範圍，粗框是正在看的位置；下面一列是走到這裡時，最遠能到哪（far）。",
              {"loop": ("走到下一格", "gray"), "check": ("這格到得了嗎？", "orange"), "update": ("更新最遠", "green"), "done": ("完成", "dark")},
              row2_label="走到這格後，最遠能到哪（far）")
    r2 = [""] * n
    far = 0
    ans = True
    for i, x in enumerate(nums):
        c = {j: "a" for j in range(min(far, n - 1) + 1)}
        c[i] = "hot"
        t.step("loop", f"走到位置 {i}（數字 {x}）。目前最遠到 {far}。", f"far = {far}", "進行中", [(i, "i", "top")], c, list(r2), f"目前到得了的範圍：0 到 {far}")
        if i > far:
            t.step("check", f"位置 {i} > far = {far}：這格到不了。", f"far = {far}", "進行中", [(i, "i", "top")], {**c, i: "x"}, list(r2), f"目前到得了的範圍：0 到 {far}")
            ans = False
            t.step("done", f"到不了位置 {i}，所以到不了最後一格。答案：不行。", "結束", "答案 = False", [(i, "i", "top")], {**c, i: "x"}, list(r2), f"目前到得了的範圍：0 到 {far}")
            break
        t.step("check", f"位置 {i} ≤ far = {far}：到得了。", f"far = {far}", "進行中", [(i, "i", "top")], c, list(r2), f"目前到得了的範圍：0 到 {far}")
        far = max(far, i + x)
        r2[i] = str(far)
        c = {j: "a" for j in range(min(far, n - 1) + 1)}
        c[i] = "hot"
        t.step("update", f"從 {i} 出發最遠到 {i} + {x} = {i + x}，far = max(…) = {far}。", f"far = {far}", "進行中", [(i, "i", "top")], c, list(r2), f"目前到得了的範圍：0 到 {far}")
    else:
        t.step("done", "每一格都到得了，答案：可以。", "結束", "答案 = True", [], {j: "b" for j in range(n)}, list(r2), f"far = {far}")
    return t.finish(ans)


# ---------------------------------------------------------------- 回溯
def bt_subset():
    nums = [1, 2, 3]
    n = len(nums)
    t = Trace("bt-subset", "LC 78 · 子集合", f"陣列 {nums}，列出所有子集合。", nums,
              "藍色是目前路徑（path）裡已經選的數，粗框是這一步正在考慮的數，紅色是剛被拿掉的數。",
              {"record": ("收集目前的路徑", "green"), "loop": ("考慮下一個數", "gray"), "choose": ("選它", "blue"),
               "recurse": ("往下一層", "orange"), "undo": ("回溯：拿掉它", "red"), "done": ("完成", "dark")})
    path, pidx, res = [], [], []

    def aux():
        return f"path = {path}　已收集 {len(res)} 個：{res}"

    def cls(i=None, extra=None):
        c = {j: "a" for j in pidx}
        if i is not None:
            c[i] = "hot"
        c.update(extra or {})
        return c

    def dfs(start):
        res.append(list(path))
        t.step("record", f"收集目前的路徑 {path}（空的也是一個子集合）。", f"深度 {len(path)}", "進行中", [(start, "start", "top")] if start < n else [], cls(), aux=aux())
        for i in range(start, n):
            t.step("loop", f"從 start = {start} 往後，考慮第 {i} 個數 {nums[i]}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
            path.append(nums[i])
            pidx.append(i)
            t.step("choose", f"選 {nums[i]}，path = {path}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(), aux=aux())
            t.step("recurse", f"往下一層，下一層從 {i + 1} 開始（只能選後面的數，才不會重複）。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(), aux=aux())
            dfs(i + 1)
            pidx.pop()
            path.pop()
            t.step("undo", f"回到這一層：把 {nums[i]} 拿掉，path = {path}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(None, {i: "x"}), aux=aux())

    dfs(0)
    t.step("done", f"全部走完，共 {len(res)} 個子集合（2ⁿ = {2 ** n}）。", "結束", f"答案 = {len(res)} 個子集合", [], {}, aux=aux())
    return t.finish(res)


def bt_permutation():
    nums = [1, 2, 3]
    n = len(nums)
    t = Trace("bt-permutation", "LC 46 · 全排列", f"陣列 {nums}，列出所有排列。", nums,
              "藍色是已經用過的數（used），粗框是這一步正在看的數，紅色是剛被拿掉的數。",
              {"record": ("排滿了：收集", "green"), "loop": ("看下一個數", "gray"), "skip": ("用過了，跳過", "orange"),
               "choose": ("選它", "blue"), "recurse": ("往下一層", "orange"), "undo": ("回溯：還原", "red"), "done": ("完成", "dark")})
    path, used, res = [], [False] * n, []

    def aux():
        return f"path = {path}　已收集 {len(res)} 個"

    def cls(i=None, extra=None):
        c = {j: "a" for j in range(n) if used[j]}
        if i is not None:
            c[i] = "hot"
        c.update(extra or {})
        return c

    def dfs():
        if len(path) == n:
            res.append(list(path))
            t.step("record", f"排滿了：收集 {path}。", f"深度 {len(path)}", "進行中", [], cls(), aux=aux())
            return
        for i in range(n):
            t.step("loop", f"這一層看第 {i} 個數 {nums[i]}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
            if used[i]:
                t.step("skip", f"{nums[i]} 已經在 path 裡了，跳過。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(i), aux=aux())
                continue
            used[i] = True
            path.append(nums[i])
            t.step("choose", f"選 {nums[i]}，path = {path}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(), aux=aux())
            t.step("recurse", "往下一層。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(), aux=aux())
            dfs()
            path.pop()
            used[i] = False
            t.step("undo", f"拿掉 {nums[i]}，還原 used。path = {path}。", f"深度 {len(path)}", "進行中", [(i, "i", "top")], cls(None, {i: "x"}), aux=aux())

    dfs()
    t.step("done", f"全部走完，共 {len(res)} 個排列（n! = 6）。", "結束", f"答案 = {len(res)} 個排列", [], {}, aux=aux())
    return t.finish(res)


def bt_constraint():
    n = 4
    t = Trace("bt-constraint", "LC 52 · N 皇后（n = 4）", "在 4×4 的棋盤放 4 個皇后，彼此不能同欄、同斜線，有幾種擺法？一列放一個，逐列往下。", [""] * n,
              "格子是每一列的皇后所在的欄（空白是還沒放）。藍色是已經放好的列，粗框是正在決定的那一列。",
              {"record": ("擺滿了：一種擺法", "green"), "loop": ("開始這一列", "gray"), "check": ("會被攻擊嗎？", "orange"),
               "choose": ("放下皇后", "blue"), "recurse": ("往下一列", "orange"), "undo": ("回溯：拿起皇后", "red"), "done": ("完成", "dark")})
    q = [None] * n
    cols, d1, d2 = set(), set(), set()
    count = [0]

    def cells():
        return ["" if v is None else str(v) for v in q]

    def aux():
        return f"已擺好 {sum(v is not None for v in q)} 個　欄 {sorted(cols)}　斜線 r−c {sorted(d1)}　斜線 r+c {sorted(d2)}　解 {count[0]} 個"

    def cls(r=None, extra=None):
        c = {j: "a" for j in range(n) if q[j] is not None}
        if r is not None:
            c[r] = "hot"
        c.update(extra or {})
        return c

    def dfs(r):
        if r == n:
            count[0] += 1
            t.step("record", f"4 列都放好了：第 {count[0]} 種擺法 {q}。", "完成一種", "進行中", [], cls(), cells=cells(), aux=aux())
            return
        t.step("loop", f"第 {r} 列：逐欄嘗試。", f"第 {r} 列", "進行中", [(r, "r", "top")], cls(r), cells=cells(), aux=aux())
        for c in range(n):
            why = "同欄" if c in cols else "同「\\」斜線" if r - c in d1 else "同「/」斜線" if r + c in d2 else None
            t.step("check", f"第 {r} 列放第 {c} 欄：{'衝突（' + why + '），跳過' if why else '沒有衝突'}。", f"第 {r} 列", "進行中", [(r, "r", "top")], cls(r), cells=cells(), aux=aux())
            if why:
                continue
            q[r] = c
            cols.add(c); d1.add(r - c); d2.add(r + c)
            t.step("choose", f"放下皇后：第 {r} 列第 {c} 欄。", f"第 {r} 列", "進行中", [(r, "r", "top")], cls(), cells=cells(), aux=aux())
            t.step("recurse", "往下一列。", f"第 {r} 列", "進行中", [(r, "r", "top")], cls(), cells=cells(), aux=aux())
            dfs(r + 1)
            q[r] = None
            cols.remove(c); d1.remove(r - c); d2.remove(r + c)
            t.step("undo", f"拿起第 {r} 列的皇后，換下一欄。", f"第 {r} 列", "進行中", [(r, "r", "top")], cls(None, {r: "x"}), cells=cells(), aux=aux())

    dfs(0)
    t.step("done", f"全部走完，共 {count[0]} 種擺法。", "結束", f"答案 = {count[0]}", [], {}, cells=cells(), aux=aux())
    return t.finish(count[0])


# ---------------------------------------------------------------- 圖走訪
def grid_dfs():
    grid = [["1", "1", "0", "0"], ["0", "1", "0", "1"], ["0", "0", "0", "1"]]
    m, n = 3, 4
    t = Trace("grid-dfs", "LC 200 · 島嶼數量", "網格（每列 4 格，由上到下共 3 列，攤平成一排）：" + " / ".join("".join(r) for r in grid) + "。上下左右相連的 1 算同一座島，有幾座？", [c for r in grid for c in r],
              "格子由左到右、由上到下是整個網格（每 4 格一列）。粗框是正在看的格子，藍色是這座島剛被沉掉的格子。",
              {"loop": ("掃描下一格", "gray"), "check": ("遇到陸地", "orange"), "count": ("發現新島", "green"),
               "sink": ("沉掉這一格", "blue"), "spread": ("往四個方向擴散", "orange"), "done": ("完成", "dark")})
    g = [row[:] for row in grid]
    count = [0]
    sunk = []

    def cells():
        return [c for r in g for c in r]

    def at(i, j):
        return i * n + j

    def aux():
        return f"已發現 {count[0]} 座島（走過的陸地會被改成 0）"

    def dfs(i, j):
        if not (0 <= i < m and 0 <= j < n) or g[i][j] != "1":
            return
        g[i][j] = "0"
        sunk.append(at(i, j))
        t.step("sink", f"沉掉 ({i}, {j})。", f"島 = {count[0]}", "進行中", [(at(i, j), "dfs", "top")], {k: "b" for k in sunk}, cells=cells(), aux=aux())
        t.step("spread", f"從 ({i}, {j}) 往下、上、右、左四個方向找陸地。", f"島 = {count[0]}", "進行中", [(at(i, j), "dfs", "top")], {k: "b" for k in sunk}, cells=cells(), aux=aux())
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dfs(i + di, j + dj)

    for i in range(m):
        for j in range(n):
            t.step("loop", f"看 ({i}, {j})：{g[i][j]}。", f"島 = {count[0]}", "進行中", [(at(i, j), "i,j", "top")], {at(i, j): "hot"}, cells=cells(), aux=aux())
            if g[i][j] == "1":
                t.step("check", f"({i}, {j}) 是還沒走過的陸地。", f"島 = {count[0]}", "進行中", [(at(i, j), "i,j", "top")], {at(i, j): "hot"}, cells=cells(), aux=aux())
                count[0] += 1
                t.step("count", f"發現第 {count[0]} 座島。", f"島 = {count[0]}", "進行中", [(at(i, j), "i,j", "top")], {at(i, j): "hot"}, cells=cells(), aux=aux())
                sunk.clear()
                dfs(i, j)
    t.step("done", f"整個網格掃完，共 {count[0]} 座島。", "結束", f"答案 = {count[0]}", [], {}, cells=cells(), aux=aux())
    return t.finish(count[0])


def bfs_shortest():
    grid = [[0, 0, 0], [1, 1, 0], [1, 1, 0]]
    n = 3
    t = Trace("bfs-shortest", "LC 1091 · 二進位矩陣中的最短路徑", "3×3 網格（每 3 格一列，攤平成一排）：" + " / ".join("".join(map(str, r)) for r in grid) + "。0 可走、1 是牆，八個方向都能走，從左上走到右下最短要經過幾格？", [c for r in grid for c in r],
              "格子由左到右、由上到下是整個網格（每 3 格一列）；下面一列是起點到這一格的距離。粗框是剛取出的格子，藍色是已經走到過的格子。",
              {"loop": ("佇列還有格子", "gray"), "pop": ("取出隊首", "orange"), "expand": ("看八個方向", "blue"), "push": ("新格子進隊尾", "green"), "done": ("到終點", "dark")},
              row2_label="起點到這格的距離 dist")
    from collections import deque
    dist = [[-1] * n for _ in range(n)]
    dist[0][0] = 1
    q = deque([(0, 0)])

    def r2():
        return [str(dist[i][j]) if dist[i][j] > 0 else "" for i in range(n) for j in range(n)]

    def aux():
        return "佇列 = [" + ", ".join(f"({i},{j})" for i, j in q) + "]"

    def seen():
        return {i * n + j: "a" for i in range(n) for j in range(n) if dist[i][j] > 0}

    ans = -1
    while q:
        t.step("loop", f"佇列裡有 {len(q)} 格。", f"佇列 {len(q)} 格", "進行中", [], seen(), r2(), aux())
        i, j = q.popleft()
        c = seen()
        c[i * n + j] = "hot"
        t.step("pop", f"取出 ({i}, {j})，距離 {dist[i][j]}。", f"取出 ({i}, {j})", "進行中", [(i * n + j, "cur", "top")], c, r2(), aux())
        if i == n - 1 and j == n - 1:
            ans = dist[i][j]
            t.step("done", f"({i}, {j}) 就是終點，距離 {ans}：第一次走到就是最短。", "結束", f"答案 = {ans}", [(i * n + j, "終點", "top")], {**seen(), i * n + j: "b"}, r2(), aux())
            break
        new = []
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] == 0 and dist[ni][nj] < 0:
                    new.append((ni, nj))
        shown = "、".join(f"({a},{b})" for a, b in new) or "沒有"
        t.step("expand", f"看八個方向：新走到的格子 {shown}。", f"取出 ({i}, {j})", "進行中", [(i * n + j, "cur", "top")], c, r2(), aux())
        for ni, nj in new:
            dist[ni][nj] = dist[i][j] + 1
            q.append((ni, nj))
            t.step("push", f"({ni}, {nj}) 距離 {dist[ni][nj]}，排進隊尾。", f"取出 ({i}, {j})", "進行中", [(ni * n + nj, "new", "top")], {**seen(), i * n + j: "hot"}, r2(), aux())
    return t.finish(ans)


def topo_sort():
    n = 6
    pre = [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3]]
    t = Trace("topo-sort", "LC 210 · 課程表 II（拓撲排序）", f"{n} 門課，先修關係 [a, b] 表示要先修 b 才能修 a：{pre}。排出一種修課順序。", list(range(n)),
              "格子是課程編號；下面一列是每門課「還有幾門先修課沒修完」（入度）。粗框是正在處理的課，藍色是已經修完的課。",
              {"build": ("建圖並算入度", "gray"), "init": ("入度 0 的先排隊", "blue"), "loop": ("還有可以修的課", "gray"),
               "pop": ("修掉一門", "orange"), "relax": ("後續課少一門先修", "blue"), "push": ("先修課修完，排隊", "green"), "done": ("完成", "dark")},
              row2_label="入度（還沒修完的先修課數）")
    from collections import deque
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in pre:
        graph[b].append(a)
        indeg[a] += 1
    done = []
    t.step("build", "依先修關係建圖（b → a），並算出每門課的入度。", "建圖", "進行中", [], {}, [str(x) for x in indeg], "圖：" + "，".join(f"{u}→{graph[u]}" for u in range(n) if graph[u]))
    q = deque(i for i in range(n) if indeg[i] == 0)
    t.step("init", f"入度為 0 的課可以馬上修：{list(q)}，先放進佇列。", "初始", "進行中", [], {i: "a" for i in q}, [str(x) for x in indeg], f"佇列 = {list(q)}　修課順序 = {done}")
    while q:
        t.step("loop", f"佇列裡還有 {len(q)} 門課。", f"已修 {len(done)} 門", "進行中", [], {i: "b" for i in done} | {i: "a" for i in q}, [str(x) for x in indeg], f"佇列 = {list(q)}　修課順序 = {done}")
        u = q.popleft()
        done.append(u)
        t.step("pop", f"修第 {u} 門課。順序 = {done}。", f"已修 {len(done)} 門", "進行中", [(u, "u", "top")], {i: "b" for i in done} | {u: "hot"}, [str(x) for x in indeg], f"佇列 = {list(q)}　修課順序 = {done}")
        for v in graph[u]:
            indeg[v] -= 1
            t.step("relax", f"依賴 {u} 的第 {v} 門課：入度減 1，變成 {indeg[v]}。", f"已修 {len(done)} 門", "進行中", [(u, "u", "top"), (v, "v", "bottom")], {i: "b" for i in done} | {v: "hot"}, [str(x) for x in indeg], f"佇列 = {list(q)}　修課順序 = {done}")
            if indeg[v] == 0:
                q.append(v)
                t.step("push", f"第 {v} 門課的先修課都修完了，排進佇列。", f"已修 {len(done)} 門", "進行中", [(v, "v", "bottom")], {i: "b" for i in done} | {v: "hot"}, [str(x) for x in indeg], f"佇列 = {list(q)}　修課順序 = {done}")
    res = done if len(done) == n else []
    t.step("done", f"修了 {len(done)} 門 = 總共 {n} 門，沒有環。順序：{res}。", "結束", f"答案 = {res}", [], {i: "b" for i in done}, [str(x) for x in indeg], f"修課順序 = {done}")
    return t.finish(res)


# ---------------------------------------------------------------- 最短路徑
def dijkstra_trace():
    n = 5
    edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5), (3, 4, 3)]
    t = Trace("dijkstra", "LC 743 · 網路延遲時間（Dijkstra）", f"5 個點（0 到 4），有向邊 (起點, 終點, 權重)：{edges}。從 0 出發，到每個點的最短距離？", list(range(n)),
              "格子是每個點；下面一列是目前已知的最短距離（∞ 是還沒到過）。粗框是剛取出的點，藍色是已經確定的點。",
              {"loop": ("堆積裡還有候選", "gray"), "pop": ("取出離起點最近的", "orange"), "stale": ("舊紀錄，略過", "red"),
               "relax": ("試著鬆弛鄰居", "blue"), "push": ("更近了，放進堆積", "green"), "done": ("完成", "dark")},
              row2_label="目前已知的最短距離 dist")
    import heapq as hq
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
    INF = float("inf")
    dist = [INF] * n
    dist[0] = 0
    heap = [(0, 0)]
    fixed = set()

    def r2():
        return ["∞" if d == INF else str(d) for d in dist]

    def aux():
        return "堆積 = [" + ", ".join(f"({d},{u})" for d, u in sorted(heap)) + "]　（距離, 點）"

    def cls(u=None, extra=None):
        c = {x: "a" for x in fixed}
        if u is not None:
            c[u] = "hot"
        c.update(extra or {})
        return c

    while heap:
        t.step("loop", f"堆積裡還有 {len(heap)} 筆候選。", f"堆積 {len(heap)} 筆", "進行中", [], cls(), r2(), aux())
        d, u = hq.heappop(heap)
        t.step("pop", f"取出最近的 ({d}, 點 {u})。", f"取出點 {u}", "進行中", [(u, "u", "top")], cls(u), r2(), aux())
        if d > dist[u]:
            t.step("stale", f"距離 {d} > 目前已知 dist[{u}] = {dist[u]}：這是舊紀錄，略過。", f"取出點 {u}", "進行中", [(u, "u", "top")], cls(u, {u: "x"}), r2(), aux())
            continue
        fixed.add(u)
        for v, w in graph[u]:
            better = d + w < dist[v]
            t.step("relax", f"經過 {u} 到 {v}：{d} + {w} = {d + w}，{'比 dist[' + str(v) + '] = ' + ('∞' if dist[v] == INF else str(dist[v])) + ' 更近' if better else '沒有比 dist[' + str(v) + '] = ' + str(dist[v]) + ' 更近'}。", f"取出點 {u}", "進行中", [(u, "u", "top"), (v, "v", "bottom")], cls(u, {v: "hot"}), r2(), aux())
            if better:
                dist[v] = d + w
                hq.heappush(heap, (dist[v], v))
                t.step("push", f"dist[{v}] = {dist[v]}，把 ({dist[v]}, {v}) 放進堆積。", f"取出點 {u}", "進行中", [(u, "u", "top"), (v, "v", "bottom")], cls(u, {v: "hot"}), r2(), aux())
    res = [None if d == INF else d for d in dist]
    t.step("done", f"堆積空了。最短距離 = {r2()}。", "結束", f"答案 = {res}", [], {x: "b" for x in range(n)}, r2(), aux())
    return t.finish(res)


def bellman_ford():
    n = 4
    flights = [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]]
    src, dst, k = 0, 3, 1
    t = Trace("bellman-ford", "LC 787 · K 站中轉內最便宜的航班", f"4 個城市，航班 [起點, 終點, 價格]：{flights}。最多 {k} 個中轉站（最多搭 {k + 1} 班），從 0 到 3 最便宜多少？", list(range(n)),
              "格子是城市；下面一列是「這一輪結束時」到每個城市的最小花費。粗框是這一步正在看的航班的兩端。",
              {"round": ("開始新的一輪", "gray"), "copy": ("複製上一輪的結果", "blue"), "relax": ("每條航班試一次", "orange"),
               "commit": ("這一輪結束", "green"), "done": ("完成", "dark")},
              row2_label="目前的最小花費")
    INF = float("inf")
    dist = [INF] * n
    dist[src] = 0

    def show(d):
        return ["∞" if x == INF else str(x) for x in d]

    for rd in range(1, k + 2):
        t.step("round", f"第 {rd} 輪：這一輪最多多搭一班（累計最多 {rd} 班）。", f"第 {rd} 輪", "進行中", [], {i: "a" for i in range(n) if dist[i] < INF}, show(dist), f"上一輪的結果 dist = {show(dist)}")
        nxt = dist[:]
        t.step("copy", "複製一份 nxt：這一輪只能用「上一輪」的 dist 來更新，不能連續搭兩班。", f"第 {rd} 輪", "進行中", [], {i: "a" for i in range(n) if dist[i] < INF}, show(nxt), f"上一輪的結果 dist = {show(dist)}")
        for u, v, w in flights:
            better = dist[u] + w < nxt[v]
            if better:
                nxt[v] = dist[u] + w
            msg = f"航班 {u}→{v}（{w}）：dist[{u}] + {w} = {'∞' if dist[u] == INF else dist[u] + w}，" + (f"更便宜，nxt[{v}] = {nxt[v]}。" if better else "沒有更便宜。")
            t.step("relax", msg, f"第 {rd} 輪", "進行中", [(u, "u", "top"), (v, "v", "bottom")], {i: "a" for i in range(n) if nxt[i] < INF} | {v: "hot"}, show(nxt), f"上一輪的結果 dist = {show(dist)}")
        dist = nxt
        t.step("commit", f"第 {rd} 輪結束：dist = {show(dist)}。", f"第 {rd} 輪", "進行中", [], {i: "b" for i in range(n) if dist[i] < INF}, show(dist), f"dist = {show(dist)}")
    ans = -1 if dist[dst] == INF else dist[dst]
    t.step("done", f"搭乘不超過 {k + 1} 班，到 {dst} 最便宜是 {ans}。", "結束", f"答案 = {ans}", [(dst, "dst", "top")], {dst: "b"}, show(dist), f"dist = {show(dist)}")
    return t.finish(ans)


def floyd_trace():
    n = 4
    edges = [(0, 1, 3), (1, 2, 1), (2, 3, 2), (0, 3, 10)]
    INF = float("inf")
    t = Trace("floyd", "多源最短路徑（Floyd）", f"4 個點，有向邊 (起點, 終點, 權重)：{edges}。求所有點對之間的最短距離。", ["∞"] * 16,
              "格子是 4×4 的距離表，每 4 格一列（由左到右依序是 d[i][0] 到 d[i][3]）；下面一列標示是哪一對。藍色是已經有路的點對，綠色是這一輪剛縮短的。",
              {"init": ("放入直接相連的邊", "gray"), "loop": ("多允許一個中轉站", "orange"), "relax": ("經過中轉站縮短距離", "green"), "done": ("完成", "dark")},
              row2_label="這一格是哪一對 (i→j)")
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    names = [f"{i}→{j}" for i in range(n) for j in range(n)]

    def flat():
        return ["∞" if x == INF else str(x) for r in d for x in r]

    def known(extra=None):
        c = {i * n + j: "a" for i in range(n) for j in range(n) if d[i][j] < INF}
        c.update(extra or {})
        return c

    t.step("init", "自己到自己是 0，直接相連的邊放入權重，其他都是 ∞。", "初始", "進行中", [], known(), names, cells=flat())
    for k in range(n):
        t.step("loop", f"允許經過點 {k} 當中轉站（可以用的中轉站：0 到 {k}）。", f"k = {k}", "進行中", [], known(), names, cells=flat())
        changed = {}
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
                    changed[i * n + j] = "b"
        if changed:
            lst = "、".join(f"{names[x]} = {flat()[x]}" for x in sorted(changed))
            note = f"經過 {k} 轉一下，變近的點對：{lst}。"
        else:
            note = f"經過 {k} 轉一下，沒有任何點對變近。"
        t.step("relax", note, f"k = {k}", "進行中", [], known(changed), names, cells=flat())
    res = [[None if x == INF else x for x in r] for r in d]
    t.step("done", "每個點都試過當中轉站，距離表完成。", "結束", "答案 = 距離表", [], known(), names, cells=flat())
    return t.finish(res)


# ---------------------------------------------------------------- 位元運算與數論
def bit_basic():
    n0 = 44
    t = Trace("bit-basic", "LC 191 · 位元 1 的個數", f"n = {n0}（二進位 {n0:b}），數它有幾個 1。每次用 n & (n − 1) 清掉最右邊的 1。", [0] * 8,
              "格子是 n 的 8 個位元（左邊是高位）。藍色是目前還是 1 的位元，紅色是這一步剛被清掉的位元。",
              {"loop": ("n 還不是 0", "gray"), "drop": ("清掉最右邊的 1", "red"), "done": ("完成", "dark")})
    n, count = n0, 0

    def bits(x):
        return [int(c) for c in f"{x:08b}"]

    def cls(x):
        return {i: "a" for i, v in enumerate(bits(x)) if v}

    while n:
        t.step("loop", f"n = {n}（{n:08b}），還有 1，繼續。", f"count = {count}", "進行中", [], cls(n), cells=bits(n), aux=f"n = {n:08b}　count = {count}")
        new = n & (n - 1)
        gone = [i for i in range(8) if bits(n)[i] and not bits(new)[i]]
        count += 1
        t.step("drop", f"n − 1 = {n - 1:08b}，n & (n − 1) = {new:08b}：最右邊的 1 被清掉了。count = {count}。", f"count = {count}", "進行中", [], {**cls(new), **{g: "x" for g in gone}}, cells=bits(new), aux=f"n = {n:08b}　n − 1 = {n - 1:08b}　結果 = {new:08b}")
        n = new
    t.step("done", f"n = 0，所有的 1 都清掉了。共 {count} 個。", "結束", f"答案 = {count}", [], {}, cells=bits(0), aux=f"count = {count}")
    return t.finish(count)


def bit_xor():
    nums = [4, 1, 2, 1, 2]
    t = Trace("bit-xor", "LC 136 · 只出現一次的數字", f"陣列 {nums}，只有一個數出現一次，其他都出現兩次，找出它。", nums,
              "第二列是目前的異或結果。粗框是正在處理的數，藍色是已經處理過的數。",
              {"loop": ("看下一個數", "gray"), "xor": ("異或進去", "orange"), "done": ("完成", "dark")},
              row2_label="目前的異或結果 res")
    res = 0
    r2 = [""] * len(nums)
    for i, x in enumerate(nums):
        c = {j: "a" for j in range(i)}
        c[i] = "hot"
        t.step("loop", f"看 {x}（二進位 {x:03b}）。", f"res = {res}", "進行中", [(i, "i", "top")], c, list(r2), f"res = {res:03b}")
        old = res
        res ^= x
        r2[i] = str(res)
        t.step("xor", f"{old:03b} ^ {x:03b} = {res:03b}（{res}）。", f"res = {res}", "進行中", [(i, "i", "top")], c, list(r2), f"res = {res:03b}")
    t.step("done", f"成對的數都抵消了，剩下 {res}。", "結束", f"答案 = {res}", [], {i: "a" for i in range(len(nums))}, list(r2), f"res = {res:03b}")
    return t.finish(res)


def math_gcd():
    a, b = 252, 105
    t = Trace("math-gcd", "輾轉相除法（最大公因數）", f"求 gcd({a}, {b})。", [a, b],
              "兩個格子是目前的 a 與 b。粗框是這一步算出的新值。",
              {"loop": ("b 還不是 0", "gray"), "step": ("(a, b) → (b, a % b)", "orange"), "done": ("完成", "dark")})
    x, y = a, b
    while y:
        t.step("loop", f"b = {y} ≠ 0，繼續。", f"a = {x}，b = {y}", "進行中", [(0, "a", "top"), (1, "b", "top")], {}, cells=[x, y], aux=f"gcd({x}, {y})")
        nx, ny = y, x % y
        t.step("step", f"{x} % {y} = {ny}，所以 (a, b) 變成 ({nx}, {ny})：gcd({x}, {y}) = gcd({nx}, {ny})。", f"a = {nx}，b = {ny}", "進行中", [(0, "a", "top"), (1, "b", "top")], {0: "hot", 1: "hot"}, cells=[nx, ny], aux=f"gcd({nx}, {ny})")
        x, y = nx, ny
    t.step("done", f"b = 0，答案就是 a = {x}。", "結束", f"答案 = {x}", [(0, "a", "top")], {0: "b"}, cells=[x, y], aux=f"gcd = {x}")
    return t.finish(x)


def math_sieve():
    n = 30
    t = Trace("math-sieve", "LC 204 · 計數質數（埃氏篩）", f"小於 {n} 的質數有幾個？格子是 2 到 {n - 1}。", list(range(2, n)),
              "藍色是質數（還沒被劃掉），紅色是被劃掉的合數，粗框是目前的 p。",
              {"loop": ("看下一個 p", "gray"), "check": ("p 是質數嗎？", "orange"), "mark": ("劃掉 p 的倍數", "red"), "done": ("完成", "dark")})
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False

    def cls(p=None):
        c = {i - 2: ("a" if is_prime[i] else "x") for i in range(2, n)}
        if p is not None:
            c[p - 2] = "hot"
        return c

    p = 2
    while p * p < n:
        t.step("loop", f"p = {p}，p × p = {p * p} < {n}，繼續。", f"p = {p}", "進行中", [(p - 2, "p", "top")], cls(p))
        if is_prime[p]:
            t.step("check", f"{p} 還沒被劃掉，所以是質數。", f"p = {p}", "進行中", [(p - 2, "p", "top")], cls(p))
            struck = list(range(p * p, n, p))
            for m in struck:
                is_prime[m] = False
            t.step("mark", f"從 {p}² = {p * p} 開始，劃掉 {p} 的倍數：{struck}。", f"p = {p}", "進行中", [(p - 2, "p", "top")], cls(p))
        else:
            t.step("check", f"{p} 已經被劃掉了，是合數，不用處理。", f"p = {p}", "進行中", [(p - 2, "p", "top")], cls(p))
        p += 1
    ans = sum(is_prime)
    t.step("done", f"剩下沒被劃掉的就是質數：{[i for i in range(n) if is_prime[i]]}，共 {ans} 個。", "結束", f"答案 = {ans}", [], cls())
    return t.finish(ans)


# ---------------------------------------------------------------- 字串基礎
def str_kmp():
    text, pat = "abcabcabd", "abcabd"
    n = len(text)
    pi = [0] * len(pat)
    k = 0
    for i in range(1, len(pat)):
        while k and pat[i] != pat[k]:
            k = pi[k - 1]
        if pat[i] == pat[k]:
            k += 1
        pi[i] = k
    t = Trace("str-kmp", "LC 28 · 找出字串中第一個匹配項（KMP）", f"在 \"{text}\" 裡找 \"{pat}\"。pattern 的失配表 pi = {pi}。", list(text),
              "格子是 text。藍色是目前已經配對成功的字，粗框是正在比對的字。注意 i 一直往右走，不會回頭。",
              {"loop": ("看下一個字", "gray"), "fallback": ("失配：退回 pi[k − 1]", "red"), "match": ("配對成功一個字", "green"), "done": ("找到了", "dark")})
    k = 0
    found = -1
    for i, ch in enumerate(text):
        def cl(extra=None):
            c = {j: "a" for j in range(i - k, i)}
            c[i] = "hot"
            c.update(extra or {})
            return c
        t.step("loop", f"i = {i}，text[{i}] = \"{ch}\"，目前已配對 k = {k} 個字。", f"k = {k}", "進行中", [(i, "i", "top")], cl(), aux=f"pattern = \"{pat}\"　pi = {pi}　已配對 k = {k}")
        while k and ch != pat[k]:
            old = k
            k = pi[k - 1]
            t.step("fallback", f"\"{ch}\" ≠ pattern[{old}] = \"{pat[old]}\"：失配。k 退回 pi[{old - 1}] = {k}，不用從頭比。", f"k = {k}", "進行中", [(i, "i", "top")], cl({i: "x"}), aux=f"pattern = \"{pat}\"　pi = {pi}　已配對 k = {k}")
        if ch == pat[k]:
            k += 1
            t.step("match", f"\"{ch}\" = pattern[{k - 1}]：配對成功，k = {k}。", f"k = {k}", "進行中", [(i, "i", "top")], {**{j: "a" for j in range(i - k + 1, i + 1)}}, aux=f"pattern = \"{pat}\"　pi = {pi}　已配對 k = {k}")
        if k == len(pat):
            found = i - k + 1
            t.step("done", f"配對長度 k = {k} = pattern 長度，匹配的起點是 {found}。", "結束", f"答案 = {found}", [(found, "start", "top")], {j: "b" for j in range(found, found + k)}, aux=f"pattern = \"{pat}\"")
            break
    return t.finish(found)


def str_palindrome():
    s = "babad"
    n = len(s)
    t = Trace("str-palindrome", "LC 5 · 最長回文子字串（中心擴展）", f"字串 \"{s}\"，找最長的回文子字串。每個中心往兩邊長。", list(s),
              "藍色是目前這個中心長出來的回文範圍，粗框是正在比較的左右兩端，綠色是目前最長的回文。",
              {"loop": ("換下一個中心", "gray"), "expand": ("兩邊一樣，往外長", "orange"), "record": ("更新最長", "green"), "done": ("完成", "dark")})
    bl, br = 0, 0
    for center in range(2 * n - 1):
        l, r = center // 2, center // 2 + center % 2
        kind = "字與字之間" if center % 2 else f"第 {center // 2} 個字"
        t.step("loop", f"中心 {center}（{kind}）：從 l = {l}，r = {r} 開始。", f"最長 \"{s[bl:br + 1]}\"", "進行中", [(l, "l", "top"), (r, "r", "bottom")] if r < n else [(l, "l", "top")], {j: "b" for j in range(bl, br + 1)} | {l: "hot"})
        while l >= 0 and r < n and s[l] == s[r]:
            t.step("expand", f"s[{l}] = s[{r}] = \"{s[l]}\"：一樣，往外長。", f"最長 \"{s[bl:br + 1]}\"", "進行中", [(l, "l", "top"), (r, "r", "bottom")], {j: "b" for j in range(bl, br + 1)} | {j: "a" for j in range(l, r + 1)}, aux=f"目前回文 = \"{s[l:r + 1]}\"")
            l -= 1
            r += 1
        if r - l - 1 > br - bl + 1:
            bl, br = l + 1, r - 1
            t.step("record", f"這個中心長出長度 {r - l - 1} 的回文 \"{s[bl:br + 1]}\"，比之前長，更新。", f"最長 \"{s[bl:br + 1]}\"", "進行中", [], {j: "b" for j in range(bl, br + 1)})
    ans = s[bl:br + 1]
    t.step("done", f"所有中心都試過，答案是 \"{ans}\"。", "結束", f"答案 = {ans}", [], {j: "b" for j in range(bl, br + 1)})
    return t.finish(ans)


def str_hash():
    s, k = "abcabcab", 3
    n = len(s)
    t = Trace("str-hash", "LC 187 · 重複的 DNA 序列（改成長度 3）", f"字串 \"{s}\"，找長度為 {k} 且出現超過一次的子字串。", list(s),
              "藍色框是目前的視窗，綠色是已經確認重複的位置。下方會顯示集合 seen。",
              {"loop": ("視窗右移一格", "gray"), "check": ("以前看過嗎？", "orange"), "repeat": ("看過：記為重複", "green"),
               "record": ("沒看過：記起來", "blue"), "done": ("完成", "dark")})
    seen, res = set(), []
    for i in range(n - k + 1):
        sub = s[i:i + k]
        win = {j: "a" for j in range(i, i + k)}
        aux = f"seen = {sorted(seen)}　重複 = {res}"
        t.step("loop", f"視窗 [{i}, {i + k - 1}]：\"{sub}\"。", f"重複 {len(res)} 個", "進行中", [(i, "i", "top")], win, aux=aux)
        if sub in seen:
            t.step("check", f"\"{sub}\" 已經在 seen 裡了。", f"重複 {len(res)} 個", "進行中", [(i, "i", "top")], win, aux=aux)
            if sub not in res:
                res.append(sub)
            t.step("repeat", f"\"{sub}\" 是重複的子字串。重複 = {res}。", f"重複 {len(res)} 個", "進行中", [(i, "i", "top")], {j: "b" for j in range(i, i + k)}, aux=f"seen = {sorted(seen)}　重複 = {res}")
        else:
            t.step("check", f"\"{sub}\" 沒看過。", f"重複 {len(res)} 個", "進行中", [(i, "i", "top")], win, aux=aux)
            seen.add(sub)
            t.step("record", f"把 \"{sub}\" 放進 seen。", f"重複 {len(res)} 個", "進行中", [(i, "i", "top")], win, aux=f"seen = {sorted(seen)}　重複 = {res}")
    t.step("done", f"走完了，重複的子字串：{res}。", "結束", f"答案 = {res}", [], {}, aux=f"重複 = {res}")
    return t.finish(res)


def str_trie():
    existing = ["app", "apt"]
    word = "apple"

    def build(ws):
        root = {}
        for w in ws:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["#"] = True
        return root

    def count(node):
        return sum(1 + count(v) for k, v in node.items() if k != "#")

    root = build(existing)
    t = Trace("str-trie", "LC 208 · 前綴樹（插入 apple）", f"前綴樹裡已經有 {existing}，現在插入 \"{word}\"，看哪些字母已經有路、哪些要新建節點。", list(word),
              "格子是正在插入的單詞。藍色是沿著已有的路走過的字母，綠色是新建節點的字母。",
              {"walk": ("沿著已有的路走", "blue"), "create": ("沒有這條路，新建節點", "green"), "end": ("標記單詞結尾", "orange"), "done": ("搜尋 apple", "dark")})
    node = root
    cls = {}
    for i, ch in enumerate(word):
        nodes = count(root)
        if ch in node:
            t.step("walk", f"\"{ch}\" 已經有路了（因為之前插入的單詞也經過這裡），直接往下走。", f"節點數 {nodes}", "進行中", [(i, "i", "top")], {**cls, i: "hot"}, aux=f"前綴樹節點數 = {nodes}")
            node = node[ch]
            cls[i] = "a"
        else:
            node[ch] = {}
            node = node[ch]
            cls[i] = "b"
            t.step("create", f"\"{ch}\" 還沒有路：新建一個節點。", f"節點數 {count(root)}", "進行中", [(i, "i", "top")], dict(cls), aux=f"前綴樹節點數 = {count(root)}")
    node["#"] = True
    t.step("end", "整個單詞走完：在最後的節點標記「有單詞在這裡結束」。", f"節點數 {count(root)}", "進行中", [], dict(cls), aux=f"前綴樹節點數 = {count(root)}")
    t.step("done", "搜尋 \"apple\"：每個字母都走得到，而且最後的節點有結尾標記，回傳 True。", "結束", "答案 = True", [], dict(cls), aux=f"前綴樹節點數 = {count(root)}")
    return t.finish(True)


# ---------------------------------------------------------------- 鏈結串列與二元樹
def list_pointer():
    vals = [1, 2, 3, 4, 5]
    n = len(vals)
    t = Trace("list-pointer", "LC 206 · 反轉鏈結串列", f"鏈結串列 {' → '.join(map(str, vals))}。每個節點把箭頭轉向，指回前一個。", vals,
              "藍色是已經轉向的節點，粗框是目前的 cur。下方文字是目前的鏈結串列結構。",
              {"loop": ("cur 還有節點", "gray"), "save": ("先記住下一個 nxt", "blue"), "flip": ("箭頭轉向", "red"),
               "advance": ("prev、cur 各前進一步", "orange"), "done": ("完成", "dark")})

    def aux(p, c):
        done = " → ".join(str(vals[i]) for i in range(p - 1, -1, -1)) if p else ""
        rest = " → ".join(str(vals[i]) for i in range(c, n))
        return f"已反轉（prev 開頭）：{done + ' → ' if done else ''}None　　還沒處理（cur 開頭）：{rest if rest else 'None'}"

    prev = -1
    for cur in range(n):
        done = {i: "b" for i in range(cur)}
        marks = lambda extra=None: ([(prev, "prev", "bottom")] if prev >= 0 else []) + [(cur, "cur", "top")] + (extra or [])
        t.step("loop", f"cur 指向 {vals[cur]}，還有節點，繼續。", f"prev = {vals[prev] if prev >= 0 else 'None'}", "進行中", marks(), {**done, cur: "hot"}, aux=aux(cur, cur))
        nx = cur + 1
        t.step("save", f"先記住下一個節點：nxt = {vals[nx] if nx < n else 'None'}。", f"nxt = {vals[nx] if nx < n else 'None'}", "進行中", marks(), {**done, cur: "hot"}, aux=aux(cur, cur))
        t.step("flip", f"{vals[cur]} 的箭頭轉向，改指回 {vals[prev] if prev >= 0 else 'None'}。", "箭頭轉向", "進行中", marks(), {**done, cur: "x"}, aux=aux(cur + 1, cur + 1))
        prev = cur
        t.step("advance", f"prev 前進到 {vals[prev]}，cur 前進到 {vals[nx] if nx < n else 'None'}。", f"prev = {vals[prev]}", "進行中", [(prev, "prev", "bottom")] + ([(nx, "cur", "top")] if nx < n else []), {**{i: "b" for i in range(cur + 1)}, **({nx: "hot"} if nx < n else {})}, aux=aux(cur + 1, cur + 1))
    res = vals[::-1]
    t.step("done", f"cur 是 None，prev 就是新的頭：{' → '.join(map(str, res))}。", "結束", f"答案 = {res}", [(n - 1, "head", "top")], {i: "b" for i in range(n)}, aux=f"新的鏈結串列：{' → '.join(map(str, res))} → None")
    return t.finish(res)


TREE = [3, 9, 20, None, None, 15, 7]


def _tree_cells():
    return ["∅" if v is None else str(v) for v in TREE]


def tree_dfs():
    n = len(TREE)
    t = Trace("tree-dfs", "LC 104 · 二元樹的最大深度", "樹用「層序」排成一排（第 i 格的左右孩子在 2i + 1、2i + 2；∅ 表示沒有節點）：3 在根，9 與 20 是它的孩子，20 的孩子是 15 與 7。", _tree_cells(),
              "粗框是目前正在處理的節點，藍色是已經算出深度的節點；下面一列是每個節點算出的深度。",
              {"base": ("空樹：深度 0", "gray"), "left": ("問左子樹", "blue"), "right": ("問右子樹", "orange"), "combine": ("合併：max + 1", "green")},
              row2_label="這個節點的子樹深度")
    depth = [""] * n
    done = set()

    def real(i):
        return i < n and TREE[i] is not None

    def cls(cur=None):
        c = {i: "b" for i in done}
        if cur is not None:
            c[cur] = "hot"
        return c

    def go(i, parent=None):
        if not real(i):
            t.step("base", "這裡沒有節點（空樹）：深度是 0，直接回傳。", "回傳 0", "進行中", [(parent, "p", "top")] if parent is not None else [], cls(parent), list(depth))
            return 0
        t.step("left", f"在節點 {TREE[i]}：先問左子樹。", f"目前在 {TREE[i]}", "進行中", [(i, "node", "top")], cls(i), list(depth))
        l = go(2 * i + 1, i)
        t.step("right", f"左子樹的深度是 {l}。再問右子樹。", f"左 = {l}", "進行中", [(i, "node", "top")], cls(i), list(depth))
        r = go(2 * i + 2, i)
        d = max(l, r) + 1
        depth[i] = str(d)
        done.add(i)
        t.step("combine", f"節點 {TREE[i]}：左 = {l}，右 = {r}，max({l}, {r}) + 1 = {d}。", f"深度 = {d}", "進行中", [(i, "node", "top")], cls(i), list(depth))
        return d

    ans = go(0)
    t.d["steps"][-1]["answer"] = f"答案 = {ans}"
    return t.finish(ans)


def tree_bfs():
    n = len(TREE)
    t = Trace("tree-bfs", "LC 102 · 二元樹的層序走訪", "同一棵樹（層序排成一排，∅ 表示沒有節點）。用佇列一層一層走，每一輪剛好處理完一整層。", _tree_cells(),
              "粗框是目前取出的節點，藍色是已經處理過的節點；下面一列是它所在的層。",
              {"loop": ("佇列還有節點", "gray"), "level": ("這一輪處理一整層", "blue"), "visit": ("取出一個節點", "orange"), "push": ("子節點放進佇列", "green"), "done": ("完成", "dark")},
              row2_label="所在的層（從 0 開始）")
    from collections import deque
    q = deque([0])
    row = [""] * n
    seen = set()
    res = []
    lv = 0

    def qs():
        return "queue = [" + ", ".join(str(TREE[i]) for i in q) + "]"

    while q:
        size = len(q)
        t.step("loop", f"佇列還有 {size} 個節點。", f"第 {lv} 層", "進行中", [], {i: "b" for i in seen}, list(row), qs())
        t.step("level", f"現在佇列裡有 {size} 個節點，剛好就是第 {lv} 層：這一輪把它們全部處理完。", f"第 {lv} 層", "進行中", [], {i: "b" for i in seen}, list(row), qs())
        level = []
        for _ in range(size):
            i = q.popleft()
            level.append(TREE[i])
            row[i] = str(lv)
            seen.add(i)
            t.step("visit", f"取出 {TREE[i]}，放進第 {lv} 層的結果：{level}。", f"第 {lv} 層", "進行中", [(i, "node", "top")], {**{k: "b" for k in seen}, i: "hot"}, list(row), qs())
            kids = [c for c in (2 * i + 1, 2 * i + 2) if c < n and TREE[c] is not None]
            for c in kids:
                q.append(c)
            if kids:
                t.step("push", f"{TREE[i]} 的子節點 {[TREE[c] for c in kids]} 放進佇列（屬於下一層）。", f"第 {lv} 層", "進行中", [(i, "node", "top")] + [(c, "kid", "bottom") for c in kids], {k: "b" for k in seen}, list(row), qs())
        res.append(level)
        lv += 1
    t.step("done", f"佇列空了。每一層的結果：{res}。", "結束", f"答案 = {res}", [], {i: "b" for i in seen}, list(row), "queue = []")
    return t.finish(res)


# ---------------------------------------------------------------- 回溯
GENERATORS = {
    "opposite-sum": opposite_sum,
    "opposite-shrink": opposite_shrink,
    "same-direction": same_direction,
    "next-greater": next_greater,
    "rectangle": rectangle,
    "lexicographic": lexicographic,
    "monotone-queue": monotone_queue,
    "prefix-range": prefix_range,
    "prefix-hash": prefix_hash,
    "difference-array": difference_array,
    "top-k": top_k,
    "greedy-heap": greedy_heap,
    "sweep-heap": sweep_heap,
    "uf-count": uf_count,
    "uf-group": uf_group,
    "uf-size": uf_size,
    "dp-linear": dp_linear,
    "knapsack": knapsack,
    "seq-dp": seq_dp,
    "sort-match": sort_match,
    "greedy-interval": greedy_interval,
    "greedy-reach": greedy_reach,
    "bt-subset": bt_subset,
    "bt-permutation": bt_permutation,
    "bt-constraint": bt_constraint,
    "grid-dfs": grid_dfs,
    "bfs-shortest": bfs_shortest,
    "topo-sort": topo_sort,
    "dijkstra": dijkstra_trace,
    "bellman-ford": bellman_ford,
    "floyd": floyd_trace,
    "bit-basic": bit_basic,
    "bit-xor": bit_xor,
    "math-gcd": math_gcd,
    "math-sieve": math_sieve,
    "str-kmp": str_kmp,
    "str-palindrome": str_palindrome,
    "str-hash": str_hash,
    "str-trie": str_trie,
    "list-pointer": list_pointer,
    "tree-dfs": tree_dfs,
    "tree-bfs": tree_bfs,
}


def render(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def main():
    check = "--check" in sys.argv
    bad = []
    OUT.mkdir(parents=True, exist_ok=True)
    for id, gen in GENERATORS.items():
        text = render(gen())
        path = OUT / f"{id}.json"
        if check:
            if not path.exists() or path.read_text(encoding="utf8") != text:
                bad.append(id)
        else:
            path.write_text(text, encoding="utf8")
    if check:
        if bad:
            print("軌跡檔與產生結果不一致，請執行 python3 scripts/generate/gen_traces.py：", ", ".join(bad))
            sys.exit(1)
        print(f"✓ {len(GENERATORS)} 個軌跡檔都是最新的")
    else:
        print(f"已產生 {len(GENERATORS)} 個軌跡檔 → {OUT}")


if __name__ == "__main__":
    main()
