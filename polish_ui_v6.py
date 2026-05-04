from pathlib import Path

BASE = Path.cwd()

# =========================
# 1. 修复首页技术词：SQLite History 改成用户能理解的说法
# =========================
index_path = BASE / "templates" / "index.html"
index_html = index_path.read_text(encoding="utf-8")

index_html = index_html.replace("SQLite History", "历史记录保存")
index_html = index_html.replace("STORE", "SAVE")
index_html = index_html.replace("SQLite 历史记录", "历史记录保存")
index_html = index_html.replace("用户账号系统", "账号与记录管理")

index_path.write_text(index_html, encoding="utf-8")


# =========================
# 2. 修复仿真页示例参数按钮
# =========================
simulate_path = BASE / "templates" / "simulate.html"
simulate_html = simulate_path.read_text(encoding="utf-8")

# 给示例按钮明确加 type="button"，避免默认提交或不响应
simulate_html = simulate_html.replace(
    '<button class="sample-btn example-pill"',
    '<button type="button" class="sample-btn example-pill"'
)

# 稍微改一下提示文字，让用户知道“填入”是干嘛的
simulate_html = simulate_html.replace(
    '<h4>示例参数</h4>',
    '<h4>示例参数</h4><p class="sample-help">点击“填入”可自动把示例参数写入左侧表单。</p>'
)

simulate_path.write_text(simulate_html, encoding="utf-8")


# =========================
# 3. 重写分析报告页：更紧凑、更清晰
# =========================
report_html = r'''{% extends "base.html" %}
{% block title %}分析报告{% endblock %}

{% block content %}
<section class="page-section report-page-v6">
    <div class="container">
        <div class="page-head report-head-v6">
            <span class="section-kicker">REPORT</span>
            <h1>智能仿真分析报告</h1>
            <p>根据最近一次仿真结果自动生成结构化分析内容，便于查看、保存和导出。</p>
        </div>

        {% if report %}
            <div class="report-summary-v6">
                <div class="summary-box-v6">
                    <span>仿真时间</span>
                    <strong>{{ report.created_at }}</strong>
                </div>

                <div class="summary-box-v6">
                    <span>工作区</span>
                    <strong>
                        <span class="region-badge {{ region_class(report.region) }}">{{ report.region }}</span>
                    </strong>
                </div>

                <div class="summary-box-v6">
                    <span>漏极电流 Id</span>
                    <strong class="current-value-v6">{{ "%.4f"|format(report.ids_ma) }} mA</strong>
                </div>

                <div class="summary-box-v6">
                    <span>报告类型</span>
                    <strong>规则生成分析报告</strong>
                </div>
            </div>

            <div class="report-layout-v6">
                <div class="report-card-v6 parameter-card-v6">
                    <h3><i class="bi bi-sliders2"></i> 输入参数</h3>
                    <div class="parameter-grid-v6">
                        {% for label, value in report.input_rows %}
                            <div class="parameter-item-v6">
                                <span>{{ label }}</span>
                                <strong>{{ value }}</strong>
                            </div>
                        {% endfor %}
                    </div>
                </div>

                <div class="report-card-v6">
                    <h3><i class="bi bi-cpu"></i> 工作区判断</h3>
                    <p>{{ report.region_note }}</p>
                </div>

                <div class="report-card-v6">
                    <h3><i class="bi bi-diagram-3"></i> 工艺角影响</h3>
                    <p>{{ report.corner_note }}</p>
                </div>

                <div class="report-card-v6">
                    <h3><i class="bi bi-thermometer-half"></i> 温度影响</h3>
                    <p>{{ report.temperature_note }}</p>
                </div>

                <div class="report-card-v6">
                    <h3><i class="bi bi-journal-text"></i> 模型说明</h3>
                    <p>{{ report.model_note }}</p>
                </div>

                <div class="report-card-v6 conclusion-card-v6">
                    <h3><i class="bi bi-check-circle"></i> 分析结论</h3>
                    <p>{{ report.conclusion }}</p>
                </div>
            </div>

            <div class="report-actions-v6">
                <a class="entry-button main compact" href="{{ url_for('export_csv') }}">
                    <i class="bi bi-download"></i>
                    <span>
                        <strong>导出 CSV</strong>
                        <small>保存曲线数据</small>
                    </span>
                </a>

                <a class="entry-button compact" href="{{ url_for('simulate') }}">
                    <i class="bi bi-play-circle"></i>
                    <span>
                        <strong>返回仿真</strong>
                        <small>重新输入参数</small>
                    </span>
                </a>

                <a class="entry-button compact" href="{{ url_for('history') }}">
                    <i class="bi bi-clock-history"></i>
                    <span>
                        <strong>历史记录</strong>
                        <small>查看已保存结果</small>
                    </span>
                </a>
            </div>

        {% else %}
            <div class="empty-state panel-cut">
                <i class="bi bi-file-earmark-text"></i>
                <h3>暂无仿真结果</h3>
                <p>请先进入器件仿真页面运行一次仿真，再回到此处查看分析报告。</p>
                <a class="action-btn primary" href="{{ url_for('simulate') }}">去仿真</a>
            </div>
        {% endif %}
    </div>
</section>
{% endblock %}
'''

