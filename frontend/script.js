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

    // 1. 发送请求运行算法
    await fetch(API + "/schedule/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(bodyData)
    });

    // 2. 获取调度结果
    const resultRes = await fetch(API + "/schedule/result");
    const resultData = await resultRes.json();

    let formattedText = "";

    // --- 新增：准备给甘特图的数据容器 ---
    let timelineData = [];
    // --------------------------------

    // 3. 处理数据 (文本显示 + 甘特图数据提取)
    if (resultData.per_task) {
        resultData.per_task.forEach(t => {
            // 原有的文本格式化
            formattedText += `{ id: ${t.pid}, arrival: ${t.arrival}, burst: ${t.burst}, start: ${t.start}, finish: ${t.finish}, tat: ${t.tat}, wt: ${t.wt}, rt: ${t.rt} }\n`;

            // --- 新增：推入甘特图数据 ---
            timelineData.push({
                pid: t.pid,
                startTime: t.start,
                endTime: t.finish
            });
        });
    }
    // fallback 情况
    else if (resultData.gantt) {
        Object.values(resultData.gantt).forEach(task => {
            formattedText += `{ id: ${task.pid}, start: ${task.start}, finish: ${task.finish} }\n`;

            // --- 新增：推入甘特图数据 ---
            timelineData.push({
                pid: task.pid,
                startTime: task.start,
                endTime: task.finish
            });
        });
    }

    // 4. 输出平均值和 CPU/吞吐量 (保持不变)
    if (resultData.averages) {
        formattedText += `\nAverages: TAT=${resultData.averages.avg_tat.toFixed(2)}, WT=${resultData.averages.avg_wt.toFixed(2)}, RT=${resultData.averages.avg_rt.toFixed(2)}\n`;
    }
    if (resultData.cpu_util !== undefined) {
        formattedText += `CPU Utilization: ${(resultData.cpu_util * 100).toFixed(2)}%\n`;
    }
    if (resultData.throughput !== undefined) {
        formattedText += `Throughput: ${resultData.throughput.toFixed(2)} tasks/unit time\n`;
    }

    // 5. 更新页面文本
    document.getElementById("resultView").textContent = formattedText;

    // --- 新增：按开始时间排序并绘制甘特图 ---
    timelineData.sort((a, b) => a.startTime - b.startTime);
    renderGanttChart(timelineData);
    // -----------------------------------
}

// 生成随机颜色，用于区分不同的任务
function getRandomColor() {
    const letters = '0123456789ABCDEF';
    let color = '#';
    for (let i = 0; i < 6; i++) {
        color += letters[Math.floor(Math.random() * 16)];
    }
    return color;
}

// 绘制甘特图的函数
function renderGanttChart(scheduleData) {
    const chartContainer = document.getElementById('ganttChart');
    chartContainer.innerHTML = ''; // 清空旧图表

    if (!scheduleData || scheduleData.length === 0) return;

    // 计算总耗时，用于计算每个块的百分比宽度
    // 假设 scheduleData 是按时间排序的，最后一个任务的结束时间即为总时间
    const totalDuration = scheduleData[scheduleData.length - 1].endTime;

    scheduleData.forEach(item => {
        // 创建任务块
        const block = document.createElement('div');
        block.className = 'gantt-block';

        // 计算宽度百分比: (持续时间 / 总时间) * 100%
        const duration = item.endTime - item.startTime;
        const widthPercent = (duration / totalDuration) * 100;

        block.style.width = widthPercent + '%';
        block.style.backgroundColor = getRandomColor(); // 或者根据 item.pid 固定颜色

        // 内容显示 P1, P2 等
        block.innerHTML = `
            <span>${item.pid}</span>
            <span class="time-label time-start">${item.startTime}</span>
            <span class="time-label time-end">${item.endTime}</span>
        `;

        chartContainer.appendChild(block);
    });
}
