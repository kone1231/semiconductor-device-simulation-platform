# 半导体元器件特性分析与交互式可视化系统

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
