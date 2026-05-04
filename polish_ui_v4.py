from pathlib import Path

BASE = Path.cwd()

# 1. 重写 base.html：导航栏加图标，入口更明显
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

<nav class="site-nav nav-v4">
    <div class="container nav-shell nav-shell-v4">
        <a class="brand-mark brand-v4" href="{{ url_for('index') }}">
            <span class="brand-icon"><i class="bi bi-motherboard"></i></span>
            <span>
                <strong>半导体器件仿真分析平台</strong>
                <small>Device Simulation Console</small>
            </span>
        </a>

        <div class="nav-links nav-links-v4">
            <a href="{{ url_for('index') }}"><i class="bi bi-house-door"></i> 首页</a>
            <a class="nav-emphasis" href="{{ url_for('simulate') }}"><i class="bi bi-play-circle"></i> 器件仿真</a>
            <a href="{{ url_for('compare') }}"><i class="bi bi-diagram-3"></i> 对比分析</a>
            <a href="{{ url_for('report') }}"><i class="bi bi-file-earmark-text"></i> 分析报告</a>
            <a href="{{ url_for('history') }}"><i class="bi bi-clock-history"></i> 历史记录</a>
            <a href="{{ url_for('about') }}"><i class="bi bi-info-circle"></i> 项目说明</a>
        </div>

        <div class="nav-user">
            {% if current_user %}
                <span class="user-chip"><i class="bi bi-person-circle"></i> {{ current_user.username }}</span>
                <a class="nav-btn ghost" href="{{ url_for('logout') }}"><i class="bi bi-box-arrow-right"></i> 退出</a>
            {% else %}
                <a class="nav-btn ghost" href="{{ url_for('login') }}"><i class="bi bi-box-arrow-in-right"></i> 登录</a>
                <a class="nav-btn solid" href="{{ url_for('register') }}"><i class="bi bi-person-plus"></i> 注册</a>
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


# 2. 重写首页：去掉球形图，改为芯片/电路控制台风格，按钮更清晰
index_html = r'''{% extends "base.html" %}
{% block title %}首页 - 半导体器件仿真分析平台{% endblock %}

{% block content %}
<section class="home-v4">
    <div class="container">

        <div class="hero-v4">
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

            <div class="chip-console-v4">
                <div class="console-top-v4">
                    <span>DEVICE CONSOLE</span>
                    <span>ONLINE</span>
                </div>

                <div class="chip-board">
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

                <div class="console-data-grid">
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
            </div>
        </div>

        <div class="section-title-v4">
            <span>QUICK ACCESS</span>
            <h2>常用功能入口</h2>
        </div>

        <div class="quick-route-grid">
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

        <div class="workflow-v4">
            <div class="workflow-line"></div>

            <div class="workflow-node">
                <div class="node-icon"><i class="bi bi-pencil-square"></i></div>
                <span>01</span>
                <h4>输入参数</h4>
                <p>设置 Vgs、Vds、Vth、W/L、μ、Cox、温度和工艺角。</p>
            </div>

            <div class="workflow-arrow"><i class="bi bi-arrow-right"></i></div>

            <div class="workflow-node">
                <div class="node-icon"><i class="bi bi-cpu"></i></div>
                <span>02</span>
                <h4>运行仿真</h4>
                <p>调用 MOSFET 简化模型，计算漏极电流并判断工作区。</p>
            </div>

            <div class="workflow-arrow"><i class="bi bi-arrow-right"></i></div>

            <div class="workflow-node">
                <div class="node-icon"><i class="bi bi-graph-up-arrow"></i></div>
                <span>03</span>
                <h4>查看曲线</h4>
                <p>通过 Plotly 生成 Id-Vds 和 Id-Vgs 交互式曲线。</p>
            </div>

            <div class="workflow-arrow"><i class="bi bi-arrow-right"></i></div>

            <div class="workflow-node">
                <div class="node-icon"><i class="bi bi-file-earmark-bar-graph"></i></div>
                <span>04</span>
                <h4>报告导出</h4>
                <p>生成分析报告，支持 CSV 数据导出。</p>
            </div>

            <div class="workflow-arrow"><i class="bi bi-arrow-right"></i></div>

            <div class="workflow-node">
                <div class="node-icon"><i class="bi bi-database-check"></i></div>
                <span>05</span>
                <h4>历史保存</h4>
                <p>登录用户可自动保存仿真历史并查看详情。</p>
            </div>
        </div>

        <div class="section-title-v4">
            <span>MODULES</span>
            <h2>平台能力模块</h2>
        </div>

        <div class="module-board-v4">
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


# 3. 追加统一全站 v4 CSS，覆盖之前蓝色/球形/展板旧样式
css_path = BASE / "static" / "css" / "style.css"
old_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

start = "/* ===== UI V4 全站统一修正版 START ===== */"
end = "/* ===== UI V4 全站统一修正版 END ===== */"

if start in old_css and end in old_css:
    before = old_css.split(start)[0]
    after = old_css.split(end)[1]
    old_css = before + after

v4_css = r'''
/* ===== UI V4 全站统一修正版 START ===== */

