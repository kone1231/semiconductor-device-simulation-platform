from pathlib import Path

BASE = Path.cwd()

files = {
    "requirements.txt": """Flask==3.0.3
numpy==1.26.4
pandas==2.2.2
plotly==5.22.0
""",

    "app.py": r'''# app.py
# 半导体元器件特性分析与交互式可视化系统
# Flask 后端主程序：负责页面路由、接收表单、调用仿真模型、返回结果

from flask import Flask, render_template, request, send_file, redirect, url_for
import json
from pathlib import Path
from models.mosfet_model import DeviceParameter, MOSFETModel
from services.simulator import SimulationEngine
from services.report_generator import ReportGenerator
from services.exporter import DataExporter

app = Flask(__name__)
app.secret_key = "semiconductor_demo_secret_key"

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.json"


def save_history(data):
    """保存最近一次仿真结果，便于报告页和导出功能使用。"""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_history():
    """读取最近一次仿真结果。"""
    if not HISTORY_FILE.exists():
        return None
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_float(name, default):
    """从表单中读取浮点数，输入异常时使用默认值。"""
    try:
        return float(request.form.get(name, default))
    except ValueError:
        return default


def build_parameter_from_form():
    """根据页面表单创建器件参数对象。"""
    return DeviceParameter(
        vgs=get_float("vgs", 1.8),
        vds=get_float("vds", 1.8),
        vth=get_float("vth", 0.7),
        w_l=get_float("w_l", 10),
        mu=get_float("mu", 450),
        cox=get_float("cox", 0.345),
        lam=get_float("lam", 0.02),
        temperature=get_float("temperature", 25),
        corner=request.form.get("corner", "TT")
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/simulate", methods=["GET", "POST"])
def simulate():
    param = DeviceParameter()
    result = None
    id_vds_chart = None
    id_vgs_chart = None

    if request.method == "POST":
        param = build_parameter_from_form()
        model = MOSFETModel(param)
        engine = SimulationEngine(model)

        result = model.calculate_point()
        id_vds_chart = engine.make_id_vds_chart()
        id_vgs_chart = engine.make_id_vgs_chart()

        save_history({
            "param": param.to_dict(),
            "result": result,
            "curve_data": engine.generate_id_vds_data()
        })

    return render_template(
        "simulate.html",
        param=param,
        result=result,
        id_vds_chart=id_vds_chart,
        id_vgs_chart=id_vgs_chart
    )


@app.route("/compare", methods=["GET", "POST"])
def compare():
    param = DeviceParameter()
    corner_chart = None
    temp_chart = None
    analysis = None

    if request.method == "POST":
        param = build_parameter_from_form()
        engine = SimulationEngine(MOSFETModel(param))
        corner_chart = engine.make_corner_compare_chart(param)
        temp_chart = engine.make_temperature_compare_chart(param)
        analysis = ReportGenerator.generate_compare_analysis()

    return render_template(
        "compare.html",
        param=param,
        corner_chart=corner_chart,
        temp_chart=temp_chart,
        analysis=analysis
    )


@app.route("/report")
def report():
    history = load_history()
    if history is None:
        return render_template("report.html", history=None, report_text=None)

    report_text = ReportGenerator.generate_report(history)
    return render_template("report.html", history=history, report_text=report_text)


@app.route("/export_csv")
def export_csv():
    history = load_history()
    if history is None:
        return redirect(url_for("report"))

    csv_path = DataExporter.export_curve_to_csv(history)
    return send_file(csv_path, as_attachment=True, download_name="mosfet_simulation_result.csv")


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
''',

    "models/__init__.py": "",

    "models/mosfet_model.py": r'''# models/mosfet_model.py
# MOSFET 简化 Level-1 模型
# 该模型用于课程项目展示，重点是理解器件工作区和参数变化趋势

from dataclasses import dataclass


@dataclass
class DeviceParameter:
    """保存 MOSFET 器件参数。"""
    vgs: float = 1.8
    vds: float = 1.8
    vth: float = 0.7
    w_l: float = 10
    mu: float = 450          # cm^2 / V·s
    cox: float = 0.345       # uF / cm^2
    lam: float = 0.02
    temperature: float = 25
    corner: str = "TT"

    def to_dict(self):
        return {
            "vgs": self.vgs,
            "vds": self.vds,
            "vth": self.vth,
            "w_l": self.w_l,
            "mu": self.mu,
            "cox": self.cox,
            "lam": self.lam,
            "temperature": self.temperature,
            "corner": self.corner
        }


class MOSFETModel:
    """负责 MOSFET 工作区判断和漏极电流计算。"""

    def __init__(self, param: DeviceParameter):
        self.param = self.apply_corner_and_temperature(param)

    def apply_corner_and_temperature(self, param):
        """根据工艺角和温度修正迁移率、阈值电压。"""
        p = DeviceParameter(**param.to_dict())

        # 工艺角修正
        if p.corner == "FF":
            p.mu *= 1.25
            p.vth -= 0.05
        elif p.corner == "SS":
            p.mu *= 0.75
            p.vth += 0.05

        # 温度修正：温度升高，载流子迁移率下降
        temp_k = p.temperature + 273.15
        p.mu = p.mu * (298.15 / temp_k) ** 1.5

        return p

    def transconductance_k(self):
        """
        计算 k = μ * Cox * W/L
        单位换算：
        μ: cm^2/Vs -> m^2/Vs，需要乘 1e-4
        Cox: μF/cm^2 -> F/m^2，需要乘 1e-2
        """
        mu_si = self.param.mu * 1e-4
        cox_si = self.param.cox * 1e-2
        return mu_si * cox_si * self.param.w_l

    def judge_region(self, vgs=None, vds=None):
        """判断 MOSFET 当前工作区。"""
        vgs = self.param.vgs if vgs is None else vgs
        vds = self.param.vds if vds is None else vds
        vth = self.param.vth

        if vgs <= vth:
            return "截止区"
        elif vds < vgs - vth:
            return "线性区"
        else:
            return "饱和区"

    def drain_current(self, vgs=None, vds=None):
        """根据简化 Level-1 公式计算漏极电流，返回单位为 A。"""
        vgs = self.param.vgs if vgs is None else vgs
        vds = self.param.vds if vds is None else vds
        vth = self.param.vth
        lam = self.param.lam
        k = self.transconductance_k()

        if vgs <= vth:
            return 0.0

        if vds < vgs - vth:
            # 线性区公式
            ids = k * ((vgs - vth) * vds - 0.5 * vds ** 2) * (1 + lam * vds)
        else:
            # 饱和区公式
            ids = 0.5 * k * (vgs - vth) ** 2 * (1 + lam * vds)

        return max(ids, 0.0)

    def calculate_point(self):
        """计算当前输入点的工作区和电流。"""
        ids_a = self.drain_current()
        return {
            "region": self.judge_region(),
            "ids_a": ids_a,
            "ids_ma": ids_a * 1000,
            "effective_mu": self.param.mu,
            "effective_vth": self.param.vth
        }
''',

    "services/__init__.py": "",

    "services/simulator.py": r'''# services/simulator.py
# 仿真服务：生成曲线数据，并使用 Plotly 绘制交互式图表

import numpy as np
import plotly.graph_objects as go
from plotly.io import to_html
from models.mosfet_model import DeviceParameter, MOSFETModel


class SimulationEngine:
    """根据模型生成 Id-Vds、Id-Vgs 以及对比曲线。"""

    def __init__(self, model: MOSFETModel):
        self.model = model

    def generate_id_vds_data(self):
        """生成 Id-Vds 输出特性数据。"""
        vds_values = np.linspace(0, 3.3, 80)
        ids_values = [
            self.model.drain_current(vgs=self.model.param.vgs, vds=vds) * 1000
            for vds in vds_values
        ]

        return {
            "vds": [round(float(x), 4) for x in vds_values],
            "ids_ma": [round(float(y), 6) for y in ids_values]
        }

    def generate_id_vgs_data(self):
        """生成 Id-Vgs 转移特性数据。"""
        vgs_values = np.linspace(0, 3.3, 80)
        ids_values = [
            self.model.drain_current(vgs=vgs, vds=self.model.param.vds) * 1000
            for vgs in vgs_values
        ]

        return {
            "vgs": [round(float(x), 4) for x in vgs_values],
            "ids_ma": [round(float(y), 6) for y in ids_values]
        }

    def make_id_vds_chart(self):
        data = self.generate_id_vds_data()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data["vds"],
            y=data["ids_ma"],
            mode="lines",
            name="Id-Vds"
        ))
        fig.update_layout(
            title="Id-Vds 输出特性曲线",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=360
        )
        return to_html(fig, full_html=False)

    def make_id_vgs_chart(self):
        data = self.generate_id_vgs_data()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data["vgs"],
            y=data["ids_ma"],
            mode="lines",
            name="Id-Vgs"
        ))
        fig.update_layout(
            title="Id-Vgs 转移特性曲线",
            xaxis_title="Vgs / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=360
        )
        return to_html(fig, full_html=False)

    def make_corner_compare_chart(self, base_param: DeviceParameter):
        """生成 TT、FF、SS 工艺角对比曲线。"""
        fig = go.Figure()
        for corner in ["TT", "FF", "SS"]:
            p = DeviceParameter(**base_param.to_dict())
            p.corner = corner
            model = MOSFETModel(p)
            vds_values = np.linspace(0, 3.3, 80)
            ids_values = [model.drain_current(vgs=p.vgs, vds=vds) * 1000 for vds in vds_values]
            fig.add_trace(go.Scatter(x=vds_values, y=ids_values, mode="lines", name=corner))

        fig.update_layout(
            title="不同工艺角下的 Id-Vds 曲线对比",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=380
        )
        return to_html(fig, full_html=False)

    def make_temperature_compare_chart(self, base_param: DeviceParameter):
        """生成不同温度下的 Id-Vds 曲线。"""
        fig = go.Figure()
        for temp in [-40, 25, 85, 125]:
            p = DeviceParameter(**base_param.to_dict())
            p.temperature = temp
            model = MOSFETModel(p)
            vds_values = np.linspace(0, 3.3, 80)
            ids_values = [model.drain_current(vgs=p.vgs, vds=vds) * 1000 for vds in vds_values]
            fig.add_trace(go.Scatter(x=vds_values, y=ids_values, mode="lines", name=f"{temp}℃"))

        fig.update_layout(
            title="不同温度下的 Id-Vds 曲线对比",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=380
        )
        return to_html(fig, full_html=False)
''',

    "services/report_generator.py": r'''# services/report_generator.py
# 自动生成简易分析报告

class ReportGenerator:
    """根据仿真结果生成文字分析，便于课程展示。"""

    @staticmethod
    def generate_report(history):
        param = history["param"]
        result = history["result"]

        return f"""
本次仿真采用 MOSFET 简化 Level-1 模型。

一、输入参数：
Vgs = {param['vgs']} V，Vds = {param['vds']} V，Vth = {param['vth']} V，
W/L = {param['w_l']}，迁移率 μ = {param['mu']} cm²/V·s，
Cox = {param['cox']} μF/cm²，温度 = {param['temperature']}℃，工艺角 = {param['corner']}。

二、工作区判断：
根据 Vgs、Vds 与 Vth 的关系，当前器件处于【{result['region']}】。

三、电流结果：
当前漏极电流 Id ≈ {result['ids_ma']:.4f} mA。

四、分析结论：
当 Vgs 小于或接近 Vth 时，器件趋于截止；当 Vgs 增大时，沟道逐渐形成，漏极电流明显上升。
在 FF 工艺角下迁移率提高、阈值电压降低，电流通常更大；在 SS 工艺角下电流通常更小。
温度升高会使迁移率下降，因此在简化模型中表现为漏极电流减小。

五、说明：
本系统用于 Python 课程和软件工程流程展示，模型采用教学用简化公式，主要用于观察器件参数变化趋势。
"""

    @staticmethod
    def generate_compare_analysis():
        return """
工艺角对比中，FF 模式因为迁移率提高、阈值电压降低，通常表现为更大的漏极电流；
SS 模式因为迁移率降低、阈值电压升高，通常电流较小。
温度对比中，温度升高会降低载流子迁移率，因此高温下输出电流整体下降。
"""
''',

    "services/exporter.py": r'''# services/exporter.py
# CSV 导出服务

import pandas as pd
from pathlib import Path


class DataExporter:
    """将仿真曲线数据导出为 CSV 文件。"""

    @staticmethod
    def export_curve_to_csv(history):
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)

        curve = history["curve_data"]
        param = history["param"]

        df = pd.DataFrame({
            "Vds_V": curve["vds"],
            "Id_mA": curve["ids_ma"],
            "Vgs_V": param["vgs"],
            "temperature_C": param["temperature"],
            "corner": param["corner"]
        })

        csv_path = data_dir / "mosfet_simulation_result.csv"
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        return csv_path
''',

    "templates/base.html": r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}半导体元器件特性分析系统{% endblock %}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <!-- Bootstrap 用于页面布局和美化 -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <!-- Bootstrap Icons 用于页面图标 -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
    <link href="{{ url_for('static', filename='css/style.css') }}" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark fixed-top glass-nav">
    <div class="container">
        <a class="navbar-brand fw-bold" href="{{ url_for('index') }}">
            <i class="bi bi-cpu"></i> 半导体可视化系统
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
            <span class="navbar-toggler-icon"></span>
        </button>
        <div id="navMenu" class="collapse navbar-collapse">
            <ul class="navbar-nav ms-auto">
                <li class="nav-item"><a class="nav-link" href="{{ url_for('index') }}">首页</a></li>
                <li class="nav-item"><a class="nav-link" href="{{ url_for('simulate') }}">器件仿真</a></li>
                <li class="nav-item"><a class="nav-link" href="{{ url_for('compare') }}">对比分析</a></li>
                <li class="nav-item"><a class="nav-link" href="{{ url_for('report') }}">分析报告</a></li>
                <li class="nav-item"><a class="nav-link" href="{{ url_for('about') }}">项目说明</a></li>
            </ul>
        </div>
    </div>
