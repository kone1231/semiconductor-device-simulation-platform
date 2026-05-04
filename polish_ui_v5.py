from pathlib import Path

BASE = Path.cwd()

# =========================
# 1. 修复导航栏：根据当前页面自动高亮
# =========================

base_html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}半导体器件仿真分析平台{% endblock %}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
    <link href="{{ url_for('static', filename='css/style.css') }}" rel="stylesheet">
</head>
<body>
<div class="page-noise"></div>

{% set ep = request.endpoint %}

<nav class="site-nav nav-v4">
    <div class="container nav-shell nav-shell-v4">
        <a class="brand-mark brand-v4" href="{{ url_for('index') }}">
            <span class="brand-icon"><i class="bi bi-motherboard"></i></span>
            <span>
                <strong>半导体器件仿真分析平台</strong>
                <small>Device Simulation Console</small>
            </span>
        </a>

        <div class="nav-links nav-links-v4 nav-links-v5">
            <a class="{% if ep == 'index' %}active{% endif %}" href="{{ url_for('index') }}">
                <i class="bi bi-house-door"></i> 首页
            </a>

            <a class="{% if ep == 'simulate' %}active{% endif %}" href="{{ url_for('simulate') }}">
                <i class="bi bi-play-circle"></i> 器件仿真
            </a>

            <a class="{% if ep == 'compare' %}active{% endif %}" href="{{ url_for('compare') }}">
                <i class="bi bi-diagram-3"></i> 对比分析
            </a>

            <a class="{% if ep in ['report', 'export_csv'] %}active{% endif %}" href="{{ url_for('report') }}">
                <i class="bi bi-file-earmark-text"></i> 分析报告
            </a>

            <a class="{% if ep in ['history', 'record_detail', 'export_record'] %}active{% endif %}" href="{{ url_for('history') }}">
                <i class="bi bi-clock-history"></i> 历史记录
            </a>

            <a class="{% if ep == 'about' %}active{% endif %}" href="{{ url_for('about') }}">
                <i class="bi bi-info-circle"></i> 项目说明
            </a>
        </div>

        <div class="nav-user">
            {% if current_user %}
                <span class="user-chip"><i class="bi bi-person-circle"></i> {{ current_user.username }}</span>
                <a class="nav-btn ghost" href="{{ url_for('logout') }}">
                    <i class="bi bi-box-arrow-right"></i> 退出
                </a>
            {% else %}
                <a class="nav-btn ghost" href="{{ url_for('login') }}">
                    <i class="bi bi-box-arrow-in-right"></i> 登录
                </a>
                <a class="nav-btn solid" href="{{ url_for('register') }}">
                    <i class="bi bi-person-plus"></i> 注册
                </a>
            {% endif %}
        </div>
    </div>
</nav>

<main class="main-wrap">
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                <div class="flash-stack">
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }} shadow-sm">{{ message }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
    </div>

    {% block content %}{% endblock %}
</main>

<footer class="site-footer">
    <div class="container footer-shell">
        <span>Semiconductor Device Simulation Console</span>
        <span>Flask · SQLite · Plotly · MOSFET Model</span>
    </div>
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>
'''

(BASE / "templates" / "base.html").write_text(base_html, encoding="utf-8")


# =========================
# 2. 重写首页：减少右侧留白，增强入口按钮，路线图改成横向流程
# =========================

index_html = r'''{% extends "base.html" %}
{% block title %}首页 - 半导体器件仿真分析平台{% endblock %}

