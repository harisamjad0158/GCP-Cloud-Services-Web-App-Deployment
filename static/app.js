const csrf = document.querySelector(
    'meta[name="csrf-token"]'
).content;

const message = document.getElementById("message");

async function api(path, method = "GET", data) {
    const response = await fetch(path, {
        method,
        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrf
        },
        body: data === undefined
            ? undefined
            : JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Request failed");
    }

    return result;
}

async function action(callback) {
    try {
        message.textContent = "";
        await callback();
    } catch (error) {
        message.textContent = error.message;
    }
}

async function loadTasks() {
    const tasks = await api("/api/tasks");
    const container = document.getElementById("tasks");

    container.replaceChildren();

    document.getElementById("total").textContent =
        tasks.length;

    document.getElementById("pending").textContent =
        tasks.filter(t => !t.completed).length;

    document.getElementById("completed").textContent =
        tasks.filter(t => t.completed).length;

    for (const task of tasks) {
        const row = document.createElement("div");
        row.className = "task";

        const title = document.createElement("span");
        title.textContent = task.title;

        if (task.completed) title.className = "done";

        const toggle = document.createElement("button");

        toggle.textContent = task.completed
            ? "Reopen" : "Complete";

        toggle.onclick = () => action(async () => {
            await api(
                `/api/tasks/${task.id}`,
                "PUT",
                {completed: !task.completed}
            );

            await loadTasks();
        });

        const remove = document.createElement("button");
        remove.textContent = "Delete";

        remove.onclick = () => action(async () => {
            await api(`/api/tasks/${task.id}`, "DELETE");
            await loadTasks();
        });

        row.append(title, toggle, remove);
        container.append(row);
    }
}

document.getElementById("task-form")
    .addEventListener("submit", event => {
        event.preventDefault();

        action(async () => {
            const input = document.getElementById("title");

            await api("/api/tasks", "POST", {
                title: input.value
            });

            input.value = "";
            await loadTasks();
        });
    });

document.getElementById("export").onclick = () =>
    action(async () => {
        const result = await api("/api/export", "POST");

        message.textContent =
            `${result.count} tasks exported successfully.`;
    });

action(loadTasks);
