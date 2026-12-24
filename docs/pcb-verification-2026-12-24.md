# lmCam PCB 验证记录

日期：2026-12-24

## 本轮输入

- EasyEDA 工程：`lmPadTab‘14inch`
- PCB 文档：`a5fb3d899ef51e8f`
- 目标器件：STM32H743ZIT6、W9825G6KH-6、OV5640 DVP、SPI 屏幕接口、FT6336 触摸接口、推入弹出式 MicroSD、SWD、GPIO 排针
- 板框：82.50 mm × 56.50 mm
- U2：W9825G6KH-6，已旋转 90° 竖向放置，便于地址/数据分组走线和手工焊接
- U6：右侧双排排针，旋转 90°，弯脚朝板外右侧
- 铺铜：Top GND。Bottom 3V3 仅保留右下局部分区（x=2700–3198 mil、y=1500–2174 mil），用于避开 CAM_D2；不是完整电源平面。

## 已执行

- 四页原理图检查。POWER、DRAM、IO、PREP 均通过，浮空引脚为 0，悬空导线为 0。
- 原理图同步到 PCB。当前 PCB 14 个封装、179 个网络。
- 修正旧网表中 SDRAM 与 H743 FMC 的错误映射，并重新导入 PCB。
- 逐网核对 U2 与 U3 的 39 条 SDRAM 网络，确认每条网络均有且只有两个端点。
- U6 从 x=2900 mil 移到 x=3100 mil。移动后保持旋转 90°，包络为 x=2996.576–3203.431 mil、y=44.999–2055.001 mil。
- 删除铺铜后运行 Freerouting，得到一份无布线违规的 SES。导入到干净 PCB 后恢复 Top GND 与 Bottom 3V3，并重建铺铜。
- 第二轮 SES 在干净 PCB 上叠加导入会导致重复铜线，已通过整板 rip-up 清除并恢复到单一、可读回的第一轮路由基线。
- 第三轮自动布线（8 passes）导入到干净 PCB，减少到 3 个未完成连接且 0 个布线违规。随后对 20-pass 临时测试做了独立运行，因耗时过长未导入，正式板未被覆盖。
- 删除了一个靠近 `U3_80 (GPIO_D11)` 的 `SDRAM_DQ15` 过孔，消除了唯一的焊盘到过孔净距错误。
- 清除了后续试走的 `SDRAM_CS`、`SDRAM_DQ10`、`CAM_D2` 临时线段。临时线会造成净距错误，因此不保留。
- 阶段性布局快照：`.easyeda/artifacts/20261225-004321-pcb_snapshot-7e92dbbd.png`。最新快照见本记录末尾。
- 重新引出了 `TP_SCL`、`TP_SDA`、`TP_RST`、`TP_INT` 到 CN1，并补接 CN1 的 `3V3`、GND 以及 SWCLK 的断点。
- 补加了 GND 平面跨层连接和 CN1 到 U6 的 3V3 线束通道，随后保存、重载并重铺铜。
- 对 `SDRAM_DQ10` 做过一次受控的底层候选路径测试。该路径虽能连通该网，但产生 25 个净距错误，已完整删除并恢复基线。
- 对 U5 显示排针临时移到板左下区域做过一次完整 8-pass 自动布线实验。Freerouting 在扇出阶段超时并未生成可用 SES，实验未导入，U5 已恢复到 x=2050 mil、y=1800 mil，正式板仍保持已验证的基线布局。
- 对 `SDRAM_DQ10` 做过多条 Bottom/Inner1/Inner2 局部候选路径测试，均会与既有总线、过孔或电源平面产生净距错误，全部删除。随后整板 rip-up 并重新导入 `/tmp/lmcam-route-mp8.ses` 恢复基线。
- 对 U2（W9825G6KH-6）向左移动到 x=1100 mil、保持 90° 竖向的自动布线实验进行了实际运行。Freerouting 在扇出阶段持续输出零长度 Polyline 警告，未生成可用 SES，实验已停止；U2 已恢复到 x=1300 mil、y=1050 mil、旋转 90°，并重新导入已验证路由基线。
- 对三条残网做了基于实际线、过孔和焊盘几何的底层与内层候选通道搜索。候选线段会产生净距或物理错误，均已删除。最后重新铺铜并确认回到基线状态。该阶段的 8 个连接错误属于历史中间状态，后续回滚试验线后以最新复核结果为准。
- 将已布铜线标记为固定后运行 Freerouting，工具仍在扇出后进入 195 项重路由，未在限定时间内生成可用 SES；该候选未导入，随后用已验证的 8-pass SES 恢复并复核。
- U2 向右移动到 x=1500 mil 的自动布线试验超时且未生成 SES，已恢复 x=1300 mil。旧 SES 首次导入返回成功但未写入铜线，改用副本文件重新导入，保存、重载后曾得到 6 个连接错误、0 个净距错误、0 个短路错误。该结果属于历史中间状态，后续以最新复核结果为准。

## 元器件包络碰撞复核

