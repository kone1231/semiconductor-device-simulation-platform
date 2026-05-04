# services/exporter.py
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