{% block content %}
<section class="home-v4">
    <div class="container">

        <div class="hero-v4 hero-v5">
            <div class="hero-copy-v4">
                <div class="checker-strip-v4"></div>
                <div class="poster-label-v4">MOSFET DEVICE SIMULATION</div>

                <h1>半导体器件<br>仿真分析平台</h1>

                <p class="hero-desc-v4">
                    输入 MOSFET 器件参数，系统自动判断工作区、计算漏极电流，
                    生成 Id-Vds / Id-Vgs 曲线，并支持工艺角对比、温度漂移分析、
                    智能报告和历史记录管理。
                </p>

                <div class="primary-entry-panel">
                    <a class="entry-button main" href="{{ url_for('simulate') }}">
                        <i class="bi bi-play-circle-fill"></i>
                        <span>
                            <strong>开始器件仿真</strong>
                            <small>输入参数并生成曲线</small>
                        </span>
                    </a>

                    <a class="entry-button" href="{{ url_for('compare') }}">
                        <i class="bi bi-diagram-3-fill"></i>
                        <span>
                            <strong>工艺角/温度对比</strong>
                            <small>查看 TT / FF / SS 与温度影响</small>
                        </span>
                    </a>

                    {% if current_user %}
                    <a class="entry-button" href="{{ url_for('history') }}">
                        <i class="bi bi-clock-history"></i>
                        <span>
                            <strong>查看历史记录</strong>
                            <small>管理已保存的仿真结果</small>
                        </span>
                    </a>
                    {% else %}
                    <a class="entry-button" href="{{ url_for('login') }}">
                        <i class="bi bi-person-lock"></i>
                        <span>
                            <strong>登录保存记录</strong>
                            <small>登录后自动保存仿真数据</small>
                        </span>
                    </a>
                    {% endif %}
                </div>
            </div>

            <div class="chip-console-v4 chip-console-v5">
                <div class="console-top-v4">
                    <span>DEVICE CONSOLE</span>
                    <span>ONLINE</span>
                </div>

                <div class="chip-board chip-board-v5">
                    <div class="chip-center">
                        <div class="chip-core">
                            <i class="bi bi-cpu-fill"></i>
                            <span>MOSFET</span>
                        </div>

                        <div class="pin-row top"></div>
                        <div class="pin-row bottom"></div>
                        <div class="pin-col left"></div>
                        <div class="pin-col right"></div>

                        <div class="trace t1"></div>
                        <div class="trace t2"></div>
                        <div class="trace t3"></div>
                        <div class="trace t4"></div>
                    </div>
                </div>

                <div class="console-data-grid console-data-grid-v5">
                    <div>
                        <label>INPUT</label>
                        <strong>Vgs / Vds / Vth</strong>
                    </div>
                    <div>
                        <label>MODEL</label>
                        <strong>Level-1 MOSFET</strong>
                    </div>
                    <div>
                        <label>OUTPUT</label>
                        <strong>Curve + Report</strong>
                    </div>
                    <div>
                        <label>STORE</label>
                        <strong>SQLite History</strong>
                    </div>
                </div>

                <div class="console-next-v5">
                    <div>
                        <span>推荐操作</span>
                        <strong>先进入“器件仿真”，用默认参数运行一次，再查看报告和历史记录。</strong>
                    </div>
                    <a href="{{ url_for('simulate') }}">
                        立即开始 <i class="bi bi-arrow-right-circle"></i>
                    </a>
                </div>
            </div>
        </div>

        <div class="section-title-v4">
            <span>QUICK ACCESS</span>
            <h2>常用功能入口</h2>
        </div>

        <div class="quick-route-grid quick-route-grid-v5">
            <a class="quick-route-card highlight" href="{{ url_for('simulate') }}">
                <div class="route-index">01</div>
                <i class="bi bi-sliders2"></i>
                <h3>器件仿真</h3>
                <p>输入器件参数，计算工作区、电流结果，并生成 Id-Vds 与 Id-Vgs 曲线。</p>
                <strong>进入页面 →</strong>
            </a>

            <a class="quick-route-card" href="{{ url_for('compare') }}">
                <div class="route-index">02</div>
                <i class="bi bi-diagram-3"></i>
                <h3>对比分析</h3>
                <p>对比 TT、FF、SS 工艺角和不同温度下的器件曲线变化。</p>
                <strong>进入页面 →</strong>
            </a>

            <a class="quick-route-card" href="{{ url_for('report') }}">
                <div class="route-index">03</div>
                <i class="bi bi-file-earmark-text"></i>
                <h3>分析报告</h3>
                <p>根据最近一次仿真结果生成结构化分析报告，并支持 CSV 导出。</p>
                <strong>进入页面 →</strong>
            </a>

            <a class="quick-route-card" href="{{ url_for('history') }}">
                <div class="route-index">04</div>
                <i class="bi bi-clock-history"></i>
                <h3>历史记录</h3>
                <p>登录后自动保存仿真记录，可以查看详情、导出或删除记录。</p>
                <strong>进入页面 →</strong>
            </a>
        </div>

        <div class="section-title-v4">
            <span>WORKFLOW</span>
            <h2>平台使用路线</h2>
        </div>

        <div class="workflow-v5">
            <div class="workflow-card-v5">
                <div class="workflow-icon-v5"><i class="bi bi-pencil-square"></i></div>
                <span>01</span>
                <h4>输入参数</h4>
                <p>设置 Vgs、Vds、Vth、W/L、μ、Cox、温度和工艺角。</p>
            </div>

            <div class="workflow-card-v5">
                <div class="workflow-icon-v5"><i class="bi bi-cpu"></i></div>
                <span>02</span>
                <h4>运行仿真</h4>
                <p>调用 MOSFET 简化模型，计算漏极电流并判断工作区。</p>
            </div>

            <div class="workflow-card-v5">
                <div class="workflow-icon-v5"><i class="bi bi-graph-up-arrow"></i></div>
                <span>03</span>
                <h4>查看曲线</h4>
                <p>通过 Plotly 生成 Id-Vds 和 Id-Vgs 交互式曲线。</p>
            </div>

            <div class="workflow-card-v5">
                <div class="workflow-icon-v5"><i class="bi bi-file-earmark-bar-graph"></i></div>
                <span>04</span>
                <h4>报告导出</h4>
                <p>生成分析报告，支持 CSV 数据导出。</p>
            </div>

            <div class="workflow-card-v5">
                <div class="workflow-icon-v5"><i class="bi bi-database-check"></i></div>
                <span>05</span>
                <h4>历史保存</h4>
                <p>登录用户可自动保存仿真历史并查看详情。</p>
            </div>
        </div>

        <div class="section-title-v4">
            <span>MODULES</span>
            <h2>平台能力模块</h2>
        </div>

        <div class="module-board-v4 module-board-v5">
            <div class="module-left-v4">
                <h3>一个完整的器件分析闭环</h3>
                <p>
                    系统不是只展示曲线，而是把“参数输入、模型计算、曲线可视化、
                    报告生成、历史管理、数据导出”串成完整流程。
                </p>
            </div>

            <div class="module-tags-v4">
                <span>参数化仿真</span>
                <span>工作区判断</span>
                <span>Id-Vds 曲线</span>
                <span>Id-Vgs 曲线</span>
                <span>TT/FF/SS 工艺角</span>
                <span>温度漂移分析</span>
                <span>智能报告</span>
                <span>CSV 导出</span>
                <span>SQLite 历史记录</span>
                <span>用户账号系统</span>
            </div>
        </div>

    </div>
