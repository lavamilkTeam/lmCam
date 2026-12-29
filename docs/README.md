# lmCam 1226DEV1A · 设计资料

原工程中保留一块 H743 相机板。设计已走线并回读，原生 DRC 为零项，补充检查有 43 条警告。**高速 SD、屏幕配合、模组电平和整机供电仍要验证**，投板前先读 [核对记录](verification.md)。

## 看图和接线

| 文件 | 用法 |
| --- | --- |
| [装配与铜层图册](layout.pdf) | 第 1、2 页为正反面，第 3～6 页为 L1～L4，末页按 100% 打印并核准 50 mm 标尺 |
| [六页 A5 原理图](schematic.pdf) | 电源、SDRAM、主控接口、显示与扩展、采集与外设、ESP32 |
| [两页接线图](wiring.pdf) · [可编辑源稿](wiring.typ) | 正面弯排针按焊盘位置排布，背面 U4 按镜头侧视角。液晶和触摸按插入方向标注 |
| [接线与装配说明](board.md) · [逐针接口表](pinout.csv) | 供电、USB、SWD、底面相机、左右弯针与可省略的装配组 |
| [装配空间与 STEP](../3d/README.md) | 天线缺口、机壳固定孔、镜头朝向、屏幕和两条排线的试装基准 |
| [单片机固件](../firmware/README.md) | DCMI 采集和 USB FS UVC 测试程序 |

## 采购与复核

- [物料表](bom.csv) 列出 33 个立创编号、默认和精简用量、分组位号与分仓库存时间。106 个安装位中默认装 99 件，R24～R30 默认不装。国内库存为查询时的记录。
- [元件位置](placement.csv) 是 EDA 原点、安装面与角度。[焊盘表](terminals.csv) 逐个列出实际焊盘，含重复的模组接地焊盘。坐标从顶面看，原点在板框左下，单位 mm。贴片机中心和底面旋转约定需要另行核对。
- [端到端长度](paths.csv) 覆盖除 3V3、GND 以外的 167 个网络，共 220 条端到端路径，含 U9 到触摸供电及上拉的 6 条路径。估算方法、过孔计数、原生检查、风险及首板验证见 [核对记录](verification.md) 和 [四层 OSP 目标](jlc-4layer-osp-design-target.md)。
- 接线图读取逐针接口表和焊盘表，用 Typst 0.14.2 在仓库根目录执行 `typst compile docs/wiring.typ docs/wiring.pdf`。更新针序后应同步复核图中文字。
- [设计要求原文](pcb-design-rules-268.txt) · [CLI 操作约定](eda-cli-only-policy.md)。图册、STEP、BOM 和表格仅供复核，生产时须从同一版原工程生成并核对制板文件。

## 模块资料

[显示与电容触摸](display.pdf) · [可编辑源稿](display.typ) · [泰宇 OV5640](ov5640.pdf) · [可编辑源稿](ov5640.typ) · [摄像头开发笔记](lmCam-ov5640-development-notes.pdf) · [双 18650 外置电源仓](lmCam-power-module-development-datasheet.pdf)

模块图由用户提供的尺寸和照片整理。触摸采用左出线图 A。原理图第 4 页右下方的 U9 为 CN1 和共用 I²C/SCCB 上拉提供 3.0 V。液晶第 4 脚接 3.3 V，11 脚接 RST，12 脚接 GND。背光独立引出，等待额定电流和电压。
