from pathlib import Path

BASE = Path.cwd()

img_dir = BASE / "static" / "img"
img_dir.mkdir(parents=True, exist_ok=True)

# 本地生成几张“半导体/实验台/流程图”风格 SVG，避免依赖网络图片
svg_files = {
    "wafer_panel.svg": r'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">
<defs>
<linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
<stop stop-color="#1d3b27"/><stop offset="0.45" stop-color="#101416"/><stop offset="1" stop-color="#8bd84f"/>
</linearGradient>
<radialGradient id="r" cx="50%" cy="45%" r="50%">
<stop stop-color="#c7ff68" stop-opacity=".9"/><stop offset=".45" stop-color="#2e7d32" stop-opacity=".55"/><stop offset="1" stop-color="#050806"/>
</radialGradient>
</defs>
<rect width="900" height="520" fill="url(#g)"/>
<circle cx="430" cy="260" r="175" fill="url(#r)" opacity=".85"/>
<g stroke="#baff55" stroke-opacity=".4" fill="none">
<circle cx="430" cy="260" r="135"/><circle cx="430" cy="260" r="95"/><circle cx="430" cy="260" r="55"/>
<path d="M260 260h340M430 90v340M310 140l250 250M560 140L310 390"/>
</g>
<g fill="#0a0f0b" opacity=".55">
<rect x="70" y="70" width="250" height="95" rx="14"/>
<rect x="580" y="350" width="245" height="88" rx="14"/>
</g>
<g fill="#baff55" font-family="Arial" font-weight="700">
<text x="90" y="112" font-size="30">WAFER TEST</text>
<text x="90" y="142" font-size="18">MOSFET CHARACTERISTIC</text>
<text x="600" y="390" font-size="26">DEVICE DATA</text>
<text x="600" y="418" font-size="16">VGS · VDS · CORNER · TEMP</text>
</g>
<g stroke="#baff55" stroke-width="2" opacity=".8">
<path d="M70 450 C180 380, 250 470, 360 390 S540 340, 650 420 S800 390, 860 330" fill="none"/>
</g>
</svg>''',

    "lab_panel.svg": r'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">
<defs>
<linearGradient id="g" x1="0" x2="1">
<stop stop-color="#050806"/><stop offset=".5" stop-color="#182216"/><stop offset="1" stop-color="#5fb338"/>
</linearGradient>
</defs>
<rect width="900" height="520" fill="url(#g)"/>
<g opacity=".25" stroke="#baff55">
<path d="M0 80h900M0 160h900M0 240h900M0 320h900M0 400h900"/>
<path d="M120 0v520M240 0v520M360 0v520M480 0v520M600 0v520M720 0v520M840 0v520"/>
</g>
<g fill="#101010" stroke="#9eed48" stroke-width="3">
<rect x="95" y="100" width="235" height="145" rx="20"/>
<rect x="370" y="70" width="210" height="225" rx="20"/>
<rect x="620" y="150" width="180" height="240" rx="20"/>
</g>
<g fill="#baff55" font-family="Arial" font-weight="700">
<text x="125" y="150" font-size="28">PARAMETER</text>
<text x="395" y="125" font-size="28">PLOTLY</text>
<text x="645" y="205" font-size="28">REPORT</text>
</g>
<g stroke="#baff55" stroke-width="5" fill="none">
<path d="M330 175h40M580 190h40"/>
<path d="M165 310c90 60 180 60 270 0s180-55 300 0"/>
</g>
<circle cx="165" cy="310" r="13" fill="#ff9d4d"/>
<circle cx="435" cy="310" r="13" fill="#ff9d4d"/>
<circle cx="735" cy="310" r="13" fill="#ff9d4d"/>
</svg>''',

    "flow_panel.svg": r'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">
<rect width="900" height="520" fill="#0c1010"/>
<defs>
<linearGradient id="box" x1="0" x2="1" y1="0" y2="1">
<stop stop-color="#baff55"/><stop offset="1" stop-color="#4f8f32"/>
</linearGradient>
</defs>
<g transform="translate(120,80)">
<g fill="url(#box)" stroke="#d8ff8c" stroke-width="3">
<path d="M0 80 L100 20 L220 80 L120 145 Z"/>
<path d="M265 45 L390 0 L510 65 L380 125 Z"/>
<path d="M70 250 L200 180 L345 250 L210 330 Z"/>
<path d="M430 250 L565 175 L710 245 L575 330 Z"/>
</g>
<g stroke="#baff55" stroke-width="5" fill="none" stroke-dasharray="10 10">
<path d="M220 85 C260 90 285 83 320 65"/>
<path d="M250 250 C330 210 410 225 485 250"/>
<path d="M160 155 C170 190 170 210 160 240"/>
<path d="M505 115 C540 165 560 190 575 230"/>
</g>
<g fill="#111">
<rect x="35" y="70" width="70" height="40" rx="8"/>
<rect x="320" y="48" width="80" height="45" rx="8"/>
<rect x="160" y="240" width="90" height="45" rx="8"/>
<rect x="530" y="240" width="90" height="45" rx="8"/>
</g>
<g font-family="Arial" font-weight="700" fill="#101010">
<text x="30" y="20" font-size="24">01</text>
<text x="295" y="-10" font-size="24">02</text>
<text x="100" y="180" font-size="24">03</text>
<text x="500" y="175" font-size="24">04</text>
</g>
</g>
<g fill="#baff55" font-family="Arial" font-weight="700">
<text x="40" y="470" font-size="32">FLOW MAPPING</text>
<text x="320" y="470" font-size="18">INPUT → SIMULATION → CHART → REPORT → HISTORY</text>
</g>
</svg>'''
}

for name, content in svg_files.items():
    (img_dir / name).write_text(content, encoding="utf-8")


index_html = r'''{% extends "base.html" %}
{% block title %}首页 - 半导体器件仿真分析平台{% endblock %}

{% block content %}
<section class="poster-home">
    <div class="container">

        <div class="poster-hero">
            <div class="poster-title-block">
                <div class="checker-strip"></div>
                <div class="poster-label">MOSFET DEVICE INSIGHT</div>
                <h1>半导体器件<br>仿真分析平台</h1>
                <p>
                    输入器件参数，系统自动计算工作区、电流结果，生成交互式曲线，
                    并支持工艺角、温度漂移、报告导出与历史记录管理。
                </p>

                <div class="clear-entry-row">
                    <a class="poster-main-btn" href="{{ url_for('simulate') }}">
                        ① 开始器件仿真
                    </a>
                    <a class="poster-main-btn secondary" href="{{ url_for('compare') }}">
                        ② 工艺角/温度对比
                    </a>
                    {% if current_user %}
                    <a class="poster-main-btn secondary" href="{{ url_for('history') }}">
                        ③ 查看历史记录
                    </a>
                    {% else %}
                    <a class="poster-main-btn secondary" href="{{ url_for('login') }}">
                        ③ 登录保存记录
                    </a>
                    {% endif %}
                </div>
            </div>

            <div class="poster-collage">
                <div class="collage-img large">
                    <img src="{{ url_for('static', filename='img/wafer_panel.svg') }}" alt="wafer">
                    <span>DEVICE CHARACTERISTIC</span>
                </div>
                <div class="collage-note">
                    <strong>用户可以从这里开始：</strong>
                    <p>首页入口已经按操作顺序排列：先仿真，再对比，最后保存和导出结果。</p>
                </div>
            </div>
        </div>

        <div class="poster-grid">

            <div class="poster-card route-card green-card">
                <div class="card-number">01</div>
                <h3>器件仿真</h3>
                <p>输入 Vgs、Vds、Vth、W/L、μ、Cox、温度和工艺角，得到当前工作区、电流结果和两类曲线。</p>
                <a href="{{ url_for('simulate') }}">进入仿真页面 →</a>
            </div>

            <div class="poster-card route-card">
                <div class="card-number">02</div>
                <h3>对比分析</h3>
                <p>比较 TT、FF、SS 三种工艺角，以及不同温度下的 Id-Vds 曲线变化。</p>
                <a href="{{ url_for('compare') }}">查看对比分析 →</a>
            </div>

            <div class="poster-card route-card">
                <div class="card-number">03</div>
                <h3>智能报告</h3>
                <p>系统根据最近一次仿真结果生成结构化分析报告，方便复制到实验记录或课程材料中。</p>
                <a href="{{ url_for('report') }}">查看分析报告 →</a>
            </div>

            <div class="poster-card route-card">
                <div class="card-number">04</div>
                <h3>历史记录</h3>
                <p>登录后系统会自动保存每次仿真结果，支持查看详情、导出 CSV 和删除记录。</p>
                <a href="{{ url_for('history') }}">管理历史记录 →</a>
            </div>

        </div>

        <div class="poster-section-title">
            <span>PLATFORM MAP</span>
            <h2>平台使用路线</h2>
        </div>

        <div class="flow-board">
            <div class="flow-image">
                <img src="{{ url_for('static', filename='img/flow_panel.svg') }}" alt="flow mapping">
            </div>
            <div class="flow-text">
                <div class="flow-step-block">
                    <span>01</span>
                    <h4>输入参数</h4>
                    <p>设置器件电压、阈值电压、宽长比、温度和工艺角。</p>
                </div>
                <div class="flow-step-block">
                    <span>02</span>
                    <h4>运行仿真</h4>
                    <p>后端调用 MOSFET 简化模型，计算漏极电流并判断工作区。</p>
                </div>
                <div class="flow-step-block">
                    <span>03</span>
                    <h4>查看结果</h4>
                    <p>通过 Plotly 生成 Id-Vds 和 Id-Vgs 交互式曲线。</p>
                </div>
                <div class="flow-step-block">
                    <span>04</span>
                    <h4>报告与导出</h4>
                    <p>生成分析报告，登录用户还可保存历史记录并导出 CSV。</p>
                </div>
            </div>
        </div>

        <div class="poster-section-title">
            <span>FEATURE PANELS</span>
            <h2>核心功能模块</h2>
        </div>

        <div class="feature-poster-board">
            <div class="feature-photo">
                <img src="{{ url_for('static', filename='img/lab_panel.svg') }}" alt="lab">
            </div>

            <div class="feature-detail-list">
                <div class="detail-chip">参数化仿真</div>
                <div class="detail-chip">Id-Vds / Id-Vgs 曲线</div>
                <div class="detail-chip">TT / FF / SS 工艺角</div>
                <div class="detail-chip">温度漂移分析</div>
                <div class="detail-chip">智能分析报告</div>
                <div class="detail-chip">SQLite 历史记录</div>
                <div class="detail-chip">CSV 数据导出</div>
                <div class="detail-chip">用户账号系统</div>
            </div>
        </div>

        <div class="poster-section-title">
            <span>SCENARIOS</span>
            <h2>适用场景</h2>
        </div>

        <div class="scenario-poster-grid">
            <div class="scenario-poster">
                <h4>半导体课程学习</h4>
                <p>用可视化曲线理解器件工作区和参数变化趋势。</p>
            </div>
            <div class="scenario-poster">
                <h4>电路设计前期分析</h4>
                <p>快速观察器件在不同工艺角、温度下的性能差异。</p>
            </div>
            <div class="scenario-poster">
                <h4>Python 可视化实践</h4>
                <p>把 Flask、SQLite、Plotly 和模型计算整合为完整系统。</p>
            </div>
        </div>

    </div>
</section>
{% endblock %}
'''

(BASE / "templates" / "index.html").write_text(index_html, encoding="utf-8")


css_path = BASE / "static" / "css" / "style.css"
old_css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""

start = "/* ===== 首页 v3 拼贴展板风格 START ===== */"
end = "/* ===== 首页 v3 拼贴展板风格 END ===== */"

if start in old_css and end in old_css:
    before = old_css.split(start)[0]
    after = old_css.split(end)[1]
    old_css = before + after

new_css = r'''
/* ===== 首页 v3 拼贴展板风格 START ===== */

.poster-home {
    padding: 28px 0 60px;
    background:
        radial-gradient(circle at 20% 10%, rgba(167, 255, 77, 0.14), transparent 28%),
        radial-gradient(circle at 80% 30%, rgba(55, 146, 68, 0.13), transparent 30%),
        linear-gradient(180deg, #09240d 0%, #06110b 42%, #08150d 100%);
    min-height: calc(100vh - 120px);
}

.poster-home .container {
    max-width: 1320px;
}

.poster-hero {
    display: grid;
    grid-template-columns: 0.92fr 1.08fr;
    gap: 18px;
    align-items: stretch;
    margin-bottom: 20px;
}

.poster-title-block,
.poster-card,
.flow-board,
.feature-poster-board,
.scenario-poster {
    background: #101313;
    border: 1px solid rgba(186, 255, 85, 0.28);
    box-shadow: 0 18px 45px rgba(0, 0, 0, 0.34);
    position: relative;
    overflow: hidden;
}

.poster-title-block {
    padding: 38px;
    min-height: 440px;
}

.checker-strip {
    height: 18px;
    width: 280px;
    margin-bottom: 26px;
    background:
        linear-gradient(45deg, #baff55 25%, transparent 25%) 0 0 / 18px 18px,
        linear-gradient(45deg, transparent 75%, #baff55 75%) 0 0 / 18px 18px,
        linear-gradient(45deg, transparent 75%, #baff55 75%) 9px 9px / 18px 18px,
        linear-gradient(45deg, #baff55 25%, transparent 25%) 9px 9px / 18px 18px;
    opacity: .9;
}

.poster-label {
    display: inline-flex;
    background: #baff55;
    color: #07110a;
    font-weight: 900;
    letter-spacing: .08em;
    padding: 8px 14px;
    transform: rotate(-2deg);
    margin-bottom: 22px;
}

.poster-title-block h1 {
    font-size: clamp(44px, 6vw, 76px);
    line-height: .98;
    font-weight: 900;
    color: #f3ffe8;
    margin: 0 0 22px;
    letter-spacing: -0.06em;
}

.poster-title-block p {
    color: #cfe3c6;
    line-height: 1.9;
    font-size: 17px;
    max-width: 620px;
}

.clear-entry-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 30px;
}

.poster-main-btn {
    background: #baff55;
    color: #07110a;
    font-weight: 900;
    border-radius: 0;
    padding: 13px 18px;
    border: 2px solid #baff55;
    box-shadow: 6px 6px 0 #254b1d;
    transition: .18s ease;
}

.poster-main-btn.secondary {
    background: transparent;
    color: #dfffba;
}

.poster-main-btn:hover {
    transform: translate(-2px, -2px);
    box-shadow: 9px 9px 0 #254b1d;
    color: #07110a;
    background: #baff55;
}

.poster-collage {
    display: grid;
    grid-template-rows: 1fr auto;
    gap: 12px;
}

.collage-img {
    background: #101313;
    border: 1px solid rgba(186,255,85,.26);
    position: relative;
    overflow: hidden;
    min-height: 340px;
}

.collage-img img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: contrast(1.08) saturate(1.05);
}

.collage-img span {
    position: absolute;
    left: 22px;
    bottom: 22px;
    background: #baff55;
    color: #07110a;
    font-weight: 900;
    padding: 8px 12px;
    letter-spacing: .06em;
}

.collage-note {
    background: #161a17;
    border-left: 8px solid #baff55;
    padding: 18px 22px;
    color: #dbeccd;
}

.collage-note p {
    margin: 8px 0 0;
    color: #adc69f;
}

.poster-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin: 20px 0 32px;
}

.poster-card {
    min-height: 250px;
    padding: 24px;
}

.poster-card::after,
.flow-board::after,
.feature-poster-board::after,
.scenario-poster::after {
    content: "";
    position: absolute;
    right: -30px;
    bottom: -30px;
    width: 130px;
    height: 130px;
    background: rgba(186,255,85,.12);
    border-radius: 50%;
}

.green-card {
    background: #baff55;
    color: #07110a;
}

.green-card h3,
.green-card p,
.green-card a,
.green-card .card-number {
    color: #07110a !important;
}

.card-number {
    font-size: 42px;
    line-height: 1;
    color: #baff55;
    font-weight: 900;
    margin-bottom: 22px;
}

.poster-card h3 {
    color: #f3ffe8;
    font-size: 26px;
    font-weight: 900;
    margin-bottom: 14px;
}

.poster-card p {
    color: #b4c9aa;
    line-height: 1.75;
    font-size: 15px;
}

.poster-card a {
    color: #baff55;
    font-weight: 900;
    display: inline-block;
    margin-top: 12px;
}

.poster-section-title {
    margin: 32px 0 16px;
    display: flex;
    align-items: end;
    justify-content: space-between;
    gap: 16px;
    border-top: 1px solid rgba(186,255,85,.28);
    padding-top: 18px;
}

.poster-section-title span {
    color: #baff55;
    font-weight: 900;
    letter-spacing: .16em;
}

.poster-section-title h2 {
    color: #f3ffe8;
    font-size: 34px;
    font-weight: 900;
    margin: 0;
}

.flow-board {
    display: grid;
    grid-template-columns: 1fr .82fr;
    gap: 0;
}

.flow-image {
    min-height: 420px;
}

.flow-image img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.flow-text {
    padding: 24px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    background: #111511;
}

.flow-step-block {
    border: 1px solid rgba(186,255,85,.22);
    padding: 18px;
    background: rgba(186,255,85,.05);
}

.flow-step-block span {
    color: #baff55;
    font-size: 30px;
    font-weight: 900;
}

.flow-step-block h4 {
    color: #f3ffe8;
    font-weight: 900;
    margin: 8px 0;
}

.flow-step-block p {
    color: #adc69f;
    margin: 0;
    line-height: 1.7;
}

.feature-poster-board {
    display: grid;
    grid-template-columns: 1.08fr .92fr;
    gap: 0;
}

.feature-photo {
    min-height: 390px;
}

.feature-photo img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.feature-detail-list {
    padding: 30px;
    display: grid;
    align-content: center;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
}

.detail-chip {
    background: rgba(186,255,85,.12);
    border: 1px solid rgba(186,255,85,.28);
    color: #eaffd6;
    font-weight: 800;
    padding: 15px 16px;
    border-radius: 999px;
}

.scenario-poster-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
}

.scenario-poster {
    padding: 28px;
    min-height: 190px;
}

.scenario-poster h4 {
    color: #f3ffe8;
    font-size: 24px;
    font-weight: 900;
}

.scenario-poster p {
    color: #adc69f;
    line-height: 1.8;
}

@media (max-width: 1100px) {
    .poster-hero,
    .poster-grid,
    .flow-board,
    .feature-poster-board,
    .scenario-poster-grid {
        grid-template-columns: 1fr;
    }

    .poster-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .flow-text,
    .feature-detail-list {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 720px) {
    .poster-grid {
        grid-template-columns: 1fr;
    }

    .poster-title-block {
        padding: 24px;
    }

    .poster-section-title {
        align-items: flex-start;
        flex-direction: column;
    }
}

/* ===== 首页 v3 拼贴展板风格 END ===== */
'''

css_path.write_text(old_css + "\n\n" + start + new_css + end, encoding="utf-8")

print("首页视觉升级完成！")
print("已完成：入口更清晰、首页更像黑绿拼贴展板、加入本地素材图。")
print("下一步运行：py app.py")