基于 EasyEDA `pcb.components.list` 返回的渲染包络做了成对相交检查。上一版发现的两处包络重叠已经移开，并在移动后重新读取包络复核。

- `CN1` 已移到 x=2780 mil、y=2050 mil，当前包络为 x=2618.585–2941.415 mil、y=1934.802–2152.124 mil，不再与 `U3`、`U5` 或 `U6` 相交。
- `IDC1` 已移到 x=1650 mil、y=250 mil，当前包络为 x=1422.600–1877.400 mil、y=146.600–353.400 mil，不再与 `U4` 或其他器件相交。
- `U3` 与 `U4` 在包络边缘约 19.9 mil 处相邻，未相交，但没有达到手焊和插拔的舒适余量。

当前成对包络检查结果为 `component_collisions []`。这是器件渲染包络检查，不替代实物插拔、连接器尾壳和外壳装配验证。

## 当前原生 DRC

- 净距错误：0 个。
- 连接错误：最新复核为 16 个叶级报告，包含 3V3、SWDIO、SWCLK、NRST、BOOT0、SDRAM_CS 和 SDRAM_DQ10 的未连接端点。SWDIO 临时补线已回滚，当前仍列为未连接。CAM_D2 的净距和连接错误已清除。
- 短路错误：0 个。
- 当前 CAM_D2 已用底层 45°分段绕开 SDRAM_A7 过孔，并保存、重载、重铺 GND 后复核。底层 3V3 改为右下局部铺铜，未引入净距错误，但仍有 3V3 孤岛。
- 因为仍有连接错误，PCB 目前不标记为已完成布线，也不标记为可直接打样。

## 未验证项

- 真实器件实物尺寸、连接器插拔包络和外壳装配。
- 四层板的物理介质厚度、铜厚、介电常数和阻抗。当前 Inner1、Inner2 被配置为信号参考层，物理 stackup API 没有返回有效配置。
- 线宽、线距、3W 主干间距和时序等长。
- Gerber、钻孔、BOM、贴片坐标和制造文件一致性。
- U1 电源排针仍位于板左上区域，本轮没有改成板底向下的排针。
- 外部电源仓实际输出电流和保护能力仍需实物测量。
- 16 个连接错误需要在当前器件位置下重新布线，并重新运行完整 DRC。

## 检查调用

- EasyEDA `schematic.check`
- EasyEDA `schematic.save`
- EasyEDA `pcb.import_changes`
- EasyEDA `pcb.component.modify`
- EasyEDA `pcb.pour.create`
- EasyEDA `pcb.pour.rebuild`
- EasyEDA `pcb.drc.check`
- EasyEDA `pcb.outline.get`
- EasyEDA `pcb.snapshot`
- EasyEDA `pcb.export.dsn`
- EasyEDA `pcb.import_autoroute`
- EasyEDA `pcb.route.rip_up`
- EasyEDA `pcb.route.delete`
- EasyEDA `pcb.save`
- Freerouting 8-pass 临时路由测试（已导入）
- Freerouting 20-pass 临时路由测试（未导入，因运行时间过长中止）
- 针对当前移位后板框的 Freerouting 200-pass 测试输出零长度 Polyline 警告，已中止且未导入
- 三条残网拆线后的 12-pass 临时路由测试在扇出阶段长时间无结果，未导入；随后已用已验证的 8-pass SES 完整恢复并重新检查。

## 外部资料检查

- Feishu 文档 `O9rNdezCPo3pZFxCap0cxIzNnuf` 已检查。页面是资料/案例展示页，没有发现可安装的 `SKILL.md` 或技能包，因此没有虚构安装结果。
- PCB 技能目录校验已执行，报告 156 个入口可定位。
- EasyEDA `system.page_reload`


## 2026-12-25 最新复核

- `pcb.components.list(includeBBox=true)` 成对包络检查：14 个封装，`component_collisions=[]`。
- 最小包络间隙：U3/U4 为 19.8795 mil，约 0.505 mm。两者没有实体重叠，但对手焊和返修仍偏紧。
- `pcb.drc.check`：Clearance Error 0，Connection Error 16。未连接网络为 3V3、SWDIO、SWCLK、NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- `CAM_D2` 已从原路径改为避开 SDRAM_A7 过孔的底层 45°分段，当前没有净距错误。
- 最新快照：`.easyeda/artifacts/20261225-014229-pcb_snapshot-6f9299ff.png`。
- `catalog.py --check` 已执行，报告 156 个可定位入口。
- Feishu 文档仍未发现可安装的 `SKILL.md` 或技能包。
- 由于仍有 16 个连接错误，当前板不能标记为可直接打板。

### 试验记录

- 使用当前 DSN 运行了独立 Freerouting 试算，限定时间内未生成可用 SES，未导入主板。
- SWDIO 曾尝试从 IDC1 直接引出。试验线经过相邻通孔时产生孔间距错误，已经删除。当前板保留原有 SWDIO 内部段，不保留这次试验线和重复过孔。
- 对 SWCLK、NRST、BOOT0 的临时外绕路径会引入净距错误，已全部删除，正式板未保留这些试验线。

