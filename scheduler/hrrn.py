def hrrn(tasks):
    """
    HRRN 调度（高响应比优先）
    输出结构与其他算法完全统一
    """

    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])
    remaining = tasks_sorted.copy()
    time = 0
    gantt = []
    per_task = []

    finished_set = set()
    total_burst = sum(t["burst"] for t in tasks_sorted)

    first_response = {}  # 响应时间

    while len(finished_set) < len(tasks_sorted):

        # 可调度任务
        available = [t for t in remaining if t["arrival"] <= time and t["id"] not in finished_set]
        if not available:
            # 如果没有到达的任务，推进时间到下一个到达
            time = min([t["arrival"] for t in remaining if t["id"] not in finished_set])
            available = [t for t in remaining if t["arrival"] <= time and t["id"] not in finished_set]

        # 计算响应比 = (等待 + 服务时间) / 服务时间
        hrr_values = [(t, (time - t["arrival"] + t["burst"]) / t["burst"]) for t in available]
        current, _ = max(hrr_values, key=lambda x: x[1])

        # 响应时间
        if current["id"] not in first_response:
            first_response[current["id"]] = time - current["arrival"]

        start = time
        finish = time + current["burst"]

        gantt.append({"pid": current["id"], "start": start, "finish": finish})

        tat = finish - current["arrival"]
        wt = start - current["arrival"]
        rt = first_response[current["id"]]

        per_task.append({
            "pid": current["id"],
            "arrival": current["arrival"],
            "burst": current["burst"],
            "start": start,
            "finish": finish,
            "tat": tat,
            "wt": wt,
            "rt": rt
        })

        time = finish
        finished_set.add(current["id"])

    total_time = time
    avg_tat = sum(x["tat"] for x in per_task) / len(per_task)
    avg_wt = sum(x["wt"] for x in per_task) / len(per_task)
    avg_rt = sum(x["rt"] for x in per_task) / len(per_task)

    cpu_util = total_burst / total_time
    throughput = len(tasks_sorted) / total_time

    return {
        "algorithm": "HRRN",
        "gantt": gantt,
        "per_task": per_task,
        "averages": {
            "avg_tat": avg_tat,
            "avg_wt": avg_wt,
            "avg_rt": avg_rt
        },
        "cpu_util": cpu_util,
        "throughput": throughput
    }