</section>
{% endblock %}
'''

(BASE / "templates" / "index.html").write_text(index_html, encoding="utf-8")


# =========================
# 3. 追加 CSS 修复：布局留白、流程排版、报告卡片高度、导航高亮
# =========================

css_path = BASE / "static" / "css" / "style.css"
old_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

start = "/* ===== UI V5 布局修复 START ===== */"
end = "/* ===== UI V5 布局修复 END ===== */"

if start in old_css and end in old_css:
    before = old_css.split(start)[0]
    after = old_css.split(end)[1]
    old_css = before + after

v5_css = r'''
/* ===== UI V5 布局修复 START ===== */

/* 导航栏当前页面高亮 */
.nav-links-v5 a.active {
    color: #07110a !important;
    background: var(--green) !important;
    border-color: var(--green) !important;
    font-weight: 900;
}

.nav-links-v5 a.active i {
    color: #07110a !important;
}

/* 首页右侧面板减少空白 */
.hero-v5 {
    align-items: stretch;
}

.chip-console-v5 {
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.chip-board-v5 {
    flex: 1;
    min-height: 260px;
}

.console-data-grid-v5 {
    grid-template-columns: 1fr 1fr;
}

.console-next-v5 {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    padding: 18px;
    background: rgba(186, 255, 85, 0.08);
    border: 1px solid rgba(186, 255, 85, 0.22);
}

.console-next-v5 span {
    display: block;
    color: var(--green);
    font-weight: 900;
    margin-bottom: 6px;
}

.console-next-v5 strong {
    color: #eaffd6;
    font-size: 15px;
    line-height: 1.7;
}

.console-next-v5 a {
    white-space: nowrap;
    background: var(--green);
    color: #07110a;
    font-weight: 900;
    padding: 12px 16px;
    border: 2px solid var(--green);
    box-shadow: 5px 5px 0 #284b1c;
}

/* 常用功能入口更紧凑一点 */
.quick-route-grid-v5 .quick-route-card {
    min-height: 260px;
}

/* 彻底替换旧 workflow，避免文字被挤成竖排 */
.workflow-v5 {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 16px;
    background: #101514;
    border: 1px solid rgba(186, 255, 85, 0.28);
    box-shadow: var(--shadow);
    padding: 22px;
}

.workflow-card-v5 {
    background: rgba(186, 255, 85, 0.06);
    border: 1px solid rgba(186, 255, 85, 0.22);
    padding: 22px;
    min-height: 250px;
    position: relative;
}

.workflow-card-v5:not(:last-child)::after {
    content: "→";
    position: absolute;
    right: -20px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--green);
    font-size: 34px;
    font-weight: 900;
    z-index: 3;
}

