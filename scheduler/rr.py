def rr(tasks, quantum=2):
    """
    Round Robin 调度（非抢占，每次执行 quantum）
    输出格式与 FCFS/SJF 完全一致
    """

    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])

    # 剩余时间
    remaining = {t["id"]: t["burst"] for t in tasks_sorted}
    arrival_map = {t["id"]: t["arrival"] for t in tasks_sorted}

    time = 0
    queue = []
    gantt = []
    per_task = []

    total_burst = sum(t["burst"] for t in tasks_sorted)
    first_response = {}  # 记录响应时间第一次开始

    # 初始入队
    arrived = [t for t in tasks_sorted if t["arrival"] == 0]
    for t in arrived:
        queue.append(t["id"])

    finished_set = set()

    while len(finished_set) < len(tasks_sorted):

        # 如果队列空了，就推进时间直到有新的任务到达
        if not queue:
            next_arrival = min([t["arrival"] for t in tasks_sorted if t["id"] not in finished_set])
            time = next_arrival
            for t in tasks_sorted:
                if t["arrival"] <= time and t["id"] not in queue and t["id"] not in finished_set:
                    queue.append(t["id"])
            continue

        pid = queue.pop(0)
        arrival = arrival_map[pid]
        burst = remaining[pid]

        # 响应时间（第一次运行）
        if pid not in first_response:
            first_response[pid] = time - arrival

        run_time = min(quantum, burst)
        start = time
        finish = time + run_time

        gantt.append({"pid": pid, "start": start, "finish": finish})

        remaining[pid] -= run_time
        time = finish

        # 到达的新任务加入队列
        for t in tasks_sorted:
            if t["arrival"] <= time and t["id"] not in finished_set and t["id"] not in queue and remaining[t["id"]] > 0:
                queue.append(t["id"])

        # 当前任务未完成 → 返回队尾
        if remaining[pid] > 0:
            queue.append(pid)
        else:
            # 计算统计数据
            finish_time = time
            tat = finish_time - arrival
            rt = first_response[pid]
            wt = tat - (burst)

            per_task.append({
                "pid": pid,
                "arrival": arrival,
                "burst": burst,
                "start": None,      # RR 多段，不适用单一 start
                "finish": finish_time,
                "tat": tat,
                "wt": wt,
                "rt": rt
            })

            finished_set.add(pid)

    total_time = time
    avg_tat = sum(x["tat"] for x in per_task) / len(per_task)
    avg_wt = sum(x["wt"] for x in per_task) / len(per_task)
    avg_rt = sum(x["rt"] for x in per_task) / len(per_task)

    cpu_util = total_burst / total_time
    throughput = len(tasks_sorted) / total_time

    return {
        "algorithm": f"RR (q={quantum})",

        "gantt": gantt,           # 每个执行片段
        "per_task": per_task,     # 每个任务的整体统计信息（finish/tat/wt/rt）

        "averages": {
            "avg_tat": avg_tat,
            "avg_wt": avg_wt,
            "avg_rt": avg_rt
        },

        "cpu_util": cpu_util,
        "throughput": throughput
    }
