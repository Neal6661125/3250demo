from flask import Flask, request, jsonify
from flask_cors import CORS
# 假设 firebase.py 中有 add_task, get_tasks, save_result, get_result, clear_tasks, delete_task
# 我们需要确保 add_task 和 delete_task 能够处理新的逻辑。
from firebase import add_task, get_tasks, save_result, get_result, clear_tasks, delete_task
from scheduler.fcfs import fcfs
from scheduler.sjf import sjf
from scheduler.rr import rr
from scheduler.hrrn import hrrn

app = Flask(__name__)
CORS(app)


# ------------------- 任务操作 -------------------
# (保持原有的 api_add_task 接口，尽管它可能不再被前端使用)
@app.route("/task/add", methods=["POST"])
def api_add_task():
    data = request.json
    new_id = add_task({
        "arrival": data["arrival"],
        "burst": data["burst"]
    })
    return jsonify({"status": "ok", "id": new_id})


# 🚀 【新增】批量添加任务接口
@app.route("/task/add_batch", methods=["POST"])
def api_add_task_batch():
    """接收一个任务列表，并批量添加到数据库"""
    tasks_data = request.json  # 预期 tasks_data 是一个任务字典的列表: [{"arrival": 0, "burst": 10}, ...]

    added_ids = []
    if isinstance(tasks_data, list):
        for task in tasks_data:
            # 循环调用现有的 add_task 函数
            if "arrival" in task and "burst" in task:
                new_id = add_task({
                    "arrival": task["arrival"],
                    "burst": task["burst"]
                })
                added_ids.append(new_id)

    return jsonify({"status": "ok", "count": len(added_ids), "ids": added_ids})


@app.route("/task/list", methods=["GET"])
def api_get_tasks():
    return jsonify(get_tasks())


# 🚀 【新增】删除单个任务接口
@app.route("/task/delete/<int:task_id>", methods=["POST"])
def api_delete_task(task_id):
    """根据任务ID删除单个任务"""
    result = delete_task(task_id)  # 假设 delete_task 返回操作结果
    if result:
        return jsonify({"status": "ok", "id": task_id, "message": f"Task {task_id} deleted."})
    else:
        return jsonify({"status": "error", "message": f"Task {task_id} not found."}), 404


@app.route("/task/clear", methods=["POST"])
def api_clear_tasks():
    result = clear_tasks()
    return jsonify(result)


# ------------------- 调度算法 (保持不变) -------------------
@app.route("/schedule/run", methods=["POST"])
def api_run_schedule():
    data = request.json
    algo = data["algorithm"]

    tasks = get_tasks()

    if not tasks:
        return jsonify({"error": "No tasks to schedule."}), 400

    if algo == "fcfs":
        result = fcfs(tasks)
    elif algo == "sjf":
        result = sjf(tasks)
    elif algo == "rr":
        quantum = data.get("quantum", 2)
        result = rr(tasks, quantum)
    elif algo == "hrrn":
        result = hrrn(tasks)
    else:
        return jsonify({"error": "algorithm not implemented!"}), 400

    save_result(result)
    return jsonify({"status": "done"})


@app.route("/schedule/result", methods=["GET"])
def api_get_result():
    # 注意：这里需要确保 get_result() 返回的数据包含性能指标和调度序列，
    # 以供前端正确渲染 (avgTurnaround, avgWaiting, schedule)
    return jsonify(get_result())


# ------------------- 主函数 -------------------
if __name__ == "__main__":
    app.run(port=5000, debug=True)