(BASE / "templates" / "report.html").write_text(report_html, encoding="utf-8")


# =========================
# 4. 重写项目说明页：更像用户说明，不像课程文档
# =========================
about_html = r'''{% extends "base.html" %}
{% block title %}项目说明{% endblock %}

{% block content %}
<section class="page-section about-page-v6">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">ABOUT PLATFORM</span>
            <h1>平台说明</h1>
            <p>本页面用于说明平台能力、模型范围、使用边界和后续扩展方向。</p>
        </div>

        <div class="about-hero-v6">
            <div>
                <h2>面向学习与分析的器件仿真工具</h2>
                <p>
                    平台围绕 MOSFET 器件特性分析展开，帮助用户通过参数输入、曲线可视化和自动报告，
                    快速理解器件工作区、电流变化、工艺角和温度漂移的影响。
                </p>
            </div>

            <a class="entry-button main compact" href="{{ url_for('simulate') }}">
                <i class="bi bi-play-circle-fill"></i>
                <span>
                    <strong>开始使用</strong>
                    <small>进入器件仿真</small>
                </span>
            </a>
        </div>

        <div class="about-grid-v6">
            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-bullseye"></i></div>
                <h3>平台定位</h3>
                <p>面向半导体课程学习和器件特性理解，提供轻量级、可交互的在线仿真分析体验。</p>
            </div>

            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-cpu"></i></div>
                <h3>模型范围</h3>
                <p>当前版本基于 MOSFET Level-1 教学简化模型，适合趋势观察，不用于高精度工业仿真。</p>
            </div>

            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-person-check"></i></div>
                <h3>用户功能</h3>
                <p>支持游客仿真、登录保存、历史记录查看、CSV 导出、工艺角和温度对比分析。</p>
            </div>

            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-graph-up"></i></div>
                <h3>结果说明</h3>
                <p>曲线和报告用于帮助理解参数之间的关系，报告内容由规则和仿真结果自动生成。</p>
            </div>

            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-tools"></i></div>
                <h3>技术实现</h3>
                <p>后端使用 Flask，图表由 Plotly 生成，历史记录保存在本地数据库中，界面采用自定义样式。</p>
            </div>

            <div class="about-card-v6">
                <div class="about-icon-v6"><i class="bi bi-layers"></i></div>
                <h3>后续扩展</h3>
                <p>后续可扩展 PMOS、二极管、BJT、多模型对比、批量参数导入和更完整的报告生成功能。</p>
            </div>
        </div>
    </div>
</section>
{% endblock %}
'''

(BASE / "templates" / "about.html").write_text(about_html, encoding="utf-8")


# =========================
# 5. 修复 JS：示例参数按钮稳定工作
# =========================
main_js = r'''// static/js/main.js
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
'''

(BASE / "static" / "js" / "main.js").write_text(main_js, encoding="utf-8")


# =========================
# 6. 追加 CSS：报告页、项目说明页、示例按钮优化
# =========================
css_path = BASE / "static" / "css" / "style.css"
old_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

start = "/* ===== UI V6 报告与说明页修复 START ===== */"
end = "/* ===== UI V6 报告与说明页修复 END ===== */"

if start in old_css and end in old_css:
    before = old_css.split(start)[0]
    after = old_css.split(end)[1]
    old_css = before + after

