"""概率图采样（用户方案，K-37 的可用工具）。

适用：概率分布不明确 / 无边界 / 只知道区间与相对大小的场合。

一维：在轴上均匀取点，落在哪个区间就是哪个结果；
  - 区间可重叠、可留空；
  - 空区 → 默认值（或 None）；
  - 交叠 → mode="small" 取总测度最小者（保稀有），mode="large" 取最大者（保主流）。

二维灰度（灵感来源）：把权重铺成像素序列，随机值沿线递减，落点为结果。

用法：
  python3 tools/probgraph.py --demo
"""
import argparse
import random


def sample_axis(intervals, mode="small", empty=None, rng=None, lo=None, hi=None):
    """intervals: [(name, lo, hi), ...]；返回 (name, x)。"""
    rng = rng or random.Random()
    if not intervals:
        return empty, None
    lo = min(i[1] for i in intervals) if lo is None else lo
    hi = max(i[2] for i in intervals) if hi is None else hi
    x = rng.uniform(lo, hi)
    hits = [i for i in intervals if i[1] <= x <= i[2]]
    if not hits:
        return empty, x
    if len(hits) == 1:
        return hits[0][0], x
    # 交叠：按总测度裁决；small 保稀有，large 保主流
    key = lambda i: i[2] - i[1]
    return (min if mode == "small" else max)(hits, key=key)[0], x


def sample_gray(grid, rng=None):
    """按灰度加权抽点；grid 为二维非负数值。返回 (row, col)。"""
    rng = rng or random.Random()
    flat = [(r, c, v) for r, row in enumerate(grid) for c, v in enumerate(row) if v > 0]
    total = sum(v for _, _, v in flat)
    if total <= 0:
        raise ValueError("灰度图总值为 0")
    r = rng.uniform(0, total)
    for row, col, v in flat:
        r -= v
        if r <= 0:
            return row, col
    return flat[-1][0], flat[-1][1]


def _demo():
    iv = [("A", 0, 1), ("B", 4, 6), ("C", 2, 10)]
    for mode in ("small", "large"):
        counts = {}
        for _ in range(20000):
            name, _x = sample_axis(iv, mode=mode, empty="空")
            counts[name] = counts.get(name, 0) + 1
        print(mode, {k: round(v / 20000, 3) for k, v in sorted(counts.items())})
    grid = [[0, 255], [255, 0]]
    pts = [sample_gray(grid) for _ in range(4000)]
    print("gray corners:", {p: pts.count(p) for p in set(pts)})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    if a.demo:
        _demo()
