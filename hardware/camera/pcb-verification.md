# H743 OV5640 主板阶段核对

## 当前 EasyEDA 对象

- 项目仍是 `lmPadTab‘14inch`，项目 UUID `2de34fa0d0164348827ecd8c1c0add3b`。
- 当前唯一板卡为 `H743-Camera`，唯一 PCB 文档为 `lmCam-4L`，PCB UUID `82a1caae0cc65fc9`。
- 旧的 `H616-PCB`、`H616-PCB_1` 及旧板卡对象已从项目对象清单删除。
- 当前板框是矩形，中心线尺寸为 3937 × 3150 mil，约 100 × 80 mm，满足“不要方板”的要求。

## 叠层与制造目标

- 原生读回 `copperLayerCount: 4`。
- 顶层与底层为信号层，Inner1 已命名为 `L2 GND Plane`，Inner2 已命名为 `L3 PWR Plane`。
- 目标工艺是 FR-4、四层、1.6 mm、OSP。实际下单前仍需在嘉立创订单页确认当前优惠活动、板厚和 OSP 选项。
- 100 × 80 mm 控制在常见 1–4 层 100 × 100 mm 原型优惠尺寸以内。嘉立创当前四层能力页列出 OSP、3.5/3.5 mil 多层最小线宽线距能力，设计规则仍按 4/4 mil 保守设置。
- 本板没有使用盲埋孔、树脂塞孔或 Via-in-Pad。四层 OSP 的过孔结构按普通机械通孔规划。

## 原理图同步结果

- 新 PCB 通过 `pcb.import_changes` 从 `H743-Camera` 原理图重新生成。
- 当前原理图中带封装的器件只有 `U1 STM32H743ZIT6` 和 `U2 W9825G6KH-6`，PCB 读回 2 个器件。
- 当前原理图读回 `netCount: 0`，没有可导出的网表。`pcb.export.dsn` 因无网络返回无文件，所以本轮没有进行自动布线，也没有伪造铜线。
- OV5640、屏幕、SD 卡、SWD、GPIO、电源弯排针和去耦器件尚未进入当前原理图，因此没有被自动生成到新 PCB。要继续布线，必须先把这些器件、封装和真实网络补回原理图，再重新执行变更导入。

## 已执行检查

- `pcb.stackup.set` 返回 `setCount: true`、`verified: true`。
- `pcb.outline.set` 返回 `allInside: true`，矩形板框四边闭合并锁定。
- `pcb.save` 返回 `saved: true`，随后完成页面重载并读回同一项目和 PCB。
- 原生 `pcb.drc.check(strict=true)` 返回 `passed: true`、`violations: []`。这个结果只覆盖当前两个器件和零网络的空板状态。
- `pcb.report` 返回 `netCount: 0`，无差分对和等长组。

## 不能宣称的项目

- 当前板不是可打样完成版，因为相机、显示、存储、电源和下载接口仍未在原理图中建立连接。
- 当前没有铜线、过孔、铺铜、阻抗计算或自动布线结果。DRC 通过不能替代完整网表、回流、时序和实物接口检查。
- 嘉立创四层 OSP 目标已写入设计约束，最终免费打样资格要以当日订单页的活动规则和工程审核结果为准。

## 下一步唯一入口

在 `H743-Camera` 原理图中补齐真实器件和网络，保存后对唯一 PCB `lmCam-4L` 执行 `pcb.import_changes`。导入后重新核对封装、板框、四层叠层、45°布线、3W 间距、回流路径、铺铜和原生 DRC，再导出制造文件。