### 2026-12-25 元件碰撞复核更新

- 最新 `pcb.components.list(includeBBox=true)` 返回 14 个封装，成对包络相交结果为 `component_collisions=[]`。
- 最新检查仍为 14 个封装，未发现包络重叠。
- 最小包络间隙是 U3/U4 之间 19.8795 mil，约 0.505 mm。没有重叠，但该位置手焊、清洁和返修空间偏紧，仍需按实物高度和烙铁进入方向复核。
- 最新快照：`.easyeda/artifacts/20261225-014229-pcb_snapshot-6f9299ff.png`。
- 回滚试验线并保存、重载、重铺铜后，原生 DRC 为 0 个净距错误、0 个短路错误、16 个叶级未连接报告。未连接网络为 3V3、SWDIO、SWCLK、NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 当前不能标记为已完成布线或可直接打样。
- 新导出的 DSN 运行 Freerouting 8-pass 试算。工具在扇出后进入 36 条未完成连接，前两次布线迭代为 38 条未完成连接并出现 2 个违规，未生成可接受的 SES，未导入主板。

### 2026-12-25 02:41 最新复核

- `pcb.components.list(includeBBox=true)` 返回 14 个封装，成对包络相交结果为 0 对。
- 最小包络间隙为 U3/U4 之间 19.8795 mil，约 0.505 mm。没有封装重叠，但手焊和返修空间偏紧。
- 回滚误删的 GPIO、SWCLK 试验段后，原生 DRC 为 0 个净距错误、0 个短路错误、8 个连接错误。当前未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 最新快照：`.easyeda/artifacts/20261225-024103-pcb_snapshot-3909acc8.png`。
- 当前不能标记为已完成布线或可直接打样。

### 2026-12-25 02:59 元器件碰撞复核

- 重新读取 14 个 PCB 封装的渲染包络，成对相交/相切检查为 0 对。
- 最近包络间隙为 U3/U4 的 19.8795 mil（约 0.505 mm）。没有实体重叠，但该处手焊和返修空间偏紧，连接器尾壳、插拔方向和外壳仍需实物核对。
- 板框中心线尺寸为 3248.0315 mil × 2224.4094 mil，约 82.50 mm × 56.50 mm。包络均在板框内。
- 当前 `pcb.drc.check` 为 0 个净距错误、0 个短路错误、8 个连接错误。未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 最新快照：`.easyeda/artifacts/20261225-025943-pcb_snapshot-92264aa8.png`。
- 当前不具备直接打板条件。

### 2026-12-25 03:20 恢复后复核

- 已从保存的 02:43 基线路由快照恢复 1539 条导线和 240 个过孔，随后保存、重载并重铺铜。
- 原生 DRC 为 0 个净距错误、0 个短路错误、8 个连接错误，未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 重新读取 14 个封装的渲染包络，成对相交/相切检查为 0 对。
- 最近包络间隙为 U3/U4 的 19.8795 mil（约 0.505 mm）。没有器件碰撞，但手焊和返修空间偏紧。
- 最新快照：`.easyeda/artifacts/20261225-032033-pcb_snapshot-ce309a33.png`。

### 2026-12-25 03:25 最终当前状态复核

- 历史路由对比试验未导入正式板。正式板已恢复到已验证基线，保存、重载并重铺铜完成。
- 原生 DRC 为 0 个净距错误、0 个短路错误、8 个连接错误，未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 14 个封装渲染包络两两相交/相切检查为 0 对。
- 最近包络间隙为 U3/U4 的 19.8795 mil（约 0.505 mm）。没有器件碰撞，但手焊和返修余量偏紧。
- 最新快照：`.easyeda/artifacts/20261225-032520-pcb_snapshot-948b6c43.png`。

### 2026-12-25 03:53 最终复核

- 正式板未导入长时自动布线副本。副本运行 6 轮后仍有 27 条未完成连接，未生成可接受 SES。
- 正式板已保存、重载并重铺铜，原生 DRC 仍为 0 个净距错误、0 个短路错误、8 个连接错误。未连接端点属于 NRST、BOOT0、SDRAM_CS、SDRAM_DQ10。
- 14 个封装渲染包络相交/相切检查为 0 对。U3/U4 最近间隙为 19.8795 mil（约 0.505 mm）。
- 最新快照：`.easyeda/artifacts/20261225-035333-pcb_snapshot-b0a12cbb.png`。

### 2026-12-25 04:06 元器件与 DFM 碰撞复核

- `pcb.components.list --include-bbox` 返回 14 个封装，成对渲染包络相交或相切为 0 对，未发现元器件本体碰撞。
- U3/U4 最近包络间隙 19.8795 mil，约 0.505 mm。两者未重叠，但手焊和返修空间偏紧。
- `pcb check` 报告 9 个铜线/过孔到焊盘的净距错误，另有 8 个原生 DRC 连接错误。该结果说明仍存在布线碰撞风险，不能只依据封装包络判断板卡可制造。
- 当前不能标记为可直接打板，连接器尾壳、插拔方向和器件高度仍需实物核对。