:root {
    --bg: #061109;
    --bg-soft: #0d1710;
    --panel: #101514;
    --panel-2: #151d17;
    --line: rgba(186, 255, 85, 0.28);
    --text: #f0ffe7;
    --muted: #abc49e;
    --green: #baff55;
    --green-2: #76c33b;
    --orange: #ffb24a;
    --shadow: 0 18px 48px rgba(0, 0, 0, 0.38);
}

html, body {
    background:
        radial-gradient(circle at 12% 8%, rgba(186, 255, 85, 0.12), transparent 26%),
        radial-gradient(circle at 88% 16%, rgba(80, 160, 60, 0.16), transparent 28%),
        linear-gradient(180deg, #07110a 0%, #030705 100%) !important;
    color: var(--text) !important;
}

.page-noise {
    background-image:
        linear-gradient(rgba(186, 255, 85, 0.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(186, 255, 85, 0.045) 1px, transparent 1px) !important;
    background-size: 32px 32px !important;
    opacity: 0.13 !important;
}

.nav-v4 {
    padding-top: 20px;
}

.nav-shell-v4 {
    border-radius: 28px !important;
    border: 1px solid rgba(186, 255, 85, 0.26) !important;
    background:
        linear-gradient(90deg, rgba(12, 19, 15, 0.96), rgba(12, 28, 18, 0.94)) !important;
}

.brand-v4 .brand-icon {
    background: rgba(186, 255, 85, 0.12) !important;
    border-color: rgba(186, 255, 85, 0.38) !important;
    color: var(--green) !important;
}

.brand-v4 strong {
    color: var(--text) !important;
}

.brand-v4 small {
    color: var(--muted) !important;
}

.nav-links-v4 a {
    display: inline-flex !important;
    align-items: center;
    gap: 6px;
    color: #d7ebcf !important;
    padding: 8px 10px;
    border-radius: 999px;
    border: 1px solid transparent;
}

.nav-links-v4 a:hover {
    color: #07110a !important;
    background: var(--green);
    border-color: var(--green);
}

.nav-links-v4 .nav-emphasis {
    color: var(--green) !important;
    border-color: rgba(186, 255, 85, 0.28);
    background: rgba(186, 255, 85, 0.08);
}

.nav-btn.solid,
.action-btn.primary {
    background: var(--green) !important;
    color: #07110a !important;
}

.nav-btn.ghost,
.action-btn.secondary {
    border-color: rgba(186, 255, 85, 0.24) !important;
    color: var(--text) !important;
}

.user-chip {
    background: rgba(186, 255, 85, 0.10) !important;
    border-color: rgba(186, 255, 85, 0.28) !important;
    color: var(--green) !important;
}

/* 首页 v4 */

.home-v4 {
    padding: 34px 0 70px;
}

.home-v4 .container {
    max-width: 1320px;
}

.hero-v4 {
    display: grid;
    grid-template-columns: 0.95fr 1.05fr;
    gap: 18px;
    margin-bottom: 22px;
}

.hero-copy-v4,
.chip-console-v4,
.quick-route-card,
.workflow-v4,
.module-board-v4 {
    background: #101514;
    border: 1px solid var(--line);
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
}

.hero-copy-v4 {
    padding: 38px;
    min-height: 460px;
}

.checker-strip-v4 {
    width: 280px;
    height: 18px;
    margin-bottom: 24px;
    background:
        linear-gradient(45deg, var(--green) 25%, transparent 25%) 0 0 / 18px 18px,
        linear-gradient(45deg, transparent 75%, var(--green) 75%) 0 0 / 18px 18px,
        linear-gradient(45deg, transparent 75%, var(--green) 75%) 9px 9px / 18px 18px,
        linear-gradient(45deg, var(--green) 25%, transparent 25%) 9px 9px / 18px 18px;
}

.poster-label-v4 {
    display: inline-flex;
    background: var(--green);
    color: #07110a;
    font-weight: 900;
    letter-spacing: .08em;
    padding: 8px 14px;
    margin-bottom: 22px;
    transform: rotate(-2deg);
}

.hero-copy-v4 h1 {
    color: var(--text);
    font-size: clamp(46px, 6vw, 78px);
    line-height: .98;
    font-weight: 900;
    letter-spacing: -0.06em;
    margin: 0 0 20px;
}

.hero-desc-v4 {
    color: #d7ebcf;
    line-height: 1.9;
    font-size: 17px;
    max-width: 660px;
}

.primary-entry-panel {
    display: grid;
    gap: 12px;
    margin-top: 28px;
}

.entry-button {
    display: flex;
    align-items: center;
    gap: 16px;
    color: var(--text);
    padding: 16px 18px;
    border: 1px solid rgba(186, 255, 85, 0.30);
    background: rgba(186, 255, 85, 0.06);
    transition: .18s ease;
}

.entry-button i {
    width: 46px;
    height: 46px;
    display: grid;
    place-items: center;
    background: rgba(186, 255, 85, 0.12);
    color: var(--green);
    font-size: 24px;
    border: 1px solid rgba(186, 255, 85, 0.25);
}

.entry-button strong {
    display: block;
    color: var(--text);
    font-size: 18px;
}

.entry-button small {
    display: block;
    color: var(--muted);
    margin-top: 4px;
}

.entry-button.main {
    background: var(--green);
    color: #07110a;
    box-shadow: 7px 7px 0 #284b1c;
}

.entry-button.main strong,
.entry-button.main small {
    color: #07110a;
}

.entry-button.main i {
    background: #07110a;
    color: var(--green);
}

.entry-button:hover {
    transform: translate(-2px, -2px);
    box-shadow: 7px 7px 0 #284b1c;
}

.chip-console-v4 {
    padding: 24px;
    min-height: 460px;
}

.console-top-v4 {
    display: flex;
    justify-content: space-between;
    color: var(--green);
    font-weight: 900;
    letter-spacing: .1em;
    margin-bottom: 18px;
}

.chip-board {
    min-height: 300px;
    background:
        linear-gradient(90deg, rgba(186,255,85,.07) 1px, transparent 1px),
        linear-gradient(rgba(186,255,85,.07) 1px, transparent 1px),
        radial-gradient(circle at 50% 50%, rgba(186,255,85,.18), transparent 36%),
        #07100a;
    background-size: 32px 32px, 32px 32px, auto, auto;
    border: 1px solid rgba(186,255,85,.24);
    display: grid;
    place-items: center;
}

.chip-center {
    width: 260px;
    height: 220px;
    position: relative;
}

.chip-core {
    width: 150px;
    height: 118px;
    background: #111;
    border: 3px solid var(--green);
    position: absolute;
    left: 55px;
    top: 50px;
    display: grid;
    place-items: center;
    color: var(--green);
    box-shadow: 0 0 40px rgba(186,255,85,.24);
}

.chip-core i {
    font-size: 48px;
}

.chip-core span {
    font-weight: 900;
    font-size: 14px;
    letter-spacing: .12em;
}

.pin-row,
.pin-col {
    position: absolute;
}

.pin-row {
    left: 44px;
    width: 172px;
    height: 14px;
    background: repeating-linear-gradient(90deg, var(--green) 0 8px, transparent 8px 18px);
}

.pin-row.top {
    top: 28px;
}

.pin-row.bottom {
    bottom: 28px;
}

.pin-col {
    top: 38px;
    width: 14px;
    height: 150px;
    background: repeating-linear-gradient(0deg, var(--green) 0 8px, transparent 8px 18px);
}

.pin-col.left {
    left: 22px;
}

.pin-col.right {
    right: 22px;
}

.trace {
    position: absolute;
    background: var(--green);
    opacity: .8;
}

.trace.t1 { width: 90px; height: 3px; left: -20px; top: 70px; }
.trace.t2 { width: 90px; height: 3px; right: -20px; top: 140px; }
.trace.t3 { width: 3px; height: 70px; left: 90px; top: -10px; }
.trace.t4 { width: 3px; height: 70px; right: 80px; bottom: -8px; }

.console-data-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 16px;
}

.console-data-grid div {
    padding: 14px;
    background: rgba(186,255,85,.06);
    border: 1px solid rgba(186,255,85,.18);
}

.console-data-grid label {
    display: block;
    color: var(--muted);
    font-size: 12px;
}

.console-data-grid strong {
    color: var(--text);
}

.section-title-v4 {
    margin: 34px 0 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-top: 1px solid rgba(186,255,85,.28);
    padding-top: 18px;
}

.section-title-v4 span {
    color: var(--green);
    font-weight: 900;
    letter-spacing: .16em;
}

.section-title-v4 h2 {
    color: var(--text);
    font-weight: 900;
    margin: 0;
    font-size: 36px;
}

.quick-route-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
}

