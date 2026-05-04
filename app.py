# app.py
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
