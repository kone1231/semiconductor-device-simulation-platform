from pathlib import Path

BASE = Path.cwd()

files = {
    "requirements.txt": """Flask
plotly
""",

    "database.py": r'''# database.py
# SQLite 数据库模块：负责用户、仿真记录的增删查改

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data") / "app.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS simulation_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        vgs REAL,
        vds REAL,
        vth REAL,
        w_l REAL,
        mu REAL,
        cox REAL,
        lam REAL,
        temperature REAL,
        corner TEXT,
        region TEXT,
        ids_ma REAL,
        report_text TEXT,
        curve_json TEXT
    )
    """)

    conn.commit()
    conn.close()


def create_user(username, password_hash):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        return True, "注册成功，请登录。"
    except sqlite3.IntegrityError:
        return False, "用户名已存在，请更换用户名。"
    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def save_simulation_record(user_id, param, result, report_text, curve_json):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO simulation_records (
        user_id, created_at, vgs, vds, vth, w_l, mu, cox, lam, temperature,
        corner, region, ids_ma, report_text, curve_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        param["vgs"],
        param["vds"],
        param["vth"],
        param["w_l"],
        param["mu"],
        param["cox"],
        param["lam"],
        param["temperature"],
        param["corner"],
        result["region"],
        result["ids_ma"],
        report_text,
        curve_json
    ))
    conn.commit()
    conn.close()


def get_records_by_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM simulation_records
    WHERE user_id = ?
    ORDER BY id DESC
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_record_by_id(record_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM simulation_records WHERE id = ?", (record_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def delete_record(record_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM simulation_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
''',

    "services/report_generator.py": r'''# services/report_generator.py
# 智能报告生成模块：基于仿真输入和结果生成结构化分析内容

from datetime import datetime


class ReportGenerator:
    @staticmethod
    def build_report_sections(param, result, created_at=None):
        created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        corner = param["corner"]
        temperature = param["temperature"]
        region = result["region"]
        ids_ma = result["ids_ma"]

        if corner == "FF":
            corner_note = "FF 工艺角下迁移率提高、阈值电压降低，因此电流通常更大，适合作为高性能参考。"
        elif corner == "SS":
            corner_note = "SS 工艺角下迁移率降低、阈值电压升高，因此电流通常更小，更适合观察保守边界情况。"
        else:
            corner_note = "TT 工艺角表示典型工艺条件，可作为器件性能分析的标准参考。"

        if temperature >= 85:
            temp_note = "当前温度偏高，迁移率会下降，因此在简化模型中电流会相应减小。"
        elif temperature <= 0:
            temp_note = "当前温度较低，迁移率相对更高，器件输出电流通常更大。"
        else:
            temp_note = "当前温度处于常见工作范围内，结果适合作为典型工作点参考。"

        if region == "截止区":
            region_note = "由于栅源电压未有效超过阈值电压，器件未形成稳定导电沟道，漏极电流接近 0。"
        elif region == "线性区":
            region_note = "器件已导通且 Vds 较小，漏极电流近似随电压线性增加，适合模拟开关导通状态。"
        else:
            region_note = "器件进入饱和区后，漏极电流主要由 Vgs 和器件参数决定，可用于放大与偏置分析。"

        conclusion = f"在 {corner} 工艺角、{temperature}℃ 条件下，器件当前处于{region}，漏极电流约为 {ids_ma:.4f} mA。该结果可用于器件特性趋势分析与教学演示。"

        return {
            "created_at": created_at,
            "input_rows": [
                ("Vgs", f'{param["vgs"]} V'),
                ("Vds", f'{param["vds"]} V'),
                ("Vth", f'{param["vth"]} V'),
                ("W/L", f'{param["w_l"]}'),
                ("μ", f'{param["mu"]} cm²/V·s'),
                ("Cox", f'{param["cox"]} μF/cm²'),
                ("λ", f'{param["lam"]}'),
                ("温度", f'{param["temperature"]} ℃'),
                ("工艺角", f'{param["corner"]}')
            ],
            "region": region,
            "ids_ma": ids_ma,
            "region_note": region_note,
            "corner_note": corner_note,
            "temperature_note": temp_note,
            "model_note": "本系统采用 MOSFET Level-1 教学简化模型，适用于趋势分析与课程展示，不用于高精度工业仿真。",
            "conclusion": conclusion
        }

    @staticmethod
    def generate_report_text(report):
        lines = [
            f'仿真时间：{report["created_at"]}',
            "",
            "一、输入参数",
        ]
        for label, value in report["input_rows"]:
            lines.append(f"- {label}: {value}")

        lines += [
            "",
            f'二、工作区判断：{report["region"]}',
            report["region_note"],
            "",
            f'三、电流结果：Id ≈ {report["ids_ma"]:.4f} mA',
            "",
            "四、工艺角分析",
            report["corner_note"],
            "",
            "五、温度分析",
            report["temperature_note"],
            "",
            "六、模型说明",
            report["model_note"],
            "",
            "七、结论",
            report["conclusion"],
        ]
        return "\n".join(lines)

    @staticmethod
    def generate_compare_analysis():
        return [
            "FF 工艺角：迁移率提高、阈值电压降低，漏极电流通常最大。",
            "TT 工艺角：表示典型工艺情况，适合作为标准参考。",
            "SS 工艺角：迁移率降低、阈值电压升高，漏极电流通常最小。",
            "温度升高：迁移率下降，导致输出电流整体减小。"
        ]
''',

    "services/exporter.py": r'''# services/exporter.py
# CSV 导出服务，不依赖 pandas

import csv
from pathlib import Path


class DataExporter:
    @staticmethod
    def export_curve_data(curve, param, filename="mosfet_result.csv"):
        export_dir = Path("data") / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        csv_path = export_dir / filename

        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Vds_V", "Id_mA", "Vgs_V", "temperature_C", "corner"])
            for vds, ids in zip(curve["vds"], curve["ids_ma"]):
                writer.writerow([vds, ids, param["vgs"], param["temperature"], param["corner"]])

        return csv_path

    @staticmethod
    def export_history_to_csv(history, filename="mosfet_result.csv"):
        return DataExporter.export_curve_data(history["curve_data"], history["param"], filename)
''',

    "app.py": r'''# app.py
# 2.0 基础版：登录注册 + SQLite + 历史记录 + 更产品化的界面

from flask import Flask, render_template, request, send_file, redirect, url_for, session, flash
from pathlib import Path
from datetime import datetime
import json

from werkzeug.security import generate_password_hash, check_password_hash

from models.mosfet_model import DeviceParameter, MOSFETModel
from services.simulator import SimulationEngine
from services.report_generator import ReportGenerator
from services.exporter import DataExporter
from database import (
    init_db,
    create_user,
    get_user_by_username,
    save_simulation_record,
    get_records_by_user,
    get_record_by_id,
    delete_record
)

app = Flask(__name__)
app.secret_key = "semiconductor_platform_v2_secret"

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.json"

init_db()


def save_history(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_history():
    if not HISTORY_FILE.exists():
        return None
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) and data else None
    except Exception:
        return None


def current_user():
    user_id = session.get("user_id")
    username = session.get("username")
    if user_id and username:
        return {"id": user_id, "username": username}
    return None


def get_float(name, default):
    try:
        return float(request.form.get(name, default))
    except ValueError:
        return default


def build_parameter_from_form():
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


def region_class(region):
    mapping = {
        "截止区": "region-off",
        "线性区": "region-linear",
        "饱和区": "region-sat"
    }
    return mapping.get(region, "region-default")


@app.context_processor
def inject_globals():
    return {
        "current_user": current_user(),
        "region_class": region_class
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if len(username) < 3:
            flash("用户名至少 3 个字符。", "warning")
            return render_template("register.html")

        if len(password) < 6:
            flash("密码至少 6 个字符。", "warning")
            return render_template("register.html")

        ok, msg = create_user(username, generate_password_hash(password))
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        user = get_user_by_username(username)
        if not user or not check_password_hash(user["password_hash"], password):
            flash("用户名或密码错误。", "danger")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("登录成功。", "success")
        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("你已退出登录。", "info")
    return redirect(url_for("index"))


@app.route("/simulate", methods=["GET", "POST"])
def simulate():
    param = DeviceParameter()
    result = None
    id_vds_chart = None
    id_vgs_chart = None
    save_status = None

    if request.method == "POST":
        param = build_parameter_from_form()

        if param.w_l <= 0 or param.mu <= 0 or param.cox <= 0:
            flash("W/L、μ、Cox 必须大于 0。", "danger")
            return render_template("simulate.html", param=param)

        model = MOSFETModel(param)
        engine = SimulationEngine(model)

        result = model.calculate_point()
        id_vds_chart = engine.make_id_vds_chart()
        id_vgs_chart = engine.make_id_vgs_chart()
        curve_data = engine.generate_id_vds_data()

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history = {
            "created_at": created_at,
            "param": param.to_dict(),
            "result": result,
            "curve_data": curve_data
        }
        save_history(history)

        report = ReportGenerator.build_report_sections(history["param"], history["result"], created_at)

        user = current_user()
        if user:
            save_simulation_record(
                user["id"],
                param.to_dict(),
                result,
                ReportGenerator.generate_report_text(report),
                json.dumps(curve_data, ensure_ascii=False)
            )
            save_status = "saved"
        else:
            save_status = "guest"

    return render_template(
        "simulate.html",
        param=param,
        result=result,
        id_vds_chart=id_vds_chart,
        id_vgs_chart=id_vgs_chart,
        save_status=save_status
    )


@app.route("/compare", methods=["GET", "POST"])
def compare():
    param = DeviceParameter()
    corner_chart = None
    temp_chart = None
    analysis_items = None

    if request.method == "POST":
        param = build_parameter_from_form()
        engine = SimulationEngine(MOSFETModel(param))
        corner_chart = engine.make_corner_compare_chart(param)
        temp_chart = engine.make_temperature_compare_chart(param)
        analysis_items = ReportGenerator.generate_compare_analysis()

    return render_template(
        "compare.html",
        param=param,
        corner_chart=corner_chart,
        temp_chart=temp_chart,
        analysis_items=analysis_items
    )


@app.route("/report")
def report():
    history = load_history()
    if not history:
        return render_template("report.html", report=None)

    report_data = ReportGenerator.build_report_sections(
        history["param"],
        history["result"],
        history.get("created_at")
    )
    return render_template("report.html", report=report_data)


@app.route("/export_csv")
def export_csv():
    history = load_history()
    if not history:
        flash("暂无可导出的仿真数据。", "warning")
        return redirect(url_for("report"))

    csv_path = DataExporter.export_history_to_csv(history, "latest_simulation.csv")
    return send_file(csv_path, as_attachment=True, download_name="latest_simulation.csv")


@app.route("/history")
def history():
    user = current_user()
    if not user:
        flash("请先登录后查看历史记录。", "warning")
        return redirect(url_for("login"))

    records = get_records_by_user(user["id"])
    return render_template("history.html", records=records)


@app.route("/record/<int:record_id>")
def record_detail(record_id):
    user = current_user()
    if not user:
        flash("请先登录。", "warning")
        return redirect(url_for("login"))

    record = get_record_by_id(record_id)
    if not record or record["user_id"] != user["id"]:
        flash("该记录不存在或无权访问。", "danger")
        return redirect(url_for("history"))

    param = {
        "vgs": record["vgs"],
        "vds": record["vds"],
        "vth": record["vth"],
        "w_l": record["w_l"],
        "mu": record["mu"],
        "cox": record["cox"],
        "lam": record["lam"],
        "temperature": record["temperature"],
        "corner": record["corner"]
    }
    result = {
        "region": record["region"],
        "ids_ma": record["ids_ma"]
    }

    report_data = ReportGenerator.build_report_sections(param, result, record["created_at"])
    return render_template("record_detail.html", record=record, report=report_data)


@app.route("/record/<int:record_id>/export")
def export_record(record_id):
    user = current_user()
    if not user:
        flash("请先登录。", "warning")
        return redirect(url_for("login"))

    record = get_record_by_id(record_id)
    if not record or record["user_id"] != user["id"]:
        flash("该记录不存在或无权访问。", "danger")
        return redirect(url_for("history"))

    param = {
        "vgs": record["vgs"],
        "temperature": record["temperature"],
        "corner": record["corner"]
    }
    curve = json.loads(record["curve_json"])
    csv_path = DataExporter.export_curve_data(curve, param, f"record_{record_id}.csv")
    return send_file(csv_path, as_attachment=True, download_name=f"record_{record_id}.csv")


@app.route("/record/<int:record_id>/delete", methods=["POST"])
def remove_record(record_id):
    user = current_user()
    if not user:
        flash("请先登录。", "warning")
        return redirect(url_for("login"))

    record = get_record_by_id(record_id)
    if not record or record["user_id"] != user["id"]:
        flash("该记录不存在或无权删除。", "danger")
        return redirect(url_for("history"))

    delete_record(record_id)
    flash("记录已删除。", "success")
    return redirect(url_for("history"))


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
''',

    "templates/base.html": r'''<!DOCTYPE html>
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

<nav class="site-nav">
    <div class="container nav-shell">
        <a class="brand-mark" href="{{ url_for('index') }}">
            <span class="brand-icon"><i class="bi bi-cpu"></i></span>
            <span>
                <strong>半导体器件仿真分析平台</strong>
                <small>Device Insight Console</small>
            </span>
        </a>

        <div class="nav-links">
            <a href="{{ url_for('index') }}">首页</a>
            <a href="{{ url_for('simulate') }}">器件仿真</a>
            <a href="{{ url_for('compare') }}">对比分析</a>
            <a href="{{ url_for('report') }}">分析报告</a>
            <a href="{{ url_for('history') }}">历史记录</a>
            <a href="{{ url_for('about') }}">项目说明</a>
        </div>

        <div class="nav-user">
            {% if current_user %}
                <span class="user-chip"><i class="bi bi-person-circle"></i> {{ current_user.username }}</span>
                <a class="nav-btn ghost" href="{{ url_for('logout') }}">退出</a>
            {% else %}
                <a class="nav-btn ghost" href="{{ url_for('login') }}">登录</a>
                <a class="nav-btn solid" href="{{ url_for('register') }}">注册</a>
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
        <span>Semiconductor Device Insight Console</span>
        <span>Python · Flask · Plotly · SQLite</span>
    </div>
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>
''',

    "templates/index.html": r'''{% extends "base.html" %}
{% block title %}首页 - 半导体器件仿真分析平台{% endblock %}

{% block content %}
<section class="hero-wrap">
    <div class="container">
        <div class="hero-grid">
            <div class="hero-copy panel-cut">
                <div class="eyebrow">Semiconductor Simulation Platform</div>
                <h1 class="display-title">用更直观的方式，分析器件行为。</h1>
                <p class="lead-text">
                    基于 MOSFET Level-1 简化模型，提供参数仿真、Id-Vds / Id-Vgs 曲线可视化、工艺角对比、温度漂移分析、智能报告生成与历史记录管理。
                </p>
                <div class="hero-actions">
                    <a class="action-btn primary" href="{{ url_for('simulate') }}">开始仿真</a>
                    <a class="action-btn secondary" href="#core-features">查看功能</a>
                </div>

                <div class="status-row">
                    <div class="status-chip">
                        <span class="dot cyan"></span>
                        在线仿真
                    </div>
                    <div class="status-chip">
                        <span class="dot orange"></span>
                        报告导出
                    </div>
                    <div class="status-chip">
                        <span class="dot green"></span>
                        历史管理
                    </div>
                </div>
            </div>

            <div class="hero-console panel-cut">
                <div class="console-head">
                    <span class="mono-tag">DEVICE LAB</span>
                    <span class="mono-tag alt">NMOS / PMOS Ready</span>
                </div>
                <div class="console-display">
                    <div class="console-core">
                        <div class="chip-ring"></div>
                        <i class="bi bi-cpu-fill"></i>
                    </div>
                    <div class="console-lines">
                        <div>
                            <label>平台定位</label>
                            <strong>面向用户的器件仿真分析平台</strong>
                        </div>
                        <div>
                            <label>核心优势</label>
                            <strong>参数输入 → 曲线生成 → 结果分析 → 数据留存</strong>
                        </div>
                        <div>
                            <label>数据存储</label>
                            <strong>SQLite 本地数据库</strong>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</section>

<section class="content-section" id="core-features">
    <div class="container">
        <div class="section-head">
            <span class="section-kicker">Core Capabilities</span>
            <h2>平台核心功能</h2>
        </div>

        <div class="feature-grid">
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-sliders2"></i></div>
                <h4>参数化仿真</h4>
                <p>输入 Vgs、Vds、Vth、W/L、温度、工艺角等参数，快速得到仿真结果。</p>
            </div>
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-graph-up-arrow"></i></div>
                <h4>曲线可视化</h4>
                <p>自动绘制 Id-Vds 与 Id-Vgs 曲线，便于观察器件导通与饱和特性。</p>
            </div>
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-diagram-3"></i></div>
                <h4>工艺角对比</h4>
                <p>支持 TT / FF / SS 三种工艺角对比，分析制造偏差对器件性能的影响。</p>
            </div>
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-thermometer-half"></i></div>
                <h4>温度漂移分析</h4>
                <p>比较不同温度下的输出电流变化，帮助理解迁移率变化趋势。</p>
            </div>
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-file-earmark-text"></i></div>
                <h4>智能分析报告</h4>
                <p>自动生成结构化分析结果，包含工作区、电流结果、温度与工艺角影响说明。</p>
            </div>
            <div class="feature-card panel-cut">
                <div class="icon-box"><i class="bi bi-clock-history"></i></div>
                <h4>历史记录管理</h4>
                <p>登录后自动保存仿真记录，支持按用户查看、导出与删除历史结果。</p>
            </div>
        </div>
    </div>
</section>

<section class="content-section compact-top">
    <div class="container">
        <div class="section-head">
            <span class="section-kicker">Workflow</span>
            <h2>使用流程</h2>
        </div>

        <div class="process-flow">
            <div class="flow-step panel-cut">
                <span>01</span>
                <h5>输入参数</h5>
                <p>设置器件电压、工艺角与温度。</p>
            </div>
            <div class="flow-step panel-cut">
                <span>02</span>
                <h5>运行仿真</h5>
                <p>调用模型并计算当前工作点。</p>
            </div>
            <div class="flow-step panel-cut">
                <span>03</span>
                <h5>查看曲线</h5>
                <p>生成交互式器件特性曲线。</p>
            </div>
            <div class="flow-step panel-cut">
                <span>04</span>
                <h5>读取报告</h5>
                <p>自动生成结构化分析内容。</p>
            </div>
            <div class="flow-step panel-cut">
                <span>05</span>
                <h5>导出管理</h5>
                <p>保存历史记录并导出 CSV 数据。</p>
            </div>
        </div>
    </div>
</section>

<section class="content-section compact-top">
    <div class="container">
        <div class="two-col-grid">
            <div>
                <div class="section-head">
                    <span class="section-kicker">Scenarios</span>
                    <h2>应用场景</h2>
                </div>
                <div class="scenario-stack">
                    <div class="scenario-card panel-cut">
                        <h5>半导体课程学习</h5>
                        <p>帮助理解 MOSFET 工作区、电流特性与器件参数间的关系。</p>
                    </div>
                    <div class="scenario-card panel-cut">
                        <h5>器件特性理解</h5>
                        <p>通过曲线和对比结果快速认识温度与工艺角对性能的影响。</p>
                    </div>
                    <div class="scenario-card panel-cut">
                        <h5>前期设计分析</h5>
                        <p>为电路设计提供趋势性参考，辅助完成器件行为的初步判断。</p>
                    </div>
                </div>
            </div>

            <div>
                <div class="section-head">
                    <span class="section-kicker">Stack</span>
                    <h2>技术特色</h2>
                </div>
                <div class="tech-list panel-cut">
                    <div class="tech-row"><span>后端框架</span><strong>Flask</strong></div>
                    <div class="tech-row"><span>数据库</span><strong>SQLite</strong></div>
                    <div class="tech-row"><span>图表引擎</span><strong>Plotly</strong></div>
                    <div class="tech-row"><span>器件模型</span><strong>MOSFET Level-1</strong></div>
                    <div class="tech-row"><span>界面技术</span><strong>Bootstrap + 自定义 CSS</strong></div>
                    <div class="tech-row"><span>数据能力</span><strong>历史留存 / CSV 导出</strong></div>
                </div>
            </div>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/simulate.html": r'''{% extends "base.html" %}
{% block title %}器件仿真{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">Simulation</span>
            <h1>MOSFET 器件仿真</h1>
            <p>输入器件参数，平台将自动判断工作区并生成特性曲线。</p>
        </div>

        <div class="layout-grid">
            <div class="left-stack">
                <div class="panel-cut form-card">
                    <h4>参数输入</h4>
                    <form method="post" id="simulation-form">
                        <div class="form-grid">
                            <div>
                                <label>Vgs / V</label>
                                <input type="number" step="any" name="vgs" value="{{ param.vgs }}">
                            </div>
                            <div>
                                <label>Vds / V</label>
                                <input type="number" step="any" name="vds" value="{{ param.vds }}">
                            </div>
                            <div>
                                <label>Vth / V</label>
                                <input type="number" step="any" name="vth" value="{{ param.vth }}">
                            </div>
                            <div>
                                <label>W/L</label>
                                <input type="number" step="any" name="w_l" value="{{ param.w_l }}">
                            </div>
                            <div>
                                <label>μ / cm²·V⁻¹·s⁻¹</label>
                                <input type="number" step="any" name="mu" value="{{ param.mu }}">
                            </div>
                            <div>
                                <label>Cox / μF·cm⁻²</label>
                                <input type="number" step="any" name="cox" value="{{ param.cox }}">
                            </div>
                            <div>
                                <label>λ</label>
                                <input type="number" step="any" name="lam" value="{{ param.lam }}">
                            </div>
                            <div>
                                <label>温度 / ℃</label>
                                <input type="number" step="any" name="temperature" value="{{ param.temperature }}">
                            </div>
                            <div class="full">
                                <label>工艺角</label>
                                <select name="corner">
                                    <option value="TT" {% if param.corner == "TT" %}selected{% endif %}>TT</option>
                                    <option value="FF" {% if param.corner == "FF" %}selected{% endif %}>FF</option>
                                    <option value="SS" {% if param.corner == "SS" %}selected{% endif %}>SS</option>
                                </select>
                            </div>
                        </div>
                        <button class="action-btn primary full-btn" type="submit">运行仿真</button>
                    </form>
                </div>

                <div class="panel-cut formula-card">
                    <h4>模型公式说明</h4>
                    <ul class="formula-list">
                        <li><strong>截止区：</strong>Vgs ≤ Vth，Id = 0</li>
                        <li><strong>线性区：</strong>Vgs > Vth 且 Vds &lt; Vgs - Vth</li>
                        <li><strong>饱和区：</strong>Vgs > Vth 且 Vds ≥ Vgs - Vth</li>
                        <li><strong>参数：</strong>k = μCox(W/L)</li>
                    </ul>
                    <p class="muted-note">说明：本模型为教学与趋势分析用途的简化模型。</p>
                </div>

                <div class="panel-cut sample-card">
                    <h4>示例参数</h4>
                    <div class="sample-item">
                        <div>
                            <strong>低功耗示例</strong>
                            <p>Vgs=1.2，Vds=1.0，Vth=0.6，W/L=5，μ=350，温度=25</p>
                        </div>
                        <button class="sample-btn example-pill" data-set='{"vgs":"1.2","vds":"1.0","vth":"0.6","w_l":"5","mu":"350","cox":"0.345","lam":"0.02","temperature":"25","corner":"TT"}'>填入</button>
                    </div>
                    <div class="sample-item">
                        <div>
                            <strong>典型 NMOS</strong>
                            <p>Vgs=1.8，Vds=1.8，Vth=0.7，W/L=10，μ=450，温度=25</p>
                        </div>
                        <button class="sample-btn example-pill" data-set='{"vgs":"1.8","vds":"1.8","vth":"0.7","w_l":"10","mu":"450","cox":"0.345","lam":"0.02","temperature":"25","corner":"TT"}'>填入</button>
                    </div>
                    <div class="sample-item">
                        <div>
                            <strong>高性能示例</strong>
                            <p>Vgs=2.5，Vds=2.5，Vth=0.55，W/L=20，μ=600，温度=25</p>
                        </div>
                        <button class="sample-btn example-pill" data-set='{"vgs":"2.5","vds":"2.5","vth":"0.55","w_l":"20","mu":"600","cox":"0.345","lam":"0.02","temperature":"25","corner":"FF"}'>填入</button>
                    </div>
                </div>
            </div>

            <div class="right-stack">
                {% if save_status == "saved" %}
                    <div class="notice-bar success">本次仿真已自动保存到你的历史记录中。</div>
                {% elif save_status == "guest" %}
                    <div class="notice-bar warn">当前未登录。本次结果可查看，但不会保存到历史记录。</div>
                {% endif %}

                {% if result %}
                    <div class="metric-row">
                        <div class="metric-card panel-cut">
                            <span>工作区</span>
                            <strong class="region-badge {{ region_class(result.region) }}">{{ result.region }}</strong>
                        </div>
                        <div class="metric-card panel-cut">
                            <span>漏极电流</span>
                            <strong>{{ "%.4f"|format(result.ids_ma) }} mA</strong>
                        </div>
                        <div class="metric-card panel-cut">
                            <span>工艺角</span>
                            <strong>{{ param.corner }}</strong>
                        </div>
                    </div>

                    <div class="chart-shell panel-cut">
                        <h4>Id-Vds 输出特性曲线</h4>
                        <div class="chart-box">{{ id_vds_chart | safe }}</div>
                    </div>

                    <div class="chart-shell panel-cut">
                        <h4>Id-Vgs 转移特性曲线</h4>
                        <div class="chart-box">{{ id_vgs_chart | safe }}</div>
                    </div>
                {% else %}
                    <div class="empty-state panel-cut">
                        <i class="bi bi-cpu"></i>
                        <h3>等待运行仿真</h3>
                        <p>在左侧设置参数后，点击“运行仿真”即可查看当前工作点与器件曲线。</p>
                    </div>
                {% endif %}
            </div>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/compare.html": r'''{% extends "base.html" %}
{% block title %}对比分析{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">Comparison</span>
            <h1>工艺角与温度对比分析</h1>
            <p>比较不同工艺角与温度条件下器件输出曲线的变化趋势。</p>
        </div>

        <div class="layout-grid">
            <div class="left-stack">
                <div class="panel-cut form-card">
                    <h4>基础参数</h4>
                    <form method="post">
                        <div class="form-grid">
                            <div><label>Vgs / V</label><input type="number" step="any" name="vgs" value="{{ param.vgs }}"></div>
                            <div><label>Vds / V</label><input type="number" step="any" name="vds" value="{{ param.vds }}"></div>
                            <div><label>Vth / V</label><input type="number" step="any" name="vth" value="{{ param.vth }}"></div>
                            <div><label>W/L</label><input type="number" step="any" name="w_l" value="{{ param.w_l }}"></div>
                            <div><label>μ</label><input type="number" step="any" name="mu" value="{{ param.mu }}"></div>
                            <div><label>Cox</label><input type="number" step="any" name="cox" value="{{ param.cox }}"></div>
                            <div><label>λ</label><input type="number" step="any" name="lam" value="{{ param.lam }}"></div>
                            <div><label>温度 / ℃</label><input type="number" step="any" name="temperature" value="{{ param.temperature }}"></div>
                            <input type="hidden" name="corner" value="TT">
                        </div>
                        <button class="action-btn primary full-btn" type="submit">生成对比曲线</button>
                    </form>
                </div>

                <div class="panel-cut analysis-list">
                    <h4>分析提示</h4>
                    <ul>
                        <li>FF 工艺角：迁移率提高、阈值电压降低，电流通常最大。</li>
                        <li>TT 工艺角：典型工艺条件，作为标准参考。</li>
                        <li>SS 工艺角：迁移率降低、阈值电压升高，电流通常最小。</li>
                        <li>温度升高：迁移率下降，因此输出电流整体减小。</li>
                    </ul>
                </div>
            </div>

            <div class="right-stack">
                {% if corner_chart %}
                    <div class="chart-shell panel-cut">
                        <h4>工艺角对比</h4>
                        <div class="chart-box">{{ corner_chart | safe }}</div>
                    </div>

                    <div class="chart-shell panel-cut">
                        <h4>温度对比</h4>
                        <div class="chart-box">{{ temp_chart | safe }}</div>
                    </div>

                    <div class="panel-cut compare-summary">
                        <h4>自动分析结论</h4>
                        <div class="summary-grid">
                            {% for item in analysis_items %}
                                <div class="summary-item">{{ item }}</div>
                            {% endfor %}
                        </div>
                    </div>
                {% else %}
                    <div class="empty-state panel-cut">
                        <i class="bi bi-diagram-3"></i>
                        <h3>等待生成对比结果</h3>
                        <p>输入基础参数后，系统将生成工艺角与温度对比曲线。</p>
                    </div>
                {% endif %}
            </div>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/report.html": r'''{% extends "base.html" %}
{% block title %}分析报告{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">Report</span>
            <h1>智能仿真分析报告</h1>
            <p>根据最近一次仿真结果自动生成结构化分析内容。</p>
        </div>

        {% if report %}
            <div class="report-grid">
                <div class="report-section panel-cut">
                    <h4>仿真时间</h4>
                    <p>{{ report.created_at }}</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>输入参数</h4>
                    <div class="input-table">
                        {% for label, value in report.input_rows %}
                            <div class="input-row">
                                <span>{{ label }}</span>
                                <strong>{{ value }}</strong>
                            </div>
                        {% endfor %}
                    </div>
                </div>

                <div class="report-section panel-cut">
                    <h4>工作区判断</h4>
                    <p><span class="region-badge {{ region_class(report.region) }}">{{ report.region }}</span></p>
                    <p>{{ report.region_note }}</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>电流结果</h4>
                    <p class="big-number">{{ "%.4f"|format(report.ids_ma) }} mA</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>工艺角影响</h4>
                    <p>{{ report.corner_note }}</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>温度影响</h4>
                    <p>{{ report.temperature_note }}</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>模型说明</h4>
                    <p>{{ report.model_note }}</p>
                </div>

                <div class="report-section panel-cut">
                    <h4>结论</h4>
                    <p>{{ report.conclusion }}</p>
                </div>
            </div>

            <div class="action-row">
                <a class="action-btn primary" href="{{ url_for('export_csv') }}">导出 CSV</a>
                <a class="action-btn secondary" href="{{ url_for('simulate') }}">返回仿真</a>
                <a class="action-btn secondary" href="{{ url_for('history') }}">查看历史记录</a>
            </div>
        {% else %}
            <div class="empty-state panel-cut">
                <i class="bi bi-file-earmark-text"></i>
                <h3>暂无仿真结果</h3>
                <p>请先进入器件仿真页面运行一次仿真，再回到此处查看智能分析报告。</p>
                <a class="action-btn primary" href="{{ url_for('simulate') }}">去仿真</a>
            </div>
        {% endif %}
    </div>
</section>
{% endblock %}
''',

    "templates/history.html": r'''{% extends "base.html" %}
{% block title %}历史记录{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">History</span>
            <h1>仿真历史记录</h1>
            <p>这里只显示当前登录用户的仿真记录。</p>
        </div>

        {% if records %}
            <div class="panel-cut table-wrap">
                <table class="history-table">
                    <thead>
                        <tr>
                            <th>时间</th>
                            <th>工艺角</th>
                            <th>温度</th>
                            <th>Vgs</th>
                            <th>Vds</th>
                            <th>工作区</th>
                            <th>Id / mA</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in records %}
                        <tr>
                            <td>{{ item.created_at }}</td>
                            <td>{{ item.corner }}</td>
                            <td>{{ item.temperature }} ℃</td>
                            <td>{{ item.vgs }}</td>
                            <td>{{ item.vds }}</td>
                            <td><span class="region-badge {{ region_class(item.region) }}">{{ item.region }}</span></td>
                            <td>{{ "%.4f"|format(item.ids_ma) }}</td>
                            <td class="table-actions">
                                <a href="{{ url_for('record_detail', record_id=item.id) }}">查看</a>
                                <a href="{{ url_for('export_record', record_id=item.id) }}">导出</a>
                                <form method="post" action="{{ url_for('remove_record', record_id=item.id) }}" onsubmit="return confirm('确认删除这条记录吗？');">
                                    <button type="submit">删除</button>
                                </form>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        {% else %}
            <div class="empty-state panel-cut">
                <i class="bi bi-clock-history"></i>
                <h3>还没有历史记录</h3>
                <p>登录后运行仿真，系统会自动保存你的结果到这里。</p>
                <a class="action-btn primary" href="{{ url_for('simulate') }}">开始仿真</a>
            </div>
        {% endif %}
    </div>
</section>
{% endblock %}
''',

    "templates/record_detail.html": r'''{% extends "base.html" %}
{% block title %}记录详情{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">Record Detail</span>
            <h1>历史记录详情</h1>
            <p>查看该条仿真记录的结构化分析内容。</p>
        </div>

        <div class="report-grid">
            <div class="report-section panel-cut">
                <h4>记录时间</h4>
                <p>{{ report.created_at }}</p>
            </div>

            <div class="report-section panel-cut">
                <h4>输入参数</h4>
                <div class="input-table">
                    {% for label, value in report.input_rows %}
                        <div class="input-row">
                            <span>{{ label }}</span>
                            <strong>{{ value }}</strong>
                        </div>
                    {% endfor %}
                </div>
            </div>

            <div class="report-section panel-cut">
                <h4>工作区判断</h4>
                <p><span class="region-badge {{ region_class(report.region) }}">{{ report.region }}</span></p>
                <p>{{ report.region_note }}</p>
            </div>

            <div class="report-section panel-cut">
                <h4>电流结果</h4>
                <p class="big-number">{{ "%.4f"|format(report.ids_ma) }} mA</p>
            </div>

            <div class="report-section panel-cut">
                <h4>工艺角影响</h4>
                <p>{{ report.corner_note }}</p>
            </div>

            <div class="report-section panel-cut">
                <h4>温度影响</h4>
                <p>{{ report.temperature_note }}</p>
            </div>

            <div class="report-section panel-cut">
                <h4>模型说明</h4>
                <p>{{ report.model_note }}</p>
            </div>

            <div class="report-section panel-cut">
                <h4>结论</h4>
                <p>{{ report.conclusion }}</p>
            </div>
        </div>

        <div class="action-row">
            <a class="action-btn primary" href="{{ url_for('export_record', record_id=record.id) }}">导出 CSV</a>
            <a class="action-btn secondary" href="{{ url_for('history') }}">返回历史记录</a>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/login.html": r'''{% extends "base.html" %}
{% block title %}登录{% endblock %}

{% block content %}
<section class="auth-section">
    <div class="container">
        <div class="auth-card panel-cut">
            <div class="section-kicker">Login</div>
            <h1>登录你的账号</h1>
            <p>登录后可自动保存仿真记录，并查看历史数据。</p>

            <form method="post" class="auth-form">
                <label>用户名</label>
                <input type="text" name="username" placeholder="请输入用户名" required>

                <label>密码</label>
                <input type="password" name="password" placeholder="请输入密码" required>

                <button type="submit" class="action-btn primary full-btn">登录</button>
            </form>

            <p class="auth-tip">还没有账号？<a href="{{ url_for('register') }}">立即注册</a></p>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/register.html": r'''{% extends "base.html" %}
{% block title %}注册{% endblock %}

{% block content %}
<section class="auth-section">
    <div class="container">
        <div class="auth-card panel-cut">
            <div class="section-kicker">Register</div>
            <h1>创建新账号</h1>
            <p>注册后即可使用仿真记录保存、历史查看和导出功能。</p>

            <form method="post" class="auth-form">
                <label>用户名</label>
                <input type="text" name="username" placeholder="至少 3 个字符" required>

                <label>密码</label>
                <input type="password" name="password" placeholder="至少 6 个字符" required>

                <button type="submit" class="action-btn primary full-btn">注册</button>
            </form>

            <p class="auth-tip">已经有账号？<a href="{{ url_for('login') }}">去登录</a></p>
        </div>
    </div>
</section>
{% endblock %}
''',

    "templates/about.html": r'''{% extends "base.html" %}
{% block title %}项目说明{% endblock %}

{% block content %}
<section class="page-section">
    <div class="container">
        <div class="page-head">
            <span class="section-kicker">About Platform</span>
            <h1>平台说明</h1>
            <p>这里介绍平台的核心能力、模型范围与使用边界。</p>
        </div>

        <div class="report-grid">
            <div class="report-section panel-cut">
                <h4>平台定位</h4>
                <p>本平台是一个面向用户的半导体器件仿真分析平台，支持参数化仿真、曲线可视化、智能分析报告和历史记录管理。</p>
            </div>
            <div class="report-section panel-cut">
                <h4>模型范围</h4>
                <p>当前版本主要基于 MOSFET Level-1 教学简化模型，适合课程学习、趋势分析和前期理解，不用于高精度工业级仿真。</p>
            </div>
            <div class="report-section panel-cut">
                <h4>用户功能</h4>
                <p>支持游客仿真、登录保存、仿真历史查看、CSV 导出、工艺角与温度对比分析等功能。</p>
            </div>
            <div class="report-section panel-cut">
                <h4>技术实现</h4>
                <p>后端采用 Flask，数据存储使用 SQLite，图表由 Plotly 生成，界面以 Bootstrap 与自定义 CSS 组成。</p>
            </div>
            <div class="report-section panel-cut">
                <h4>结果说明</h4>
                <p>曲线与分析结果用于帮助理解器件参数之间的关系，页面中的“智能报告”基于规则与仿真结果自动生成。</p>
            </div>
            <div class="report-section panel-cut">
                <h4>后续扩展</h4>
                <p>后续可继续扩展 PMOS、二极管、BJT 模型，以及更高阶的报告生成、筛选检索和多模型管理能力。</p>
            </div>
        </div>
    </div>
</section>
{% endblock %}
''',

    "static/js/main.js": r'''// static/js/main.js
// 处理示例参数一键填入功能

document.addEventListener("DOMContentLoaded", function () {
    const exampleButtons = document.querySelectorAll(".example-pill");
    const form = document.getElementById("simulation-form");

    exampleButtons.forEach(btn => {
        btn.addEventListener("click", function () {
            const data = JSON.parse(this.dataset.set);
            if (!form) return;

            Object.keys(data).forEach(key => {
                const target = form.querySelector(`[name="${key}"]`);
                if (target) {
                    target.value = data[key];
                }
            });
        });
    });
});
''',

    "static/css/style.css": r'''/* ========== 全局风格：半导体实验台 / 仿真控制台 ========== */

:root {
    --bg: #07101f;
    --bg-soft: #0b1730;
    --panel: rgba(11, 23, 48, 0.78);
    --panel-2: rgba(14, 29, 56, 0.88);
    --line: rgba(90, 137, 203, 0.22);
    --text: #e7efff;
    --muted: #8fa4c6;
    --cyan: #46d5ff;
    --orange: #ff9d4d;
    --green: #2dd4a8;
    --red: #8a95a8;
    --shadow: 0 18px 50px rgba(0, 0, 0, 0.28);
    --radius: 22px;
}

* {
    box-sizing: border-box;
}

html, body {
    margin: 0;
    padding: 0;
    background:
        radial-gradient(circle at top right, rgba(70, 213, 255, 0.16), transparent 22%),
        radial-gradient(circle at bottom left, rgba(255, 157, 77, 0.12), transparent 18%),
        linear-gradient(180deg, #07101f 0%, #081427 100%);
    color: var(--text);
    font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
    min-height: 100%;
}

body {
    position: relative;
}

.page-noise {
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
    background-size: 28px 28px;
    pointer-events: none;
    opacity: 0.15;
    z-index: 0;
}

a {
    text-decoration: none;
}

.container, .main-wrap, .site-nav, .site-footer {
    position: relative;
    z-index: 1;
}

.site-nav {
    padding: 18px 0 8px;
}

.nav-shell {
    background: rgba(8, 20, 40, 0.82);
    border: 1px solid var(--line);
    border-radius: 999px;
    box-shadow: var(--shadow);
    padding: 14px 20px;
    display: flex;
    gap: 18px;
    align-items: center;
    justify-content: space-between;
    backdrop-filter: blur(12px);
}

.brand-mark {
    display: flex;
    align-items: center;
    gap: 12px;
    color: var(--text);
    min-width: 260px;
}

.brand-icon {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    background: linear-gradient(135deg, rgba(70, 213, 255, 0.20), rgba(255, 157, 77, 0.18));
    border: 1px solid rgba(70, 213, 255, 0.3);
    color: var(--cyan);
    font-size: 22px;
}

.brand-mark strong {
    display: block;
    font-size: 18px;
    letter-spacing: 0.3px;
}

.brand-mark small {
    color: var(--muted);
    display: block;
    margin-top: 2px;
}

.nav-links {
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
}

.nav-links a {
    color: var(--muted);
    font-size: 14px;
    transition: 0.2s ease;
}

.nav-links a:hover {
    color: var(--text);
}

.nav-user {
    display: flex;
    gap: 10px;
    align-items: center;
}

.user-chip {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 14px;
    border-radius: 999px;
    background: rgba(70, 213, 255, 0.12);
    color: var(--cyan);
    border: 1px solid rgba(70, 213, 255, 0.18);
    font-size: 14px;
}

.nav-btn, .action-btn {
    border-radius: 999px;
    padding: 10px 16px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: 0.2s ease;
    border: 1px solid transparent;
    cursor: pointer;
}

.nav-btn.ghost, .action-btn.secondary {
    color: var(--text);
    background: rgba(255,255,255,0.04);
    border-color: rgba(255,255,255,0.1);
}

.nav-btn.solid, .action-btn.primary {
    color: #03101d;
    background: linear-gradient(90deg, var(--cyan), #7de8ff);
    font-weight: 700;
}

.nav-btn:hover, .action-btn:hover {
    transform: translateY(-1px);
}

.main-wrap {
    min-height: calc(100vh - 160px);
}

.site-footer {
    padding: 24px 0 38px;
}

.footer-shell {
    display: flex;
    justify-content: space-between;
    color: var(--muted);
    font-size: 14px;
    border-top: 1px solid rgba(255,255,255,0.08);
    padding-top: 22px;
}

.flash-stack {
    margin-top: 10px;
}

.hero-wrap {
    padding: 34px 0 28px;
}

.hero-grid {
    display: grid;
    grid-template-columns: 1.35fr 0.95fr;
    gap: 24px;
    align-items: stretch;
}

.panel-cut {
    position: relative;
    background: linear-gradient(180deg, rgba(12, 25, 50, 0.96), rgba(8, 19, 38, 0.92));
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
}

.panel-cut::after {
    content: "";
    position: absolute;
    top: 0;
    right: 0;
    width: 84px;
    height: 84px;
    background: linear-gradient(135deg, rgba(70, 213, 255, 0.16), transparent 60%);
    clip-path: polygon(100% 0, 0 0, 100% 100%);
    pointer-events: none;
}

.hero-copy, .hero-console {
    padding: 34px;
}

.eyebrow, .section-kicker, .mono-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    color: var(--cyan);
    font-size: 12px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 8px 12px;
    border: 1px solid rgba(70, 213, 255, 0.2);
    border-radius: 999px;
    background: rgba(70, 213, 255, 0.08);
}

.display-title {
    font-size: clamp(38px, 5vw, 62px);
    line-height: 1.05;
    margin: 18px 0 18px;
    letter-spacing: -0.03em;
    max-width: 9.5em;
}

.lead-text {
    color: #bfd0eb;
    font-size: 18px;
    line-height: 1.8;
    max-width: 760px;
}

.hero-actions {
    margin-top: 28px;
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.status-row {
    margin-top: 28px;
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.status-chip {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    border-radius: 999px;
    background: rgba(255,255,255,0.04);
    color: #dbe7fb;
    border: 1px solid rgba(255,255,255,0.08);
    font-size: 14px;
}

.dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    display: inline-block;
}
.dot.cyan { background: var(--cyan); }
.dot.orange { background: var(--orange); }
.dot.green { background: var(--green); }

.console-head {
    display: flex;
    gap: 10px;
    margin-bottom: 18px;
}

.mono-tag.alt {
    color: var(--orange);
    border-color: rgba(255, 157, 77, 0.25);
    background: rgba(255, 157, 77, 0.09);
}

.console-display {
    min-height: 100%;
    display: flex;
    flex-direction: column;
    gap: 22px;
    justify-content: center;
}

.console-core {
    min-height: 190px;
    display: grid;
    place-items: center;
    border-radius: 24px;
    background:
        radial-gradient(circle, rgba(70,213,255,0.12), transparent 45%),
        rgba(255,255,255,0.02);
    border: 1px solid rgba(70, 213, 255, 0.12);
    position: relative;
}

.console-core i {
    font-size: 92px;
    color: var(--cyan);
    position: relative;
    z-index: 2;
}

.chip-ring {
    position: absolute;
    width: 164px;
    height: 164px;
    border-radius: 50%;
    border: 1px dashed rgba(70, 213, 255, 0.28);
    box-shadow: 0 0 0 14px rgba(70,213,255,0.04), 0 0 0 28px rgba(255,157,77,0.02);
}

.console-lines {
    display: grid;
    gap: 14px;
}

.console-lines div {
    padding: 16px;
    border-radius: 18px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
}

.console-lines label {
    display: block;
    color: var(--muted);
    margin-bottom: 8px;
    font-size: 13px;
}

.console-lines strong {
    font-size: 16px;
    color: var(--text);
}

.content-section, .page-section, .auth-section {
    padding: 30px 0;
}

.compact-top {
    padding-top: 8px;
}

.section-head {
    margin-bottom: 24px;
}

.section-head h2, .page-head h1, .auth-card h1 {
    margin-top: 10px;
    margin-bottom: 0;
    font-size: 34px;
}

.page-head p, .auth-card p {
    margin-top: 10px;
    color: var(--muted);
    font-size: 16px;
}

.feature-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}

.feature-card, .flow-step, .scenario-card, .tech-list, .form-card, .formula-card,
.sample-card, .metric-card, .chart-shell, .analysis-list, .compare-summary,
.report-section, .auth-card, .table-wrap, .empty-state {
    padding: 24px;
}

.icon-box {
    width: 52px;
    height: 52px;
    border-radius: 16px;
    display: grid;
    place-items: center;
    font-size: 24px;
    margin-bottom: 16px;
    background: linear-gradient(135deg, rgba(70,213,255,0.18), rgba(255,157,77,0.16));
    border: 1px solid rgba(70,213,255,0.16);
    color: var(--cyan);
}

.feature-card h4, .chart-shell h4, .form-card h4, .formula-card h4,
.sample-card h4, .analysis-list h4, .compare-summary h4, .report-section h4,
.auth-card h1, .scenario-card h5, .flow-step h5, .tech-row strong {
    color: var(--text);
    margin-bottom: 12px;
}

.feature-card p, .flow-step p, .scenario-card p, .analysis-list li, .summary-item,
.report-section p, .report-section li, .muted-note, .empty-state p {
    color: var(--muted);
    line-height: 1.75;
}

.process-flow {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 16px;
}

.flow-step span {
    display: inline-flex;
    width: 42px;
    height: 42px;
    border-radius: 50%;
    align-items: center;
    justify-content: center;
    margin-bottom: 14px;
    background: rgba(70,213,255,0.12);
    color: var(--cyan);
    font-weight: 700;
}

.two-col-grid {
    display: grid;
    grid-template-columns: 1.1fr 0.9fr;
    gap: 24px;
}

.scenario-stack {
    display: grid;
    gap: 16px;
}

.tech-list {
    display: grid;
    gap: 12px;
}

.tech-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 0;
    border-bottom: 1px dashed rgba(255,255,255,0.08);
}

.tech-row span {
    color: var(--muted);
}

.layout-grid {
    display: grid;
    grid-template-columns: 390px 1fr;
    gap: 22px;
}

.left-stack, .right-stack {
    display: grid;
    gap: 18px;
}

.form-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
}

.form-grid .full {
    grid-column: 1 / -1;
}

.form-card label, .auth-form label {
    display: block;
    font-size: 13px;
    color: #a8bddf;
    margin-bottom: 8px;
}

.form-card input, .form-card select, .auth-form input {
    width: 100%;
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(255,255,255,0.04);
    color: var(--text);
    border-radius: 14px;
    padding: 12px 14px;
    outline: none;
}

.form-card input:focus, .form-card select:focus, .auth-form input:focus {
    border-color: rgba(70, 213, 255, 0.45);
    box-shadow: 0 0 0 3px rgba(70, 213, 255, 0.08);
}

.full-btn {
    width: 100%;
    margin-top: 18px;
    border: none;
}

.formula-list {
    padding-left: 18px;
    color: var(--muted);
    line-height: 1.9;
}

.sample-item {
    display: flex;
    justify-content: space-between;
    gap: 14px;
    align-items: center;
    padding: 14px 0;
    border-bottom: 1px dashed rgba(255,255,255,0.08);
}

.sample-item:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.sample-item strong {
    color: var(--text);
}

.sample-item p {
    margin: 6px 0 0;
    color: var(--muted);
    font-size: 14px;
}

.sample-btn {
    border: 1px solid rgba(70,213,255,0.2);
    background: rgba(70,213,255,0.08);
    color: var(--cyan);
    border-radius: 999px;
    padding: 8px 14px;
    cursor: pointer;
}

.notice-bar {
    padding: 14px 18px;
    border-radius: 16px;
    font-size: 14px;
    border: 1px solid;
}

.notice-bar.success {
    background: rgba(45, 212, 168, 0.09);
    color: #7ff0cb;
    border-color: rgba(45, 212, 168, 0.22);
}

.notice-bar.warn {
    background: rgba(255, 157, 77, 0.10);
    color: #ffc58d;
    border-color: rgba(255,157,77,0.20);
}

.metric-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
}

.metric-card span {
    display: block;
    color: var(--muted);
    margin-bottom: 8px;
}

.metric-card strong {
    font-size: 22px;
    color: var(--text);
}

.region-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 999px;
    padding: 8px 14px;
    font-size: 14px;
    font-weight: 700;
}

.region-off {
    background: rgba(138,149,168,0.18);
    color: #d8dee8;
    border: 1px solid rgba(138,149,168,0.25);
}

.region-linear {
    background: rgba(70,213,255,0.16);
    color: var(--cyan);
    border: 1px solid rgba(70,213,255,0.25);
}

.region-sat {
    background: rgba(45,212,168,0.16);
    color: #7bf1cc;
    border: 1px solid rgba(45,212,168,0.25);
}

.region-default {
    background: rgba(255,255,255,0.08);
    color: var(--text);
}

.chart-box {
    background: white;
    border-radius: 18px;
    padding: 10px;
    overflow: hidden;
}

.analysis-list ul {
    padding-left: 18px;
    margin-bottom: 0;
}

.summary-grid {
    display: grid;
    gap: 12px;
}

.summary-item {
    padding: 14px 16px;
    border-radius: 16px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
}

.empty-state {
    min-height: 300px;
    display: grid;
    place-items: center;
    text-align: center;
}

.empty-state i {
    font-size: 58px;
    color: var(--cyan);
    margin-bottom: 12px;
}

.report-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
}

.input-table {
    display: grid;
    gap: 10px;
}

.input-row {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px dashed rgba(255,255,255,0.08);
}

.input-row span {
    color: var(--muted);
}

.big-number {
    font-size: 34px;
    color: var(--cyan);
    font-weight: 700;
}

.action-row {
    margin-top: 24px;
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.auth-section .container {
    display: flex;
    justify-content: center;
}

.auth-card {
    width: 100%;
    max-width: 520px;
    margin-top: 16px;
}

.auth-form {
    margin-top: 22px;
    display: grid;
    gap: 12px;
}

.auth-tip {
    margin-top: 16px;
    color: var(--muted);
}

.auth-tip a {
    color: var(--cyan);
}

.table-wrap {
    overflow-x: auto;
}

.history-table {
    width: 100%;
    border-collapse: collapse;
    color: var(--text);
}

.history-table th, .history-table td {
    padding: 14px 12px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    white-space: nowrap;
    text-align: left;
}

.history-table th {
    color: #b9cae3;
    font-weight: 600;
}

.table-actions {
    display: flex;
    gap: 10px;
    align-items: center;
}

.table-actions a, .table-actions button {
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(255,255,255,0.04);
    color: var(--text);
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 13px;
    cursor: pointer;
}

.table-actions form {
    margin: 0;
}

@media (max-width: 1200px) {
    .hero-grid,
    .two-col-grid,
    .layout-grid,
    .feature-grid,
    .process-flow,
    .report-grid,
    .metric-row {
        grid-template-columns: 1fr;
    }

    .nav-shell {
        border-radius: 28px;
        flex-direction: column;
        align-items: flex-start;
    }

    .nav-links, .nav-user {
        width: 100%;
        flex-wrap: wrap;
    }
}

@media (max-width: 768px) {
    .display-title {
        font-size: 36px;
    }

    .form-grid {
        grid-template-columns: 1fr;
    }

    .footer-shell {
        flex-direction: column;
        gap: 8px;
    }

    .feature-grid,
    .process-flow,
    .report-grid,
    .metric-row {
        grid-template-columns: 1fr;
    }
}
'''
}


def write_file(path, content):
    file_path = BASE / path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")


for path, content in files.items():
    write_file(path, content)

print("2.0 基础版升级完成！")
print("已升级：登录注册、SQLite、历史记录、导出 CSV、全新 UI。")
print("下一步请执行：")
print("py -m pip install -r requirements.txt")
print("py app.py")
print("浏览器访问：http://127.0.0.1:5000")