.quick-route-card {
    display: block;
    padding: 26px;
    color: var(--text);
    min-height: 300px;
    transition: .18s ease;
}

.quick-route-card:hover {
    transform: translateY(-5px);
    color: var(--text);
    border-color: var(--green);
}

.quick-route-card.highlight {
    background: var(--green);
    color: #07110a;
}

.quick-route-card.highlight h3,
.quick-route-card.highlight p,
.quick-route-card.highlight strong,
.quick-route-card.highlight .route-index,
.quick-route-card.highlight i {
    color: #07110a;
}

.route-index {
    color: var(--green);
    font-size: 42px;
    font-weight: 900;
}

.quick-route-card i {
    font-size: 36px;
    color: var(--green);
    margin: 14px 0;
}

.quick-route-card h3 {
    font-size: 26px;
    font-weight: 900;
    color: var(--text);
}

.quick-route-card p {
    color: var(--muted);
    line-height: 1.75;
}

.quick-route-card strong {
    color: var(--green);
}

.workflow-v4 {
    padding: 24px;
    display: grid;
    grid-template-columns: 1fr 60px 1fr 60px 1fr 60px 1fr 60px 1fr;
    align-items: stretch;
    gap: 10px;
}

.workflow-node {
    background: rgba(186,255,85,.06);
    border: 1px solid rgba(186,255,85,.20);
    padding: 20px;
    min-height: 240px;
}

