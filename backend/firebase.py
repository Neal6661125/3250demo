import firebase_admin
from firebase_admin import credentials, db
import os

# -------------------- 初始化 Firebase --------------------
SERVICE_ACCOUNT_FILE = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")

firebase_config = {
    "databaseURL": "https://scheduler-simulator-default-rtdb.asia-southeast1.firebasedatabase.app"
}

if not firebase_admin._apps:
    cred = credentials.Certificate(SERVICE_ACCOUNT_FILE)
    firebase_admin.initialize_app(cred, {
        "databaseURL": firebase_config["databaseURL"]
    })

# -------------------- 任务操作 --------------------
def add_task(task):
    """
    task = {"arrival": int, "burst": int}
    返回任务 key
    """
    ref = db.reference("tasks")
    new_task = ref.push(task)
    return new_task.key

def get_tasks():
    """
    返回所有任务列表，每个任务带 id
    """
    ref = db.reference("tasks")
    data = ref.get()
    if not data:
        return []
    return [{"id": k, **v} for k, v in data.items()]

def clear_tasks():
    """
    清空 tasks 节点
    """
    ref = db.reference("tasks")
    ref.delete()
    return {"status": "cleared"}

# -------------------- 调度结果操作 --------------------
def save_result(result):
    """
    result = {
        "algorithm": "FCFS",
        "gantt": [...],
        "per_task": [...],
        "averages": {...},
        "cpu_util": 0.93,
        "throughput": 0.21
    }
    """
    ref = db.reference("results")
    ref.set(result)


def get_result():
    """
    返回完整的调度结果，如果为空返回 {}
    """
    ref = db.reference("results")
    return ref.get() or {}