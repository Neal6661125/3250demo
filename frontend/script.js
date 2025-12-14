const API = "http://127.0.0.1:5000";

// 渲染任务表格
function renderTasksTable(tasks) {
    if (!tasks || tasks.length === 0) return "<p>No tasks.</p>";
    let html = "<table><tr><th>ID</th><th>Arrival</th><th>Burst</th></tr>";
    tasks.forEach(t => {
        html += `<tr><td>${t.id}</td><td>${t.arrival}</td><td>${t.burst}</td></tr>`;
    });
    html += "</table>";
    return html;
}

// 渲染调度结果表格
function renderResultTable(result) {
    if (!result || result.length === 0) return "<p>No result.</p>";
    let html = "<table><tr><th>ID</th><th>Start</th><th>End</th></tr>";
    result.forEach(t => {
        html += `<tr><td>${t.id}</td><td>${t.start}</td><td>${t.end}</td></tr>`;
    });
    html += "</table>";
    return html;
}

// 添加任务
async function addTask() {
    const arrival = document.getElementById("arrival").value;
    const burst = document.getElementById("burst").value;

    if (!arrival || !burst) {
        alert("Please enter both arrival and burst values.");
        return;
    }

    const res = await fetch(API + "/task/add", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({arrival: Number(arrival), burst: Number(burst)})
    });

    const data = await res.json();
    alert("Added: " + JSON.stringify(data));
    getTasks(); // 添加任务后自动刷新任务列表
}

// 获取任务列表
async function getTasks() {
    const res = await fetch(API + "/task/list");
    const data = await res.json();
    document.getElementById("tasksView").innerHTML = renderTasksTable(data);
}

// 清空任务
async function clearTasks() {
    const res = await fetch(API + "/task/clear", {method: "POST"});
    const data = await res.json();
    alert("Cleared tasks: " + JSON.stringify(data));
    document.getElementById("tasksView").innerHTML = "<p>No tasks.</p>";
    document.getElementById("resultView").innerHTML = "<p>No result.</p>";
}

// 运行算法
// 运行算法
async function runAlgorithm(algo) {
    let bodyData = { algorithm: algo };

    // RR 需要时间片
    if (algo === "rr") {
        const quantum = document.getElementById("quantum").value;
        bodyData["quantum"] = Number(quantum);
    }

    // 发送请求运行算法
    await fetch(API + "/schedule/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(bodyData)
    });

    // 获取调度结果
    const resultRes = await fetch(API + "/schedule/result");
    const resultData = await resultRes.json();

    let formattedText = "";

    // 如果返回每个任务的详细信息
    if (resultData.per_task) {
        resultData.per_task.forEach(t => {
            formattedText += `{ id: ${t.pid}, arrival: ${t.arrival}, burst: ${t.burst}, start: ${t.start}, finish: ${t.finish}, tat: ${t.tat}, wt: ${t.wt}, rt: ${t.rt} }\n`;
        });
    }
    // fallback 只显示 gantt
    else if (resultData.gantt) {
        Object.values(resultData.gantt).forEach(task => {
            formattedText += `{ id: ${task.pid}, start: ${task.start}, finish: ${task.finish} }\n`;
        });
    }

    // 输出平均值和 CPU/吞吐量
    if (resultData.averages) {
        formattedText += `\nAverages: TAT=${resultData.averages.avg_tat.toFixed(2)}, WT=${resultData.averages.avg_wt.toFixed(2)}, RT=${resultData.averages.avg_rt.toFixed(2)}\n`;
    }
    if (resultData.cpu_util !== undefined) {
        formattedText += `CPU Utilization: ${(resultData.cpu_util * 100).toFixed(2)}%\n`;
    }
    if (resultData.throughput !== undefined) {
        formattedText += `Throughput: ${resultData.throughput.toFixed(2)} tasks/unit time\n`;
    }

    // 美化输出到页面
    document.getElementById("resultView").textContent = formattedText;
}