.node-icon {
    width: 54px;
    height: 54px;
    display: grid;
    place-items: center;
    background: var(--green);
    color: #07110a;
    font-size: 26px;
    margin-bottom: 16px;
}

.workflow-node span {
    color: var(--green);
    font-size: 28px;
    font-weight: 900;
}

.workflow-node h4 {
    color: var(--text);
    font-size: 23px;
    font-weight: 900;
    margin: 10px 0;
}

.workflow-node p {
    color: var(--muted);
    line-height: 1.75;
}

.workflow-arrow {
    display: grid;
    place-items: center;
    color: var(--green);
    font-size: 34px;
}

.module-board-v4 {
    display: grid;
    grid-template-columns: .85fr 1.15fr;
    gap: 20px;
    padding: 30px;
}

.module-left-v4 h3 {
    color: var(--text);
    font-size: 32px;
    font-weight: 900;
}

.module-left-v4 p {
    color: var(--muted);
    line-height: 1.9;
}

.module-tags-v4 {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}

.module-tags-v4 span {
    display: inline-flex;
    padding: 12px 16px;
    border-radius: 999px;
    background: rgba(186,255,85,.10);
    color: #eaffd6;
    border: 1px solid rgba(186,255,85,.28);
    font-weight: 800;
}

/* 统一其他页面，让它们不再偏蓝 */

