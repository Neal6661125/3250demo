def fcfs(tasks):
    """
    输入: tasks = [{"id": str, "arrival": int, "burst": int}, ...]
    输出: 完整调度指标
    """

    # 【新增】去重逻辑：利用字典 ID 唯一性，防止传入重复数据
    unique_tasks = list({t['id']: t for t in tasks}.values())

    # 按到达时间排序
    tasks_sorted = sorted(unique_tasks, key=lambda x: x["arrival"])

    time = 0
    gantt = []
    per_task = []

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

        gantt.append({
            "pid": pid,
            "start": start,
            "finish": finish
        })

        tat = finish - arrival
        wt = start - arrival
        rt = wt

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

    total_time = time if time > 0 else 1

    count = len(per_task) if len(per_task) > 0 else 1
    avg_tat = sum(x["tat"] for x in per_task) / count
    avg_wt = sum(x["wt"] for x in per_task) / count
    avg_rt = sum(x["rt"] for x in per_task) / count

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