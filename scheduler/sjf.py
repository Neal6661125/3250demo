def sjf(tasks):
    """
    输入: tasks = [{"id": str, "arrival": int, "burst": int}, ...]
    输出: 完整调度指标 (与 FCFS 完全统一格式)
    """

    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])
    remaining = tasks_sorted.copy()

    time = 0
    gantt = []
    per_task = []

    total_burst = sum(t["burst"] for t in tasks_sorted)

    while remaining:
        # 找到所有已到达但未完成的任务
        available = [t for t in remaining if t["arrival"] <= time]

        # 如果没有任务到达，时间跳到下一个任务的 arrival
        if not available:
            time = remaining[0]["arrival"]
            available = [t for t in remaining if t["arrival"] <= time]

        # 选择 burst 最短的任务
        current = min(available, key=lambda x: x["burst"])

        pid = current["id"]
        arrival = current["arrival"]
        burst = current["burst"]

        start = time
        finish = time + burst

        # 甘特图
        gantt.append({
            "pid": pid,
            "start": start,
            "finish": finish
        })

        tat = finish - arrival
        wt = start - arrival
        rt = wt  # 非抢占 SJF，响应时间 = 等待时间

        per_task.append({
            "pid": pid,
            "arrival": arrival,
            "burst": burst,
            "start": start,
            "finish": finish,
            "tat": tat,
            "wt": wt,
            "rt": rt
        })

        time = finish
        remaining.remove(current)

    total_time = time

    # 平均指标
    avg_tat = sum(x["tat"] for x in per_task) / len(per_task)
    avg_wt = sum(x["wt"] for x in per_task) / len(per_task)
    avg_rt = sum(x["rt"] for x in per_task) / len(per_task)

    cpu_util = total_burst / total_time
    throughput = len(tasks_sorted) / total_time

    return {
        "algorithm": "SJF (Non-preemptive)",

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
