# H743 摄像头固件

本版的可执行路径为 OV5640 的 8 位 DVP → DCMI → DMA2 → 片内 AXI SRAM → USB FS UVC。U1 输入 3.3 V，摄像头的 SCCB 还需要 U9 供给板上 3.0 V 上拉。两帧缓冲共用 307,200 字节，保持数据缓存关闭。SDRAM、SD 卡、显示触摸、无线和音频接口在这版固件中不初始化。

PB8/PB9 用 I²C1 复用开漏、无内部上拉。R8/R9 各 4.7 kΩ 接 `TP_3V0`，即使不装触摸屏也要装 U9、C52、C53 和 R8/R9。后续启用触摸时，PD2 仅开漏拉低或释放，由 R32 上拉到 3.0 V，PB1 设为高阻输入。两线共用时须协调访问，并检查外接模块是否另有上拉。

## 构建与验证

需要 GNU Make、GNU patch、Git、Python 3、宿主 C 编译器、Arm GNU Toolchain 的 `arm-none-eabi-` 工具及 Newlib。进入本目录执行以下命令。

```sh
make deps
make -j4 all usb-test
make test test-usb check-image
```

- `dependencies.lock` 固定 STM32H7 HAL、CMSIS、ST OV5640 驱动和 TinyUSB 版本。`make deps` 下载到未纳入版本控制的 `.deps/`，可用 `DEPS` 指向已有依赖。
- `build/lmcam.elf` 适合 SWD 下载和调试，`build/lmcam.bin` 的烧录地址为 `0x08000000`。主机测试检查双缓冲、节流、重试和断开连接。镜像检查核对向量、DMA 内存位置和视频描述符。
- `make usb-test` 单独输出 `build/lmcam-usb-test.elf` 和 `build/lmcam-usb-test.bin`。它通过同一套采集接口提供移动彩条，镜像检查要求相机、I²C 和 DCMI 初始化代码均未链接。相机镜像仍只接收真实传感器数据，探测失败会停在 `SENSOR_PROBE`。
- `make test` 无需第三方依赖。另用 `make test-usb` 加载固定版本的 TinyUSB，以模拟的设备控制器执行 UVC 协商、整帧传输、停流再打开、挂起恢复、总线复位、帧中拔插和一次退出失败重试。主机需为小端序。这项测试没有执行真实的 PB13 采样、USB 外设复位或总线时序。
- 默认使用开发用 USB ID。正式发行时请同时设置分配给产品的 `LMCAM_VID` 和 `LMCAM_PID`。改编译参数前先执行 `make clean`。

## 先测自供电 USB

1. 保持 U4、CN1 和屏幕空置。用 U1 单独提供稳压 3.3 V，检查 VCAP、时钟和 SWD，再烧录 `lmcam-usb-test.elf`。USB 只接 U6.21 地、22 D−、23 VBUS、24 D+。
2. 本版 Q1 栅极接 VBUS，R10 上拉 PB13。拔线时 `USB_DET_N` 应为高，插入后为低。旧版分压检测固件与本版硬件极性相反。VBUS 下降和拔线时检查中断关闭、D+ 释放、复插重枚举。主板断电而 VBUS 存在时还应确认 3V3 轨无异常抬升。确认 [D2 型号和针序](../docs/board.md) 后，用示波器同时记录 U6.23、PB13 和 D+，重点在已枚举及取流中拔线，排除 D+ 上拉维持栅压造成的假连接。再模拟 VBUS 缓升、缓降，记录翻转门限与重连行为。
3. 主机识别名为 `lmCam H743 USB TEST`，用下方命令查看视频格式、试采集。预期 8 根纵向彩条每帧左移 8 像素，每 40 帧重复。启动取流后拔线再接，重新打开视频节点，核对彩条继续移动。
4. 只有确认摄像头排针电平和时钟后，才改烧 `lmcam.elf` 并在断电时接入相机。彩条测试只能证明所测 USB 路径，DCMI、传感器和存储须各自验证。

本板在 PB13 上检测插拔。TinyUSB 0.20.0 的 DWC2 驱动未提供退出钩子，默认弱实现会在中断关闭后返回失败。`board.c` 为端口 0 提供 OTG FS 复位和挂起中断清除。另有一项 [UVC 默认接口修正](config/tinyusb-vs-alt0.patch)，仅对 `build/` 下的编译输入生效，保留依赖检出目录不变。选中配置时即初始化默认视频接口，兼容主机先发 `SET_INTERFACE 0` 和直接开始 PROBE 两种顺序。升级 TinyUSB 后须复核这两处和测试结果。

## 验证相机

1. 依照 [主板接线说明](../docs/board.md) 测量相机排针端电平，确认模块提供工作时钟，再连接相机。U4 没有 XCLK 脚。固件通过 PB8/PB9 的 SCCB 读 7 位地址 `0x3C`，预期芯片 ID 为 `0x5640`。
2. 底边 3.3 V 独立供电，下载器只接 GND、SWDIO、SWCLK 和可选 NRST。检查 HSE 为 12 MHz，系统时钟为 240 MHz，PLL1Q 为 48 MHz。
3. 下载并复位，在调试器观察 `boot_state`。停在 `CLOCK_START` 时核对时钟、电源与 VCAP，停在 `SENSOR_PROBE` 时核对 PWDN、RST、时钟、ID 和同步极性。只有进入 `STREAM_READY` 才开始检测 USB。
4. 连接 U6 的 USB 线束。PB13 通过 Q1 低有效检测 VBUS。在 Linux 使用 `v4l2-ctl --list-devices` 查找设备节点，再按实际节点试采集。

```sh
v4l2-ctl -d /dev/video0 --list-formats-ext
v4l2-ctl -d /dev/video0 --set-fmt-video=width=320,height=240,pixelformat=YUYV \
  --set-parm=5 --stream-mmap --stream-count=100 --stream-to=/dev/null
```

声明格式为 YUY2 320 × 240、5 帧每秒。每帧 153,600 字节，视频有效数据 768,000 字节每秒，等时 IN 端点 0x81 每毫秒最多 800 字节，含 UVC 头。以上是描述符与带宽预算，尚无实板连续帧结果。默认镜头朝正前、座子在镜头下方。若实物已补偿旋转，可用 `EXTRA_CPPFLAGS=-DLMCAM_ROTATE_180=0` 重新构建。检查色卡、左右方向、枚举与重复插拔后再评估提高帧率。

接口在 `include/lmcam/`。`board.c` 管时钟和电源检测，`capture.c` 管相机及 DMA，`stream.c` 管帧状态，`usb_video.c` 管 UVC。上电与主机测试均不需要安装 U7、J2、J3。

DCMI 同步极性参照 [ST 的 OV5640 并口示例](https://github.com/STMicroelectronics/stm32h747i-disco-bsp/blob/main/stm32h747i_discovery_camera.c)，PCLK 上升沿采样，行场同步均设高。项目模组没有引出 XCLK，首板要用示波器核对同步信号与实际数据窗口。
