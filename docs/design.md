# 详细设计文档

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