v6_css = r'''
/* ===== UI V6 报告与说明页修复 START ===== */

/* 仿真页：示例参数说明和按钮 */
.sample-help {
    color: var(--muted);
    font-size: 14px;
    margin: -4px 0 14px;
}

.sample-btn.example-pill {
    min-width: 58px;
    height: 46px;
    border-radius: 999px !important;
    font-weight: 900;
    cursor: pointer !important;
    color: #07110a !important;
    background: var(--green) !important;
    border: 2px solid var(--green) !important;
    box-shadow: 4px 4px 0 #284b1c;
}

.sample-btn.example-pill:hover {
    transform: translate(-1px, -1px);
    box-shadow: 6px 6px 0 #284b1c;
}

/* 报告页整体 */
.report-page-v6 .container,
.about-page-v6 .container {
    max-width: 1320px;
}

.report-head-v6 {
    margin-bottom: 22px;
}

.report-summary-v6 {
    display: grid;
    grid-template-columns: 1.25fr 1fr 1fr 1.15fr;
    gap: 14px;
    margin-bottom: 16px;
}

.summary-box-v6,
.report-card-v6,
.about-hero-v6,
.about-card-v6 {
    background: #101514;
    border: 1px solid rgba(186, 255, 85, 0.25);
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
}

.summary-box-v6 {
    padding: 18px 20px;
    min-height: 96px;
}

.summary-box-v6 span {
    display: block;
    color: var(--muted);
    margin-bottom: 10px;
    font-size: 14px;
}

.summary-box-v6 strong {
    color: var(--text);
    font-size: 18px;
}

.current-value-v6 {
    color: var(--green) !important;
    font-size: 28px !important;
}

.report-layout-v6 {
    display: grid;
    grid-template-columns: 1.05fr 1fr 1fr;
    gap: 16px;
    align-items: stretch;
}

.report-card-v6 {
    padding: 22px;
    min-height: 190px;
}

.report-card-v6 h3 {
    color: var(--text);
    font-size: 23px;
    font-weight: 900;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.report-card-v6 h3 i {
    color: var(--green);
}

.report-card-v6 p {
    color: var(--muted);
    line-height: 1.8;
    margin: 0;
}

.parameter-card-v6 {
    grid-row: span 2;
}

.parameter-grid-v6 {
    display: grid;
    gap: 8px;
}

.parameter-item-v6 {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 9px 0;
    border-bottom: 1px dashed rgba(186, 255, 85, 0.12);
}

.parameter-item-v6 span {
    color: var(--muted);
}

.parameter-item-v6 strong {
    color: var(--text);
}

.conclusion-card-v6 {
    grid-column: span 2;
}

.report-actions-v6 {
    margin-top: 18px;
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
}

.entry-button.compact {
    width: 260px;
    padding: 13px 16px;
}

/* 项目说明页 */
.about-hero-v6 {
    padding: 28px;
    display: flex;
    justify-content: space-between;
    gap: 24px;
    align-items: center;
    margin-bottom: 18px;
}

.about-hero-v6 h2 {
    color: var(--text);
    font-weight: 900;
    font-size: 32px;
    margin-bottom: 12px;
}

.about-hero-v6 p {
    color: var(--muted);
    line-height: 1.8;
    max-width: 820px;
    margin: 0;
}

.about-grid-v6 {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
}

.about-card-v6 {
    padding: 24px;
    min-height: 230px;
}

.about-icon-v6 {
    width: 54px;
    height: 54px;
    display: grid;
    place-items: center;
    background: var(--green);
    color: #07110a;
    font-size: 25px;
    margin-bottom: 18px;
}

.about-card-v6 h3 {
    color: var(--text);
    font-size: 24px;
    font-weight: 900;
    margin-bottom: 12px;
}

.about-card-v6 p {
    color: var(--muted);
    line-height: 1.8;
    margin: 0;
}

/* 把首页里技术味过重的标签弱化 */
.console-data-grid strong {
    word-break: keep-all;
}

/* 响应式 */
@media (max-width: 1200px) {
    .report-summary-v6,
    .report-layout-v6,
    .about-grid-v6 {
        grid-template-columns: 1fr 1fr;
    }

    .parameter-card-v6,
    .conclusion-card-v6 {
        grid-row: auto;
        grid-column: auto;
    }

    .about-hero-v6 {
        flex-direction: column;
        align-items: flex-start;
    }
}

@media (max-width: 768px) {
    .report-summary-v6,
    .report-layout-v6,
    .about-grid-v6 {
        grid-template-columns: 1fr;
    }

    .entry-button.compact {
        width: 100%;
    }
}

/* ===== UI V6 报告与说明页修复 END ===== */
'''

css_path.write_text(old_css + "\n\n" + start + "\n" + v6_css + "\n" + end, encoding="utf-8")

print("UI v6 修复完成！")
print("已修复：报告页排版、项目说明页排版、示例参数填入按钮、首页技术词显示。")
print("下一步运行：py app.py")