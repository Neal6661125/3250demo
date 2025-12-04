def rr(tasks, quantum=2):
    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])
    time = 0
    gantt = []
    tat = []
    wt = []
    total_time = 0
    queue = []
    remaining = {t["id"]: t["burst"] for t in tasks_sorted}
    arrival_map = {t["id"]: t["arrival"] for t in tasks_sorted}
    finished = {}

    while remaining or queue:
        # 入队所有已到达的任务
        for t in tasks_sorted:
            if t["arrival"] <= time and t["id"] not in queue and t["id"] in remaining:
                queue.append(t["id"])

        if not queue:
            time += 1
            continue

        current_id = queue.pop(0)
        run_time = min(quantum, remaining[current_id])
        start = time
        finish = time + run_time
        gantt.append({"pid": current_id, "start": start, "finish": finish})
        time = finish
        remaining[current_id] -= run_time

        # 再次入队如果没完成
        for t in tasks_sorted:
            if t["arrival"] <= time and t["id"] not in queue and t["id"] in remaining:
                queue.append(t["id"])

        if remaining[current_id] > 0:
            queue.append(current_id)
        else:
            tat.append(time - arrival_map[current_id])
            wt.append(time - arrival_map[current_id] - (finish - start + remaining.get(current_id, 0)))
            finished[current_id] = True
            del remaining[current_id]
            total_time = time

    cpu_util = sum([t["burst"] for t in tasks_sorted]) / total_time

    return {"gantt": gantt, "tat": tat, "wt": wt, "cpu_util": cpu_util}