.workflow-icon-v5 {
    width: 52px;
    height: 52px;
    background: var(--green);
    color: #07110a;
    display: grid;
    place-items: center;
    font-size: 24px;
    margin-bottom: 18px;
}

.workflow-card-v5 span {
    color: var(--green);
    font-size: 30px;
    font-weight: 900;
    display: block;
    margin-bottom: 8px;
}

.workflow-card-v5 h4 {
    color: var(--text);
    font-weight: 900;
    font-size: 24px;
    margin-bottom: 12px;
    writing-mode: horizontal-tb !important;
    word-break: keep-all !important;
}

.workflow-card-v5 p {
    color: var(--muted);
    line-height: 1.75;
    writing-mode: horizontal-tb !important;
    word-break: normal !important;
}

/* 隐藏旧 workflow 的箭头规则影响 */
.workflow-v4 {
    display: none !important;
}

/* 报告页：防止左侧“仿真时间”被右侧输入参数撑成超高卡片 */
.report-grid {
    align-items: start !important;
}

.report-grid .report-section {
    height: auto !important;
    min-height: 0 !important;
    align-self: start !important;
}

.report-grid .report-section:first-child {
    min-height: 150px !important;
}

.report-grid .report-section:nth-child(2) {
    grid-row: span 2;
}

/* 报告页输入参数表更紧凑 */
.input-row {
    padding: 8px 0 !important;
}

/* 统一页面左右最大宽度，减少大片空白 */
.home-v4 .container,
.page-section .container {
    max-width: 1320px;
}

/* 表单、报告、历史记录页面卡片略微增强层次 */
.report-section,
.form-card,
.chart-shell,
.table-wrap,
.auth-card,
.empty-state {
    border-radius: 18px !important;
}

/* 小屏幕适配 */
@media (max-width: 1200px) {
    .hero-v5,
    .workflow-v5,
    .quick-route-grid-v5,
    .module-board-v5 {
        grid-template-columns: 1fr !important;
    }

    .workflow-card-v5:not(:last-child)::after {
        content: "↓";
        right: 50%;
        top: auto;
        bottom: -28px;
        transform: translateX(50%);
    }

    .console-next-v5 {
        flex-direction: column;
        align-items: flex-start;
    }

    .report-grid .report-section:nth-child(2) {
        grid-row: auto;
    }
}

@media (max-width: 768px) {
    .console-data-grid-v5 {
        grid-template-columns: 1fr;
    }

    .workflow-card-v5 {
        min-height: auto;
    }
}

/* ===== UI V5 布局修复 END ===== */
'''

css_path.write_text(old_css + "\n\n" + start + "\n" + v5_css + "\n" + end, encoding="utf-8")

print("UI v5 修复完成！")
print("已修复：导航高亮、首页右侧留白、平台路线排版、报告页卡片留白。")
print("下一步运行：py app.py")