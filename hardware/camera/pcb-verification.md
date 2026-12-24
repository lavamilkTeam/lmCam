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
- Bottom：3V3 仅保留右下局部铺铜（x=2700–3198 mil、y=1500–2174 mil），Top 保持 GND 铺铜。
- 目标工艺为四层 OSP。实际下单前仍须以嘉立创当日订单页的板厚、OSP 和免费活动条件为准。

## 已执行检查

- POWER、DRAM、IO、PREP 原理图检查通过，浮空引脚 0，悬空导线 0。
- 39 条 SDRAM 网络逐网核对，每条均有 U2 和 U3 两个端点。
- 8-pass Freerouting 结果已恢复到 PCB，保存并重载后运行原生 `pcb.drc.check`。
- 当前原生 DRC：最新复核为 16 个连接错误、0 个净距错误、0 个短路错误。CAM_D2 已重新布线并通过净距复核，SWDIO 临时补线已回滚，3V3 底层铺铜保留右下局部区域。
- `CN1`、`IDC1` 移位后，`TP_SCL`、`TP_SDA`、`TP_RST`、`TP_INT`、3V3、GND、SWCLK 和 SWDIO 的迁移引出已补入并复核。当前仍需处理 `3V3`、`SWDIO`、`SWCLK`、`NRST`、`BOOT0`、`SDRAM_CS`、`SDRAM_DQ10` 的 16 个连接错误。
- 当前没有把板卡标记为完成布线或可直接打样。

## 元器件包络复核

- `CN1` 已移动到 U3 右下空区，当前包络不与其他器件相交。
- `IDC1` 已移动到 U4 左侧空区，当前包络不与其他器件相交。
- `U3` 与 `U4` 未相交，但边缘间距约 19.9 mil，低于舒适手焊余量。
- 成对包络检查返回 0 处相交，最小 U3/U4 包络间隙约 0.50 mm。仍需做连接器尾壳、插拔方向和外壳实物包络检查。

## 未验证项

- 移动连接器后的迁移网络最终布线和完整 DRC 清零。
- 实物器件尺寸、插拔包络、外壳装配和电源仓线束。
- 四层板实际介质厚度、铜厚、介电常数、阻抗和时序等长。
- Gerber、钻孔、BOM、贴片坐标和制造文件一致性。
- 电源仓真实输出电流和保护能力。

详细试验记录见 `docs/pcb-verification-2026-12-24.md`。


## 最新元件碰撞与 DRC 记录（2026-12-25）

- 元件包络碰撞：0 对。
- 最小包络间隙：U3/U4 约 19.8795 mil（0.50 mm），未重叠但手焊余量偏紧。
- 原生 DRC：0 个净距错误，16 个连接错误。未连接项为 3V3、SWDIO、SWCLK、NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 最新快照：`.easyeda/artifacts/20261225-014229-pcb_snapshot-6f9299ff.png`。
- 当前不具备直接打板条件。


## 2026-12-25 元件碰撞复核更新

- 元件包络碰撞：0 对。最新 14 个封装的成对包络检查返回 `component_collisions=[]`。
- 最小包络间隙：U3/U4 为 19.8795 mil，约 0.505 mm。两者没有重叠，但手焊和返修余量偏紧。
- 最新快照：`.easyeda/artifacts/20261225-014229-pcb_snapshot-6f9299ff.png`。
- 回滚 SWDIO 临时试验线后，原生 DRC 为 0 个净距错误、0 个短路错误、16 个叶级未连接报告。未连接网络为 3V3、SWDIO、SWCLK、NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 当前仍不具备直接打板条件。

- 新导出的 DSN 运行 Freerouting 8-pass 试算未得到可接受的 SES，前两次迭代仍有 38 条未完成连接并有违规，结果未导入正式板。

## 2026-12-25 02:41 最新复核

- `pcb.components.list(includeBBox=true)` 返回 14 个封装，成对包络相交结果仍为 0 对。
- 最小包络间隙为 U3/U4 之间 19.8795 mil，约 0.505 mm。没有封装重叠，但该位置手焊和返修空间偏紧。
- 回滚误删的 GPIO、SWCLK 试验段后，原生 DRC 为 0 个净距错误、0 个短路错误、8 个连接错误。当前未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 最新快照：`.easyeda/artifacts/20261225-024103-pcb_snapshot-3909acc8.png`。
- 当前仍不能标记为已完成布线或可直接打样。

## 2026-12-25 02:59 元器件碰撞复核

- 使用 EasyEDA `pcb.components.list` 的 `includeBBox=true` 读取 14 个封装渲染包络，并进行两两相交/相切检查。
- 元器件包络相交或相切：0 对。
- 最近包络间隙：U3（STM32H743ZIT6）与 U4（OV5640 排针）之间 19.8795 mil，约 0.505 mm。没有碰撞，但手焊、清洁和返修余量偏紧，仍需按实际连接器尾壳和器件高度试装。
- 板框中心线尺寸为 3248.0315 mil × 2224.4094 mil，约 82.50 mm × 56.50 mm。当前封装包络均落在板框内。
- 原生 `pcb.drc.check`：0 个净距错误、0 个短路错误、8 个连接错误。未连接端点为 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 最新快照：`.easyeda/artifacts/20261225-025943-pcb_snapshot-92264aa8.png`。
- 当前仍不能标记为已完成布线或可直接打样。

## 2026-12-25 03:20 恢复后复核

- 之前的自动布线试算未导入正式板。为核对当前状态，已从已保存的 02:43 基线路由快照恢复 1539 条导线和 240 个过孔，保存、重载并重铺铜。
- `pcb.drc.check` 结果为 0 个净距错误、0 个短路错误、8 个连接错误。未连接端点为 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- `pcb.components.list(includeBBox=true)` 重新读取 14 个封装，包络相交/相切为 0 对。
- 最近包络间隙仍为 U3/U4 的 19.8795 mil，约 0.505 mm。没有器件碰撞，但手焊和返修空间偏紧。
- 最新快照：`.easyeda/artifacts/20261225-032033-pcb_snapshot-ce309a33.png`。
