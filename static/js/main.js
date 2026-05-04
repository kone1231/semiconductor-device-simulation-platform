// static/js/main.js
// 示例参数一键填入：用于器件仿真页面

document.addEventListener("DOMContentLoaded", function () {
    document.addEventListener("click", function (event) {
        const btn = event.target.closest(".example-pill");
        if (!btn) return;

        event.preventDefault();

        const form = document.getElementById("simulation-form");
        if (!form) {
            console.warn("未找到 simulation-form");
            return;
        }

        try {
            const data = JSON.parse(btn.getAttribute("data-set"));

            Object.keys(data).forEach(function (key) {
                const target = form.querySelector(`[name="${key}"]`);
                if (target) {
                    target.value = data[key];
                }
            });

            btn.textContent = "已填入";
            setTimeout(function () {
                btn.textContent = "填入";
            }, 1200);

        } catch (err) {
            console.error("示例参数解析失败：", err);
        }
    });
});
