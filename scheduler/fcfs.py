def fcfs(tasks):
    """
    输入: tasks = [{"id": str, "arrival": int, "burst": int}, ...]
    输出: 完整调度指标
    """

    # 按到达时间排序
    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])

    time = 0
    gantt = []
    per_task = []  # 保存每个任务的详细指标

    total_burst = sum(t["burst"] for t in tasks_sorted)

    for t in tasks_sorted:
        pid = t["id"]
        arrival = t["arrival"]
        burst = t["burst"]

        # CPU idle 情况
        if time < arrival:
            time = arrival

        start = time
        finish = time + burst

        # 甘特图
        gantt.append({
            "pid": pid,
            "start": start,
            "finish": finish
        })

        # 指标计算
        tat = finish - arrival
        wt = start - arrival
        rt = wt  # FCFS 中响应时间 = 等待时间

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

    total_time = time

    # 平均值
    avg_tat = sum(x["tat"] for x in per_task) / len(per_task)
    avg_wt = sum(x["wt"] for x in per_task) / len(per_task)
    avg_rt = sum(x["rt"] for x in per_task) / len(per_task)

    cpu_util = total_burst / total_time
    throughput = len(tasks_sorted) / total_time

    return {
        "algorithm": "FCFS",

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