.panel-cut,
.feature-card,
.flow-step,
.scenario-card,
.tech-list,
.form-card,
.formula-card,
.sample-card,
.metric-card,
.chart-shell,
.analysis-list,
.compare-summary,
.report-section,
.auth-card,
.table-wrap,
.empty-state {
    background: #101514 !important;
    border: 1px solid rgba(186,255,85,.25) !important;
    box-shadow: var(--shadow) !important;
}

.page-head h1,
.section-head h2,
.auth-card h1,
.form-card h4,
.formula-card h4,
.sample-card h4,
.chart-shell h4,
.analysis-list h4,
.compare-summary h4,
.report-section h4 {
    color: var(--text) !important;
}

.page-head p,
.feature-card p,
.flow-step p,
.scenario-card p,
.report-section p,
.empty-state p,
.muted-note,
.sample-item p,
.analysis-list li {
    color: var(--muted) !important;
}

.eyebrow,
.section-kicker,
.mono-tag {
    color: var(--green) !important;
    border-color: rgba(186,255,85,.28) !important;
    background: rgba(186,255,85,.08) !important;
}

.icon-box,
.node-icon {
    background: var(--green) !important;
    color: #07110a !important;
}

.metric-card strong,
.big-number,
.empty-state i,
.feature-icon {
    color: var(--green) !important;
}

.region-linear,
.region-sat {
    background: rgba(186,255,85,.16) !important;
    color: var(--green) !important;
    border-color: rgba(186,255,85,.30) !important;
}

.form-card input,
.form-card select,
.auth-form input {
    background: #0a100c !important;
    border-color: rgba(186,255,85,.22) !important;
    color: var(--text) !important;
}

.form-card input:focus,
.form-card select:focus,
.auth-form input:focus {
    border-color: var(--green) !important;
    box-shadow: 0 0 0 3px rgba(186,255,85,.12) !important;
}

.sample-btn {
    border-color: rgba(186,255,85,.30) !important;
    background: rgba(186,255,85,.10) !important;
    color: var(--green) !important;
}

.chart-box {
    background: #fff !important;
}

.history-table th,
.history-table td {
    border-bottom-color: rgba(186,255,85,.14) !important;
}

.history-table th {
    color: #e3ffd0 !important;
}

.table-actions a,
.table-actions button {
    border-color: rgba(186,255,85,.22) !important;
    background: rgba(186,255,85,.08) !important;
    color: var(--text) !important;
}

.site-footer,
.footer-shell {
    color: var(--muted) !important;
}

@media (max-width: 1200px) {
    .hero-v4,
    .quick-route-grid,
    .workflow-v4,
    .module-board-v4 {
        grid-template-columns: 1fr;
    }

    .workflow-arrow {
        transform: rotate(90deg);
        min-height: 40px;
    }

    .nav-shell-v4 {
        border-radius: 24px !important;
    }
}

@media (max-width: 768px) {
    .hero-copy-v4 {
        padding: 24px;
    }

    .hero-copy-v4 h1 {
        font-size: 42px;
    }

    .section-title-v4 {
        flex-direction: column;
        align-items: flex-start;
    }

    .console-data-grid {
        grid-template-columns: 1fr;
    }
}

/* ===== UI V4 全站统一修正版 END ===== */
'''

css_path.write_text(old_css + "\n\n" + start + "\n" + v4_css + "\n" + end, encoding="utf-8")

print("UI v4 修正完成！")
print("已完成：全站黑绿统一、首页入口增强、去除球形图、路线图改为对应流程。")
print("下一步运行：py app.py")