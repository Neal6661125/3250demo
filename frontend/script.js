const API = "http://127.0.0.1:5000";

// === 新增：用于存储 ID 到序号的映射 ===
let idToIndexMap = {};
// =====================================

// 渲染任务表格
function renderTasksTable(tasks) {
    if (!tasks || tasks.length === 0) return "<p>No tasks.</p>";

    // === 新增：创建 ID 到序号的映射 ===
    idToIndexMap = {};
    tasks.forEach((t, index) => {
        idToIndexMap[t.id] = index + 1;
    });
    // ================================

    // === 修改：添加序号列 ===
    let html = "<table><tr><th>No.</th><th>ID</th><th>Arrival</th><th>Burst</th></tr>";
    tasks.forEach((t, index) => {
        html += `<tr><td>${index + 1}</td><td>${t.id}</td><td>${t.arrival}</td><td>${t.burst}</td></tr>`;
    });
    // =======================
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
    document.getElementById("ganttChart").innerHTML = "";
    // === 新增：清空映射 ===
    idToIndexMap = {};
    // ====================
}

// 运行算法
async function runAlgorithm(algo) {
    // === 新增：运行前先确保有任务映射 ===
    if (Object.keys(idToIndexMap).length === 0) {
        const tasksRes = await fetch(API + "/task/list");
        const tasksData = await tasksRes.json();
        tasksData.forEach((t, index) => {
            idToIndexMap[t.id] = index + 1;
        });
    }
    // =====================================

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
    // === 修复：优先使用 gantt 数据（RR算法），否则使用 per_task 数据 ===
    if (resultData.gantt && Array.isArray(resultData.gantt) && resultData.gantt.length > 0) {
        // RR 算法：使用 gantt 数组（包含时间片段）
        resultData.gantt.forEach(segment => {
            const displayId = idToIndexMap[segment.pid] || segment.pid;
            timelineData.push({
                pid: displayId,
                originalPid: segment.pid,
                startTime: segment.start,
                endTime: segment.finish
            });
        });
    } else if (resultData.per_task) {
        // 其他算法：使用 per_task 数据（每个任务一个完整块）
        resultData.per_task.forEach(t => {
            const displayId = idToIndexMap[t.pid] || t.pid;
            timelineData.push({
                pid: displayId,  // 使用序号
                originalPid: t.pid,  // 保留原始ID以备需要
                startTime: t.start,  // 使用 start 字段
                endTime: t.finish    // 使用 finish 字段
            });
        });
    }

    // 文本显示（所有算法都显示 per_task 信息）
    if (resultData.per_task) {
        resultData.per_task.forEach(t => {
            formattedText += `{ id: ${t.pid}, arrival: ${t.arrival}, burst: ${t.burst}, start: ${t.start}, finish: ${t.finish}, tat: ${t.tat}, wt: ${t.wt}, rt: ${t.rt} }\n`;
        });
    }
    // =====================================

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

    // === 按开始时间排序并绘制甘特图 ===
    timelineData.sort((a, b) => a.startTime - b.startTime);
    renderGanttChart(timelineData);
    // ===================================
}

// 生成随机颜色
function getRandomColor() {
    const letters = '0123456789ABCDEF';
    let color = '#';
    for (let i = 0; i < 6; i++) {
        color += letters[Math.floor(Math.random() * 16)];
    }
    return color;
}

// 绘制甘特图的函数 (带时间轴版)
function renderGanttChart(scheduleData) {
    const chartContainer = document.getElementById('ganttChart');
    chartContainer.innerHTML = ''; // 清空旧图表

    if (!scheduleData || scheduleData.length === 0) {
        chartContainer.innerHTML = '<div style="padding:10px;">No schedule data</div>';
        return;
    }

    // === 验证数据有效性 ===
    const validData = scheduleData.filter(item =>
        item.startTime !== undefined &&
        item.endTime !== undefined &&
        !isNaN(item.startTime) &&
        !isNaN(item.endTime)
    );

    if (validData.length === 0) {
        chartContainer.innerHTML = '<div style="padding:10px;">Invalid data: missing start or end times</div>';
        return;
    }
    // ====================

    // 假设数据已经按时间排序，最后一个任务的结束时间是总时间
    const totalDuration = validData[validData.length - 1].endTime;

    // 如果总时间是0，避免除以0错误
    if (totalDuration === 0) {
        chartContainer.innerHTML = '<div style="padding:10px;">Total time is 0</div>';
        return;
    }

    validData.forEach((item, index) => {
        const block = document.createElement('div');
        block.className = 'gantt-block';

        // 计算宽度
        const duration = item.endTime - item.startTime;
        const widthPercent = (duration / totalDuration) * 100;

        block.style.width = widthPercent + '%';
        // 如果是 Idle，用灰色；否则用随机色
        block.style.backgroundColor = (item.pid === 'Idle') ? '#ccc' : getRandomColor();

        // 内部文字：显示序号
        let innerHTML = `<span>${item.pid}</span>`;

        // === 修复：时间轴逻辑 - 避免重复显示 ===

        // 1. 如果是第一个块，加上左边的开始时间
        if (index === 0) {
            innerHTML += `<div class="time-marker marker-start">${item.startTime}</div>`;
        }

        // 2. 只在时间不连续时显示边界时间
        //    如果下一个块的开始时间等于当前块的结束时间，就不显示
        const isLastBlock = index === validData.length - 1;
        const nextBlock = !isLastBlock ? validData[index + 1] : null;
        const shouldShowEndTime = isLastBlock || (nextBlock && nextBlock.startTime !== item.endTime);

        if (shouldShowEndTime || isLastBlock) {
            innerHTML += `<div class="time-marker marker-end">${item.endTime}</div>`;
        }

        block.innerHTML = innerHTML;
        chartContainer.appendChild(block);
    });
}