def hrrn(tasks):
    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])
    remaining = tasks_sorted.copy()
    time = 0
    gantt = []
    tat = []
    wt = []
    total_time = 0

    while remaining:
        available = [t for t in remaining if t["arrival"] <= time]
        if not available:
            time = remaining[0]["arrival"]
            available = [t for t in remaining if t["arrival"] <= time]

        # 计算响应比 = (等待 + 服务时间)/服务时间
        hrr = [(t, (time - t["arrival"] + t["burst"]) / t["burst"]) for t in available]
        current, _ = max(hrr, key=lambda x: x[1])

        start = time
        finish = time + current["burst"]
        gantt.append({"pid": current["id"], "start": start, "finish": finish})
        tat.append(finish - current["arrival"])
        wt.append(start - current["arrival"])
        time = finish
        total_time = finish
        remaining.remove(current)

    cpu_util = sum([t["burst"] for t in tasks_sorted]) / total_time

    return {"gantt": gantt, "tat": tat, "wt": wt, "cpu_util": cpu_util}