</nav>

<main class="page-container">
    {% block content %}{% endblock %}
</main>

<footer class="footer text-center">
    <div class="container">
        Python Flask 课程项目 · 半导体元器件特性分析与交互式可视化系统
    </div>
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>
''',

    "templates/index.html": r'''{% extends "base.html" %}
{% block title %}首页 - 半导体元器件特性分析系统{% endblock %}

{% block content %}
<section class="hero-section">
    <div class="container">
        <div class="row align-items-center">
            <div class="col-lg-7">
                <span class="badge rounded-pill text-bg-info mb-3">Python · Flask · Plotly · MOSFET</span>
                <h1 class="display-5 fw-bold text-white">半导体元器件特性分析与交互式可视化系统</h1>
                <p class="lead text-light mt-3">
                    本系统基于 Python 建立 MOSFET 简化模型，通过交互式网页展示器件参数、工艺角和温度变化对电流特性的影响。
                </p>
                <a class="btn btn-primary btn-lg mt-3" href="{{ url_for('simulate') }}">
                    开始器件仿真 <i class="bi bi-arrow-right-circle"></i>
                </a>
            </div>
            <div class="col-lg-5 mt-4 mt-lg-0">
                <div class="hero-card">
                    <i class="bi bi-cpu-fill display-1 text-info"></i>
                    <h4 class="mt-3">课程项目定位</h4>
                    <p>以瀑布模型为开发思路，完成需求分析、系统设计、编码实现、测试验证与运行展示。</p>
                </div>
            </div>
        </div>
    </div>
