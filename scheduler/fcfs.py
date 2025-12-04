def fcfs(tasks):
    # tasks = [{"id": ..., "arrival": 0, "burst": 5}, ...]

    tasks_sorted = sorted(tasks, key=lambda x: x["arrival"])

    time = 0
    gantt = []
    tat = []
    wt = []
    total_time = 0

    for t in tasks_sorted:
        if time < t["arrival"]:
            time = t["arrival"]
        start = time
        finish = time + t["burst"]
        gantt.append({"pid": t["id"], "start": start, "finish": finish})

        tat.append(finish - t["arrival"])
        wt.append(start - t["arrival"])

        time = finish
        total_time = finish

    cpu_util = sum([x["burst"] for x in tasks_sorted]) / total_time

    return {
        "gantt": gantt,
        "tat": tat,
        "wt": wt,
        "cpu_util": cpu_util
    }
