def rr(tasks, quantum=2):
    """
    Round Robin 调度（非抢占，每次执行 quantum）
    已修复：防止当前任务在同一时间片内被重复加入队列（消除甘特图0时长幽灵数据）
    """

    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])

    # 剩余时间
    remaining = {t["id"]: t["burst"] for t in tasks_sorted}
    arrival_map = {t["id"]: t["arrival"] for t in tasks_sorted}
    # 增加一个映射记录原始Burst，用于准确计算WT
    original_burst = {t["id"]: t["burst"] for t in tasks_sorted}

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
            # 找到下一个未完成任务的到达时间
            unfinished_tasks = [t for t in tasks_sorted if t["id"] not in finished_set]
            if not unfinished_tasks:
                break  # 防止死循环（理论上不会进这里，因为外层有len判断）

            next_arrival = min([t["arrival"] for t in unfinished_tasks])
            # 如果时间倒流了，强制推进
            if next_arrival > time:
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
            # 【核心修复】增加 t["id"] != pid 判断
            # 防止把当前正在运行的任务（因为它刚被pop出队列）当作新任务重复添加
            if (t["arrival"] <= time and
                    t["id"] not in finished_set and
                    t["id"] not in queue and
                    remaining[t["id"]] > 0 and
                    t["id"] != pid):  # <--- 这里修复了Bug
                queue.append(t["id"])

        # 当前任务未完成 → 返回队尾
        if remaining[pid] > 0:
            queue.append(pid)
        else:
            # 计算统计数据
            finish_time = time
            tat = finish_time - arrival
            rt = first_response[pid]
            # 修复WT计算：应该是 TAT - 原始Burst，而不是减去剩余Burst
            wt = tat - original_burst[pid]

            per_task.append({
                "pid": pid,
                "arrival": arrival,
                "burst": original_burst[pid],  # 显示原始总时长，而不是0
                "start": None,
                "finish": finish_time,
                "tat": tat,
                "wt": wt,
                "rt": rt
            })

            finished_set.add(pid)

    # 防止除以零
    count = len(per_task) if len(per_task) > 0 else 1

    avg_tat = sum(x["tat"] for x in per_task) / count
    avg_wt = sum(x["wt"] for x in per_task) / count
    avg_rt = sum(x["rt"] for x in per_task) / count

    total_time = time if time > 0 else 1
    cpu_util = total_burst / total_time
    throughput = len(tasks_sorted) / total_time

    return {
        "algorithm": f"RR (q={quantum})",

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