</section>

<div class="container mt-5">
    <h2 class="section-title">系统功能</h2>
    <div class="row g-4">
        {% set features = [
            ("参数输入", "输入 Vgs、Vds、Vth、W/L、温度等器件参数", "bi-sliders"),
            ("电流计算", "基于 MOSFET Level-1 简化公式计算漏极电流", "bi-calculator"),
            ("曲线可视化", "绘制 Id-Vds 与 Id-Vgs 交互式曲线", "bi-graph-up"),
            ("工艺角对比", "比较 TT、FF、SS 三种工艺角下的电流差异", "bi-diagram-3"),
            ("温度分析", "观察不同温度下迁移率和输出电流的变化", "bi-thermometer-half"),
            ("报告导出", "生成分析报告并支持 CSV 数据导出", "bi-file-earmark-arrow-down")
        ] %}
        {% for title, desc, icon in features %}
        <div class="col-md-4">
            <div class="feature-card">
                <i class="bi {{ icon }} feature-icon"></i>
                <h5>{{ title }}</h5>
                <p>{{ desc }}</p>
            </div>
        </div>
        {% endfor %}
    </div>

    <h2 class="section-title mt-5">小组分工</h2>
    <div class="table-responsive card-table">
        <table class="table table-hover align-middle mb-0">
            <thead>
            <tr>
                <th>角色</th>
                <th>主要任务</th>
            </tr>
            </thead>
            <tbody>
            <tr><td>项目经理</td><td>需求整理、进度管理、PPT 汇报、最终集成</td></tr>
            <tr><td>架构设计</td><td>Flask 路由设计、系统模块划分、代码结构整理</td></tr>
            <tr><td>算法开发</td><td>MOSFET 模型、工作区判断、电流公式实现</td></tr>
            <tr><td>前端可视化</td><td>HTML/CSS 页面设计、Plotly 图表展示</td></tr>
            <tr><td>测试与文档</td><td>测试用例、README、需求和设计文档</td></tr>
            </tbody>
        </table>
    </div>
