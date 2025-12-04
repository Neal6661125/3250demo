def sjf(tasks):
    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])
    completed = []
    gantt = []
    time = 0
    total_time = 0
    tat = []
    wt = []
    remaining = tasks_sorted.copy()

    while remaining:
        # 筛选已经到达的任务
        available = [t for t in remaining if t["arrival"] <= time]
        if not available:
            time = remaining[0]["arrival"]
            available = [t for t in remaining if t["arrival"] <= time]

        # 选择 burst 最短
        current = min(available, key=lambda x: x["burst"])
        start = time
        finish = time + current["burst"]
        gantt.append({"pid": current["id"], "start": start, "finish": finish})
        tat.append(finish - current["arrival"])
        wt.append(start - current["arrival"])
        time = finish
        total_time = finish
        remaining.remove(current)
        completed.append(current)

    cpu_util = sum([t["burst"] for t in tasks_sorted]) / total_time

    return {"gantt": gantt, "tat": tat, "wt": wt, "cpu_util": cpu_util}
