# H743 OV5640 主板阶段核对

日期：2026-12-24

## 当前 EasyEDA 对象

- 项目：`lmPadTab‘14inch`，项目 UUID `2de34fa0d0164348827ecd8c1c0add3b`
- PCB：`H743-Camera-PCB`，文档 UUID `a5fb3d899ef51e8f`
- 目标器件：STM32H743ZIT6、W9825G6KH-6、OV5640 DVP、SPI 显示/FT6336 触摸接口、推入弹出式 MicroSD、SWD、右侧 GPIO 排针
- 板框：82.50 mm × 56.50 mm，保持扁长矩形
- U2 W9825G6KH-6：旋转 90° 竖向放置，位于 U3 左侧
- U6 GPIO：右侧 90° 弯排针，弯脚朝板外

## 叠层和铺铜

- 四层板
- Top：GND 铺铜
- Inner1：GND 参考层
- Inner2：PWR 参考层
- Bottom：3V3 铺铜
- 目标工艺为四层 OSP。实际下单前仍须以嘉立创当日订单页的板厚、OSP 和免费活动条件为准。

## 已执行检查

- POWER、DRAM、IO、PREP 原理图检查通过，浮空引脚 0，悬空导线 0。
- 39 条 SDRAM 网络逐网核对，每条均有 U2 和 U3 两个端点。
- 8-pass Freerouting 结果已恢复到 PCB，保存并重载后运行原生 `pcb.drc.check`。
- 当前原生 DRC：6 个连接错误，0 个净距错误，0 个短路错误。
- 6 个连接错误只涉及 `SDRAM_CS`、`SDRAM_DQ10`、`CAM_D2`，每条网络各有两个未连接端点。
- 当前没有把板卡标记为完成布线或可直接打样。

## 未验证项

- 三条残网的最终布线和完整 DRC 清零。
- 实物器件尺寸、插拔包络、外壳装配和电源仓线束。
- 四层板实际介质厚度、铜厚、介电常数、阻抗和时序等长。
- Gerber、钻孔、BOM、贴片坐标和制造文件一致性。
- 电源仓真实输出电流和保护能力。

详细试验记录见 `docs/pcb-verification-2026-12-24.md`。
