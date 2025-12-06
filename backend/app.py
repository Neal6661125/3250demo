from flask import Flask, request, jsonify
from flask_cors import CORS
from firebase import add_task, get_tasks, save_result, get_result, clear_tasks
from scheduler.fcfs import fcfs
from scheduler.sjf import sjf
from scheduler.rr import rr
from scheduler.hrrn import hrrn

app = Flask(__name__)
CORS(app)  # 允许前端访问

# ------------------- 任务操作 -------------------
@app.route("/task/add", methods=["POST"])
def api_add_task():
    data = request.json
    new_id = add_task({
        "arrival": data["arrival"],
        "burst": data["burst"]
    })
    return jsonify({"status": "ok", "id": new_id})

@app.route("/task/list", methods=["GET"])
def api_get_tasks():
    return jsonify(get_tasks())

@app.route("/task/clear", methods=["POST"])
def api_clear_tasks():
    result = clear_tasks()  # 调用 firebase.py 的 clear_tasks
    return jsonify(result)

# ------------------- 调度算法 -------------------
@app.route("/schedule/run", methods=["POST"])
def api_run_schedule():
    data = request.json
    algo = data["algorithm"]

    tasks = get_tasks()  # 从 Realtime DB 读取任务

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
    return jsonify(get_result())

# ------------------- 主函数 -------------------
if __name__ == "__main__":
    app.run(port=5000, debug=True)
