# 1226DEV1A · 设计核对记录

2026-12-26，嘉立创 EDA 专业版 4.1.128，CLI 1.14.0。原工程中保留 H743-Camera-PCB，未新建或复制工程。设计状态为 **已完成连接、保存并重载验证，尚未投板或实测**。

## 依据和交付边界

- 外设依据为用户提供的 [泰宇 T-OV5640-PCB-V1.0](ov5640.pdf)、[左出线触摸图 A 和 12P 液晶图](display.pdf)、[电源仓](lmCam-power-module-development-datasheet.pdf)、Risym ST-LINK V2 线序照片、双排弯针及顶层 LavaMilk 图样。实物电平、排线和机械配合见 [接线说明](board.md) 与 [装配模型](../3d/README.md)。
- 器件资料包括 [STM32H743 数据手册](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf)、[ST AN4938](https://www.st.com/resource/en/application_note/dm00337873-getting-started-with-stm32h74xi-g-and-stm32h75xi-g-hardware-development-stmicroelectronics.pdf)、[乐鑫模组规格书](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)、原理图库和 [BOM 中各编号对应的商城页面](bom.csv)。
- 2026-12-26 10:15（UTC+8）逐项查询 31 个编号，均有广东现货。较少的有 J2 C2906026 433 件、SIM1 C479741 849 件、X1 C1985574 1,275 件、U2 C62246 1,315 件、U3 C114408 1,916 件。没有将订货、代购或海外货源计入国内数量。库存、起订量与单价随时变化，未锁货或下单。
- [原理图](schematic.pdf)、[铜层和装配图](layout.pdf)、[焊盘](terminals.csv)、[位置](placement.csv)、[针序](pinout.csv)和 [长度](paths.csv) 对应同一版。模型为简化包络。未将工程副本、调试截图、依赖压缩包或生产文件纳入仓库。

## 实施与回读

在 CLI 中先核实窗口、工程、文档与单位，原理图按功能分页、编号、整理网络标签，核实符号端点，随后仅在原板上更新封装与连接。J2 向内移 30 mil，J3 留在左下，底边 U1 向下，右侧 J1、U6、IDC1 向右。前面板为横屏，U4 用背面直排母。SDRAM 和 H7 之间留总线通道，保留紧邻供电脚和参考层的去耦。顶层字标按正面阅读方向重做，含加粗斜体 lmCam 1226DEV1A。

本轮沿用六页原理图上次的检查结果。将各页的器件、引脚和网络与新版 PCB 回读比对，位号、BOM、针序和板框均未改变。通过 CLI 逐网修改原板并核对焊盘和铜线。顶底层没有整面覆铜。最后重建 L2 和 L3 两块铜皮，保存并重载原文档。15:08:12、15:08:16、15:08:28、15:08:31、15:09:14 和 15:10:06（UTC+8）的 `pcb dump --include-copper` 均返回同一个 `semanticSha256`。

```text
3074f9091c0c6a172f3539383d270c3918d952c298232e3d0d2116955908fe66
```

| 检查 | 结果 | 覆盖范围 |
| --- | --- | --- |
| 原理图原生 `sch drc` | 六页各 0 项 | 记录原生返回的 fatal、error、warn、info。未另作硬件仿真 |
| `sch check` 和 `sch bridge-check` | 各页通过 | 悬空引脚、几何网络、孤立网标和跨线检查 |
| `sch layout-lint` | 24、12、9、9、27、16，共 97 件 | 默认非严格模式，未报重叠、过近或越界。未配置额外区域规则 |
| PCB 原生 `pcb drc` | `passed=true`，0 项 | 当前原生规则下未报短路、未布通等违规 |
| `pcb check` | **`passed=false`，0 错误、41 警告、29 提示** | 补充检查，详见下文。未压制告警 |
| 网表及几何 | 97 个位号、583 个焊盘、169 个有效网络 | 其中 167 个非电源网络。14 个 NC 焊盘保留，模组中心接地焊盘按实际图元重复列出 |
| 铜线 | 3,082 段直线、7 段圆弧、352 个过孔 | 234 个信号及检测、76 个 GND、42 个 3V3。信号仅在 L1、L4 |
| 铺铜和几何复核 | L2、L3 各一块连通参考面 | 17 个地、4 个电源通孔焊盘另计。复核镂空、排针补铜和反焊盘 |
| 丝印 | 97 个位号及 153 个独立文字 | 校核朝向、板框、焊盘及钻孔避让。另有 33 条品牌图形轮廓。未见实物油墨样本 |
| `pcb export-dsn --raw` | 本地解析的 211 条路径均可达 | 与板上几何交叉计算，平面长度最大差约 0.00245 mm。没有用 DSN 自动布线或回写 |
| 三维 | 包络 STEP 回读 108 对象、437 实体 | 名义位置无正体积干涉。四次原生 STEP 请求均超时，不具备完整供应商三维校核 |
| 制造 | 未导出 Gerber / NC Drill | 本机 `actions` 未列出对应导出动作，未做 CAM 复查或在线 DFM |

## 路径和手焊空间调整

| 区域 | 调整与复核 |
| --- | --- |
| H7 的 34 路 GPIO | 精简其中 21 路的绕线。整组含选装支路的平面直线总长从 1,820.59 降到 1,736.36 mm，直线从 730 减到 342 段，保留 32 个过孔。按键、串口和普通控制信号不再追求同长 |
| USB FS | D2 向右移 2.286 mm，靠近 U6。D+ 和 D− 的紧耦合水平段增加 4.242 mm。VBUS 检测另用一个过孔让出数据线之间的空间，D2 与 U6 焊盘净距 1.428 mm |
| H7 到 ESP32-S3 | 缩短时钟，按 45° 调整两条数据线。时钟和数据的最大长度差从 6.44 mm 降至 0.001 mm 以内。R24 横放，R25～R28 排齐，后四个电阻的相邻焊盘净距从 0.655 增到 0.884 mm |
| 其他相邻器件 | R13 与 R29 的焊盘净距从 0.539 增到 0.918 mm，R16 与 R17 从 0.513 增到 1.281 mm。整板不同器件同面焊盘的最小净距约 0.780 mm，位于 C30、C33 之间。密脚器件内部另计。已重排受影响的位号和麦克风标记，仍需实物检验烙铁和镊子的操作空间 |

本轮调整的九个器件为 D2（C2687116）、R13（C17414）、R17（C17520）、R24～R28（C17408）和 R29（C17513）。接口端点沿用 U3（C114408）、U6（C2895000）、U7（C2913204）和 J2（C2906026）。详见[位置表](placement.csv)。

## 补充检查的 41 条警告

| 条数 | 类型 | 处理和残余风险 |
| ---: | --- | --- |
| 37 | 去耦距离 | CLI 按最近 3V3 引脚与电容电源焊盘中心距 100 mil 筛选。0805 都在顶层。以引脚反查，U3.72 到 C12 为 4.98 mm，U2.3 到 C29 为 4.68 mm，焊盘边距约 4.14、3.72 mm。模组 U7.2 到 C37 约 2.67 mm，SD 到 C18 约 2.59 mm。需在峰值负载下测近端电源与 VCAP 纹波 |
| 2 | 供电支路线宽 | 3V3 有 10 段低于 9.84 mil，GND 有 29 段低于 19.7 mil。密脚、电容支路最窄 6 mil。低于上述阈值的单段最长分别约 2.93、3.17 mm。主配电走内层，仍需实测回路压降及温升 |
| 1 | 天线净空 | 通用扫描要求覆盖顶边整条带，现板按 U7 的实际天线区挖空并设多层禁布。缺口 X = 1210～3190 mil，Y = 3053～3307 mil，禁布从 Y = 3045.2 mil 开始。按模组图投影，两侧各约 16.15 mm，沿 Y 约 0.28 mm 余量，需复核铣槽公差和外壳 |
| 1 | CN1 与 J2 对插空间 | 通用插头包络按中心距 13.95 mm 与所需 24.73 mm 报警。两者分别朝右和朝左，封装边界仍偏近，必须用实际锁盖和插头试装 |

29 条信息为 28 处元件两端线宽变化、1 处无专用光学定位点。按手焊安排，机贴前另核对拼板定位。未发现补充检查能识别的悬空线头、锐角、重复线、过孔重叠、焊盘内过孔、孤岛、丝印压焊盘或越界。并行耦合告警为 0。波形完整性和插头兼容性不在这套检查的能力内。

## 逐网长度

以[焊盘中心](terminals.csv)为端点按铜箔几何计算，直线按中心线，圆弧按弧长。路径估算 = 平面路径 + 1.6 mm × 换层次数。分支只计到目标端，例如 USB_VBUS 从 D2.5 到 U6.23 换层一次，到 R10.1 换层两次。未等效封装、过孔寄生、连接器、外部模组与线束延迟。小数位用于重算比对，不表示生产精度。

| 组和端点 | 路径估算 mm | 换层及备注 |
| --- | ---: | --- |
| USB D− / D+，U3 经 D2 到 U6 | 18.0766 / 18.0766 | 0 / 0，原生差分组偏差 0 |
| SDRAM DQ0～7 和 LDQM | 41.2996～41.3005，44.7196 | 每条 2 次，低字节内有位序交换 |
| SDRAM DQ8～15 和 UDQM | 44.3942～44.4033，52.1573 | 每条 2 次 |
| SDRAM 地址与 Bank、控制，时钟 | 40.4784～47.9526，45.9409 | 每条 2 次 |
| SD_CLK、CMD、D0～D3 到 SIM1 | 98.8246～98.8256 | 依次 0、2、4、4、4、4 次。不含到上拉电阻的额外分支 |
| DCMI D0～D7、PCLK、HS、VS 到 U4 | 77.1084～77.1095 | 数据各 1 次，PCLK 0 次，HS 2 次，VS 3 次 |
| 液晶 SCK / MOSI，RST / DC / CS | 58.9271～58.9275，75.7176～75.7181 | 时钟与数据一组，三条控制线一组 |
| 共用 SCL / SDA 到 CN1、U4 | 58.1954、69.9735 | 到两个插座分别匹配，各 2、3 次 |
| SWDIO / SWCLK | 41.7755 / 41.7748 | 均为顶层直达 |
| ESP32 SPI3，U3 到 U7 | SCK、MOSI、MISO 各 23.4272 | 三条主路径均在 L1，各有一个去往选装电阻的支路过孔。CS 30.3373，换层两次。RDY 21.8168，主路径不换层 |
| GPIO 同组引出例 | PG9～PG14 到 U6 为 31.3061～40.3022 | 选装 UART 经 R29、R30 分支，线束长度另计 |

`pcb net-path` 返回 204 条中心线路径、5 条铜面接触回退结果。部分测量会省略焊盘内的一截铜线，表格统一使用中心到中心的几何长度。USB 数据对和三条 SPI 主路径两种算法一致到 0.0001 mm。BOOT0（U3.138 至 R1.1）与 USB_VBUS（D2.5 至 U6.23）在直线与圆弧交接处有多个候选点，正反向均无法直接测长。在原板几何和独立解析的 DSN 中，两个端点对都连通，平面长度分别约 3.425 和 5.811 mm。

`pcb report` 汇总整网平面铜长，包含分支，不含换层长度。SDMMC2、FMC_L、FMC_ADDR_CTRL、FMC_H、DCMI 的最大差约为 6.400、3.420、7.474、7.763、4.800 mm。阻抗、SD 电感偏高、FMC 隔离和回流的限制详见[四层设计记录](jlc-4layer-osp-design-target.md)。

## 检查命令

本次通过本机 CLI 定位既有窗口。下面用变量代替每次运行的窗口、工程和文档标识。`D` 分别取当前原理图页或 PCB 的标识。重载后等待文档 ready，窗口变化时重新核实目标。重铺和保存会修改工作状态，只对已确认的原工程执行。

```bash
E=/home/dev/.local/bin/easyeda
"$E" health
"$E" actions
"$E" pcb dump --help
"$E" pcb net-path --help
"$E" sch drc --help
function run_eda {
    "$E" "$@" --project "$P" --doc "$D" --window "$W"
}
run_eda doc ls --json
run_eda doc ready "$D" --json
# 六张原理图逐页
run_eda sch save
run_eda doc reload "$D" --json
run_eda doc ready "$D" --json
run_eda sch drc --json
run_eda sch check --json --page "$D" --stay
run_eda sch layout-lint --json
run_eda sch bridge-check --json
run_eda sch export-image --page "$D" --stay --scope page --format pdf --out "$PAGE_PDF"
run_eda bom export --type csv --enrich=false
# 切换 D 到原 PCB，重新核实工程和窗口
run_eda pcb pour-rebuild
run_eda pcb save
run_eda doc reload "$D" --json
run_eda doc ready "$D" --json
run_eda pcb dump --include-copper
run_eda pcb drc --json
run_eda pcb check --json
run_eda pcb report
run_eda pcb net-path --net USB_DP --from U3.104 --through D2.1,D2.6 --layer 1 --to U6.24 --json
run_eda pcb net-path --net USB_DM --from U3.103 --through D2.3,D2.4 --layer 1 --to U6.22 --json
run_eda pcb net-path --net ESP_SCK --from U3.111 --layer 1 --to U7.20 --json
run_eda pcb net-path --net ESP_MOSI --from U3.113 --layer 1 --to U7.19 --json
run_eda pcb net-path --net ESP_MISO --from U3.112 --layer 1 --to U7.21 --json
run_eda pcb export-dsn --raw
run_eda pcb export-3d
```

此前的原理图和布局使用 `sch modify / connect / wire / netflag / no-connect`、`pcb import-changes --no-ensure-board`、`pcb region / pour / fill / silk-add / silk-import-svg`。本轮逐网调整使用 `pcb modify / track-delete / track / via-delete / via / silk-set` 及 CLI 的 `pcb.route.delete` 动作。中间两次重载遇到关闭阶段超时，通过原窗口重新打开同一文档并核实摘要。最终保存和重载均成功。上次三维导出失败码为 `DISPATCH_FAILED`，消息为 `context deadline exceeded`。

## 仓库自检

在根目录运行 `make check`，只依赖 Python 3、宿主 C 编译器和 Make。本轮通过了 31 个料号和用量、97 个安装位、583 个焊盘、154 个引出端、34 路 H7 GPIO、36 路模组 GPIO（含串口）、39 条 FMC 连接和 211 条估算路径的核对，固件视频流状态机测试也已通过。

新增检查要求 USB 数据线无过孔、SPI3 三条主路径不换层且最大长度差不超过 0.01 mm。这个阈值用于发现布线表变化，不代表芯片时序容限。另在内存中模拟 USB 数据线增加过孔、SPI 时钟换层和 MOSI 偏长 0.5 mm，三项都被检出。只调整 R28 引出支路或 PG10 长度时检查仍通过。此前模拟的十次错接包括 USB 正负交换、地址和数据换位、电源反接及 FPC 错位。这些表格检查不能代替原生 DRC。

Arm GNU 14.2.1 使用 [锁定的依赖](../firmware/dependencies.lock) 清空构建目录后执行 `make -C firmware -j4 all test check-image`。主机测试、链接向量、中断入口、AXI 双帧缓冲和 UVC 描述符检查通过。实际硬件未连接，未烧录。

## 首板待验

1. 先做纸样或实物干装。核实相机针序、镜头、螺柱，屏幕尾线长度和补强方向，SD 插拔与按压弹出，麦克风及 J2 护套，天线与壳体间隙。装配时先完成低矮器件和细间距焊点，再装高件。
2. 不接下载器、电脑、电池仓和模组，测 3V3 对地阻值和电源极性。限流电源从 U1 输入稳压 3.3 V，测 VCAP、NRST、HSE 与 SWD。实测电源仓空载、脉冲负载和启动过冲后再替换实验电源。
3. 先测试基础版，再分别加无线和音频。确认不装 U7、J2、J3 也能启动。用 SW1 检查两颗芯片复位低电平及释放时序，确认单独 SWD 复位和 ESP 引导不互相牵制。
4. 检查相机排针侧电平、模块时钟、SCCB 上拉和图像同步。按 [固件说明](../firmware/README.md) 做 USB 插拔、色卡、像素顺序和连续帧计数。未确定背光参数前不要给 LEDA、LEDK 直接上电。
5. SDRAM 单字节、全字、Bank 边界、刷新保持与长时间压力测试。SD 从识别时钟和单线开始，逐步切换四线和更快时钟，用测试卡核对写入读回与错误率，同时观察卡端信号质量。上述存储测试需要单独的测试程序，当前 UVC 路径使用片内 SRAM。
6. 先不接 J2 扩展线，分档提升 SPI 时钟，测 CS 到首个有效边沿的时间、两端数据建立保持时间和读回错误率。再接入实际扩展负载复测。复测无线发射、SD 写入、显示刷新和摄像同时运行时的供电跌落、噪声、热和电磁兼容表现。以上实物检查均未执行。