</div>
{% endblock %}
''',

    "templates/simulate.html": r'''{% extends "base.html" %}
{% block title %}器件仿真{% endblock %}

{% block content %}
<div class="container">
    <h1 class="page-title">MOSFET 器件特性仿真</h1>
    <p class="text-muted">输入器件参数后，系统会判断工作区并生成 Id-Vds、Id-Vgs 曲线。</p>

    <div class="row g-4">
        <div class="col-lg-4">
            <div class="panel-card">
                <h5><i class="bi bi-sliders"></i> 参数输入</h5>
                <form method="post">
                    {% for name, label, value in [
                        ("vgs", "Vgs 栅源电压 / V", param.vgs),
                        ("vds", "Vds 漏源电压 / V", param.vds),
                        ("vth", "Vth 阈值电压 / V", param.vth),
                        ("w_l", "W/L 宽长比", param.w_l),
                        ("mu", "迁移率 μ / cm²·V⁻¹·s⁻¹", param.mu),
                        ("cox", "Cox / μF·cm⁻²", param.cox),
                        ("lam", "λ 沟道长度调制系数", param.lam),
                        ("temperature", "温度 / ℃", param.temperature)
                    ] %}
                    <div class="mb-3">
                        <label class="form-label">{{ label }}</label>
                        <input class="form-control" type="number" step="any" name="{{ name }}" value="{{ value }}">
                    </div>
                    {% endfor %}
                    <div class="mb-3">
                        <label class="form-label">工艺角</label>
                        <select class="form-select" name="corner">
                            {% for c in ["TT", "FF", "SS"] %}
                            <option value="{{ c }}" {% if param.corner == c %}selected{% endif %}>{{ c }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    <button class="btn btn-primary w-100" type="submit">
                        运行仿真 <i class="bi bi-play-circle"></i>
                    </button>
                </form>
            </div>
        </div>

        <div class="col-lg-8">
            {% if result %}
            <div class="row g-3 mb-4">
                <div class="col-md-4">
                    <div class="metric-card">
                        <span>工作区</span>
                        <strong>{{ result.region }}</strong>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <span>漏极电流 Id</span>
                        <strong>{{ "%.4f"|format(result.ids_ma) }} mA</strong>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <span>有效 Vth</span>
                        <strong>{{ "%.3f"|format(result.effective_vth) }} V</strong>
                    </div>
                </div>
            </div>

            <div class="chart-card">{{ id_vds_chart | safe }}</div>
            <div class="chart-card mt-4">{{ id_vgs_chart | safe }}</div>
            {% else %}
            <div class="empty-card">
                <i class="bi bi-info-circle"></i>
                <h4>等待仿真</h4>
                <p>请在左侧输入参数，点击“运行仿真”。</p>
            </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
''',

    "templates/compare.html": r'''{% extends "base.html" %}
{% block title %}工艺角与温度对比{% endblock %}

{% block content %}
<div class="container">
    <h1 class="page-title">工艺角与温度对比分析</h1>
    <p class="text-muted">对比 TT、FF、SS 工艺角以及不同温度下的 Id-Vds 曲线变化。</p>

    <div class="row g-4">
        <div class="col-lg-4">
            <div class="panel-card">
                <h5><i class="bi bi-diagram-3"></i> 基础参数</h5>
                <form method="post">
                    {% for name, label, value in [
                        ("vgs", "Vgs / V", param.vgs),
                        ("vds", "Vds / V", param.vds),
                        ("vth", "Vth / V", param.vth),
                        ("w_l", "W/L", param.w_l),
                        ("mu", "迁移率 μ", param.mu),
                        ("cox", "Cox", param.cox),
                        ("lam", "λ", param.lam),
                        ("temperature", "基准温度 / ℃", param.temperature)
                    ] %}
                    <div class="mb-3">
                        <label class="form-label">{{ label }}</label>
                        <input class="form-control" type="number" step="any" name="{{ name }}" value="{{ value }}">
                    </div>
                    {% endfor %}
                    <input type="hidden" name="corner" value="TT">
                    <button class="btn btn-primary w-100" type="submit">生成对比曲线</button>
                </form>
            </div>
        </div>

        <div class="col-lg-8">
            {% if corner_chart %}
            <div class="chart-card">{{ corner_chart | safe }}</div>
            <div class="chart-card mt-4">{{ temp_chart | safe }}</div>
            <div class="analysis-box mt-4">
                <h5><i class="bi bi-lightbulb"></i> 自动分析结论</h5>
                <p>{{ analysis }}</p>
            </div>
            {% else %}
            <div class="empty-card">
                <i class="bi bi-graph-up"></i>
                <h4>等待生成对比曲线</h4>
                <p>输入基础参数后点击按钮，即可查看工艺角和温度影响。</p>
            </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
''',

    "templates/report.html": r'''{% extends "base.html" %}
{% block title %}分析报告{% endblock %}

{% block content %}
<div class="container">
    <h1 class="page-title">仿真分析报告</h1>

    {% if history %}
    <div class="report-card">
        <pre>{{ report_text }}</pre>
        <a class="btn btn-success" href="{{ url_for('export_csv') }}">
            <i class="bi bi-file-earmark-spreadsheet"></i> 导出 CSV 数据
        </a>
    </div>
    {% else %}
    <div class="empty-card">
        <i class="bi bi-file-earmark-text"></i>
        <h4>暂无仿真记录</h4>
        <p>请先进入“器件仿真”页面运行一次仿真。</p>
        <a class="btn btn-primary" href="{{ url_for('simulate') }}">去仿真</a>
    </div>
    {% endif %}
</div>
{% endblock %}
''',

    "templates/about.html": r'''{% extends "base.html" %}
{% block title %}项目说明{% endblock %}

{% block content %}
<div class="container">
    <h1 class="page-title">项目说明与瀑布模型开发过程</h1>

    <div class="row g-4">
        {% set steps = [
            ("需求分析", "明确用户需要输入器件参数、查看曲线、导出数据和分析报告。"),
            ("系统设计", "设计 Flask 路由、页面结构、模型层和服务层。"),
            ("程序设计", "设计 DeviceParameter、MOSFETModel、SimulationEngine 等类。"),
            ("编码实现", "使用 Python 实现计算模块，使用 HTML/CSS/Bootstrap 实现页面。"),
            ("测试验证", "测试正常输入、边界输入、曲线生成和 CSV 导出。"),
            ("运行维护", "后续可扩展二极管、BJT、SPICE 对接和数据库。")
        ] %}
        {% for title, desc in steps %}
        <div class="col-md-4">
            <div class="step-card">
                <h5>{{ loop.index }}. {{ title }}</h5>
                <p>{{ desc }}</p>
            </div>
        </div>
        {% endfor %}
    </div>

    <div class="panel-card mt-5">
        <h4>技术选型说明</h4>
        <p>
            本项目使用 Flask 作为后端框架，负责页面路由和表单处理；
            使用 HTML、CSS、Bootstrap 完成页面设计；
            使用 Plotly 绘制交互式曲线；
            使用 Python 类封装 MOSFET 模型、仿真引擎和报告生成逻辑。
        </p>
    </div>
</div>
{% endblock %}
''',

    "static/css/style.css": r'''/* static/css/style.css */
/* 项目统一样式：科技感、卡片式布局、深蓝色主题 */

body {
    background: #f3f7fb;
    color: #1f2937;
    padding-top: 72px;
    font-family: "Microsoft YaHei", Arial, sans-serif;
}

.glass-nav {
    background: linear-gradient(90deg, #06152f, #0a3d74);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

.page-container {
    min-height: calc(100vh - 140px);
}

.hero-section {
    padding: 90px 0;
    background:
        radial-gradient(circle at 20% 20%, rgba(29, 172, 255, 0.35), transparent 30%),
        linear-gradient(135deg, #06152f, #0a3d74 55%, #0ea5e9);
}

.hero-card {
    background: rgba(255, 255, 255, 0.13);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: white;
    padding: 36px;
    border-radius: 24px;
    backdrop-filter: blur(10px);
    text-align: center;
}

.section-title,
.page-title {
    font-weight: 800;
    color: #0f2a4d;
    margin-bottom: 24px;
}

.feature-card,
.panel-card,
.chart-card,
.metric-card,
.empty-card,
.step-card,
.report-card,
.analysis-box,
.card-table {
    background: white;
    border-radius: 20px;
    box-shadow: 0 12px 30px rgba(15, 42, 77, 0.08);
    border: 1px solid #e8eef5;
}

.feature-card {
    padding: 28px;
    min-height: 190px;
    transition: transform 0.2s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
}

.feature-icon {
    font-size: 36px;
    color: #0d6efd;
    margin-bottom: 14px;
}

.panel-card {
    padding: 24px;
}

.chart-card {
    padding: 14px;
    overflow: hidden;
}

.metric-card {
    padding: 20px;
}

.metric-card span {
    display: block;
    color: #64748b;
    margin-bottom: 8px;
}

.metric-card strong {
    color: #0d6efd;
    font-size: 22px;
}

.empty-card {
    padding: 70px 30px;
    text-align: center;
    color: #64748b;
}

.empty-card i {
    font-size: 54px;
    color: #0d6efd;
}

.step-card {
    padding: 24px;
    height: 100%;
}

.analysis-box {
    padding: 24px;
    border-left: 6px solid #0d6efd;
}

.report-card {
    padding: 30px;
}

.report-card pre {
    white-space: pre-wrap;
    font-family: "Microsoft YaHei", Arial, sans-serif;
    line-height: 1.9;
}

.footer {
    padding: 24px 0;
    color: #64748b;
}
''',

    "static/js/main.js": r'''// static/js/main.js
// 当前项目主要使用 Flask 和 Plotly，本文件预留给后续交互功能

console.log("半导体元器件特性分析与交互式可视化系统已加载");
''',

    "data/history.json": "{}",

        "README.md": """# 半导体元器件特性分析与交互式可视化系统

## 项目简介

本项目是 Python 课程中期汇报项目，使用 Flask 构建 Web 系统，通过 MOSFET 简化 Level-1 模型分析半导体器件特性，并使用 Plotly 实现交互式可视化。

## 主要功能

1. MOSFET 参数输入
2. 工作区判断：截止区、线性区、饱和区
3. 漏极电流 Id 计算
4. Id-Vds 输出特性曲线
5. Id-Vgs 转移特性曲线
6. TT、FF、SS 工艺角对比
7. 温度漂移分析
8. 自动生成分析报告
9. CSV 数据导出

## 运行方法

第一步，安装依赖：

py -m pip install -r requirements.txt

第二步，启动项目：

py app.py

第三步，浏览器访问：

http://127.0.0.1:5000

## 技术栈

Python、Flask、NumPy、Pandas、Plotly、Bootstrap、HTML、CSS、JavaScript。

## 项目说明

本系统用于课程展示，MOSFET 模型采用教学用简化公式，主要用于观察器件参数变化趋势。
""",

    "docs/requirements.md": """# 需求规格说明

## 项目背景

半导体器件的电流特性会受到栅源电压、漏源电压、阈值电压、温度和工艺角等因素影响。为了直观展示这些影响，本系统基于 Python 构建一个交互式可视化平台。

## 用户需求

用户希望通过网页输入器件参数，快速查看 MOSFET 的工作区、电流结果和特性曲线。

## 功能需求

| 编号 | 功能 | 说明 |
|---|---|---|
| F1 | 参数输入 | 输入 Vgs、Vds、Vth、W/L、μ、Cox、温度、工艺角 |
| F2 | 电流计算 | 根据简化模型计算 Id |
| F3 | 工作区判断 | 判断截止区、线性区、饱和区 |
| F4 | 曲线绘制 | 绘制 Id-Vds 和 Id-Vgs 曲线 |
| F5 | 对比分析 | 展示工艺角和温度影响 |
| F6 | 报告导出 | 生成报告并导出 CSV |

## 非功能需求

1. 页面美观，适合课堂展示。
2. 系统操作简单。
3. 代码结构清晰，便于答辩讲解。
4. 不依赖数据库和付费接口。

## DFD 文字说明

外部实体为用户。用户输入器件参数，系统进行参数处理，然后进入 MOSFET 模型计算模块，生成仿真数据，最后输出曲线、报告和 CSV 文件。

## 数据字典

| 数据项 | 含义 | 类型 |
|---|---|---|
| Vgs | 栅源电压 | float |
| Vds | 漏源电压 | float |
| Vth | 阈值电压 | float |
| W/L | 沟道宽长比 | float |
| mu | 迁移率 | float |
| Cox | 氧化层电容 | float |
| temperature | 温度 | float |
| corner | 工艺角 | string |
| Id | 漏极电流 | float |
""",

    "docs/design.md": """# 详细设计文档

## 系统架构

系统采用 Flask Web 架构，分为页面层、路由层、模型层和服务层。

## 模块设计

| 模块 | 文件 | 功能 |
|---|---|---|
| 路由模块 | app.py | 处理页面请求和表单数据 |
| 器件模型 | models/mosfet_model.py | 计算工作区和漏极电流 |
| 仿真模块 | services/simulator.py | 生成曲线并绘图 |
| 报告模块 | services/report_generator.py | 生成分析报告 |
| 导出模块 | services/exporter.py | 导出 CSV 数据 |

## 类设计

1. DeviceParameter：保存器件参数。
2. MOSFETModel：实现 MOSFET 电流计算。
3. SimulationEngine：生成仿真曲线。
4. ReportGenerator：生成文字报告。
5. DataExporter：导出 CSV 文件。

## 类之间关系

DeviceParameter 提供参数，MOSFETModel 使用参数进行计算，SimulationEngine 调用 MOSFETModel 生成曲线数据，ReportGenerator 和 DataExporter 使用仿真结果生成报告和文件。
""",

    "docs/test_plan.md": """# 测试计划

## 正常输入测试

输入默认参数，检查是否能生成工作区、电流和曲线。

## 边界输入测试

1. Vgs 小于 Vth：应进入截止区。
2. Vds 小于 Vgs - Vth：应进入线性区。
3. Vds 大于等于 Vgs - Vth：应进入饱和区。

## 异常输入测试

输入为空或非法字符时，系统使用默认值或提示用户重新输入。

## 曲线生成测试

检查 Id-Vds 和 Id-Vgs 曲线是否正常显示。

## CSV 导出测试

运行一次仿真后进入报告页，点击导出按钮，检查 CSV 是否正常下载。
""",

    "docs/defense_notes.md": """# 答辩说明

## 项目介绍

本项目是一个基于 Python Flask 的半导体元器件特性分析系统，主要用于展示 MOSFET 器件参数变化对电流特性的影响。

## 老师可能提问

### 1. 为什么使用 Flask？

Flask 是轻量级 Python Web 框架，适合课程项目，便于把 Python 计算逻辑和网页展示结合起来。

### 2. Plotly 的作用是什么？

Plotly 用来绘制交互式曲线，可以缩放、查看数据点，比静态图片更适合参数分析。

### 3. MOSFET 模型如何判断工作区？

根据 Vgs、Vds 和 Vth 的关系判断：Vgs <= Vth 为截止区；Vds < Vgs - Vth 为线性区；否则为饱和区。

### 4. 工艺角有什么作用？

工艺角用于模拟制造偏差。FF 表示速度快、电流较大；SS 表示速度慢、电流较小；TT 表示典型情况。

### 5. 温度为什么影响电流？

温度升高会导致载流子迁移率下降，因此在简化模型中漏极电流会下降。
""",

    "docs/ppt_outline.md": """# PPT 大纲

## 第 1 页：项目标题

半导体元器件特性分析与交互式可视化系统。

## 第 2 页：小组分工

项目经理、架构设计、算法开发、前端可视化、测试与文档。

## 第 3 页：需求分析

用户需要输入器件参数、查看工作区、电流结果和曲线，并支持数据导出。

## 第 4 页：系统设计

Flask 负责后端，HTML、CSS、Bootstrap 负责页面，Plotly 负责图表，Python 模型负责计算。

## 第 5 页：详细设计

介绍 DeviceParameter、MOSFETModel、SimulationEngine、ReportGenerator、DataExporter。

## 第 6 页：界面展示

展示首页、仿真页面、对比页面和报告页面。

## 第 7 页：测试说明

展示正常输入、边界输入、曲线显示和 CSV 导出测试。

## 第 8 页：总结与扩展

总结项目成果，后续可支持二极管、BJT、SPICE 对接和数据库。
"""
}


def write_file(path, content):
    file_path = BASE / path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")


for path, content in files.items():
    write_file(path, content)

print("项目文件生成完成！")
print("当前目录：", BASE)
print("下一步运行：")
print("py -m pip install -r requirements.txt")
print("py app.py")
print("浏览器访问：http://127.0.0.1:5000")