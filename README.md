# lmCam · 1226DEV1A

STM32H743ZIT6 相机主板，使用 32 MiB W9825G6KH-6 SDRAM、8 位 DVP 摄像头、全尺寸自弹 SD 卡座和横置触摸屏。右侧排针引出 USB FS 和剩余 GPIO。ESP32-S3、左侧编程扩展排针和麦克风电路可以分组装配。

**首次上电前**，先核对 [接线图](docs/wiring.pdf) 和 [线束与装配条件](docs/board.md)。底部 U1 只接稳压 3.3 V 和地。USB VBUS 用于检测，下载器电源脚留空。**先不插摄像头和触摸屏**。U4 的信号电平和时钟、CN1 的 3.3 V 兼容性、两条排线的弯曲和背光规格还要确认。

| 目录 | 内容 |
| --- | --- |
| [docs](docs/README.md) | [A5 原理图](docs/schematic.pdf)、[BOM](docs/bom.csv)、[装配坐标](docs/placement.csv)、[路径长度](docs/paths.csv)和检查记录 |
| [firmware](firmware/README.md) | H743 采集和 USB 视频固件、依赖版本、主机测试与镜像检查 |
| [3d](3d/README.md) | 主板三维装配资料和尺寸基准 |

原理图和 PCB 在嘉立创 EDA 专业版的同一个原工程内维护。仓库保存设计文档、可复核的导出数据和单片机源码。运行 `make check` 检查交付文件和固件状态机，无需连接板卡。

[七页主板图册](docs/layout.pdf) 包含装配、四层铜和 1∶1 试装图。原生 DRC 为 0 项，补充检查有 44 条警告。VCAP 已外接互连，U6 的 VBUS 经 Q1 在 PB13 上产生低有效检测信号，旧版固件极性相反。高速 SD 的线电感估算超过 ST 建议，详见 [18 项审查和上电顺序](docs/verification.md)。
