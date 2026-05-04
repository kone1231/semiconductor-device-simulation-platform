# services/report_generator.py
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
