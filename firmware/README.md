# H743 摄像头固件

本版的可执行路径为 OV5640 的 8 位 DVP → DCMI → DMA2 → 片内 AXI SRAM → USB FS UVC。启动只依赖 H743、摄像头、3.3 V 和 USB 线束。两帧缓冲共用 307,200 字节，保持数据缓存关闭。SDRAM、SD 卡、显示触摸、无线和音频接口在这版固件中不初始化。

## 构建与验证

需要 GNU Make、Git、Python 3、宿主 C 编译器、Arm GNU Toolchain 的 `arm-none-eabi-` 工具及 Newlib。进入本目录执行以下命令。

```sh
make deps
make -j4 all
make test check-image
```

- `dependencies.lock` 固定 STM32H7 HAL、CMSIS、ST OV5640 驱动和 TinyUSB 版本。`make deps` 下载到未纳入版本控制的 `.deps/`，可用 `DEPS` 指向已有依赖。
- `build/lmcam.elf` 适合 SWD 下载和调试，`build/lmcam.bin` 的烧录地址为 `0x08000000`。主机测试检查双缓冲、节流、重试和断开连接。镜像检查核对向量、DMA 内存位置和视频描述符。
- 默认使用开发用 USB ID。正式发行时请同时设置分配给产品的 `LMCAM_VID` 和 `LMCAM_PID`。改编译参数前先执行 `make clean`。

## 首次试机

1. 依照 [主板接线说明](../docs/board.md) 测量相机排针端电平，确认模块提供工作时钟，再连接相机。U4 没有 XCLK 脚。固件通过 PB8/PB9 的 SCCB 读 7 位地址 `0x3C`，预期芯片 ID 为 `0x5640`。
2. 底边 3.3 V 独立供电，下载器只接 GND、SWDIO、SWCLK 和可选 NRST。检查 HSE 为 12 MHz，系统时钟为 240 MHz，PLL1Q 为 48 MHz。
3. 下载并复位，在调试器观察 `boot_state`。停在 `CLOCK_START` 时核对时钟、电源与 VCAP，停在 `SENSOR_PROBE` 时核对 PWDN、RST、时钟、ID 和同步极性。只有进入 `STREAM_READY` 才开始检测 USB。
4. 连接 U6 的 USB 线束。PB13 通过分压检测 VBUS。在 Linux 使用 `v4l2-ctl --list-devices` 查找设备节点，再按实际节点试采集。

```sh
v4l2-ctl -d /dev/video0 --list-formats-ext
v4l2-ctl -d /dev/video0 --set-fmt-video=width=320,height=240,pixelformat=YUYV \
  --set-parm=5 --stream-mmap --stream-count=100 --stream-to=/dev/null
```

声明格式为 YUY2 320 × 240、5 帧每秒。每帧 153,600 字节，视频有效数据 768,000 字节每秒，等时 IN 端点 0x81 每毫秒最多 800 字节，含 UVC 头。以上是描述符与带宽预算，尚无实板连续帧结果。默认镜头朝正前、座子在镜头下方。若实物已补偿旋转，可用 `EXTRA_CPPFLAGS=-DLMCAM_ROTATE_180=0` 重新构建。检查色卡、左右方向、枚举与重复插拔后再评估提高帧率。

接口在 `include/lmcam/`。`board.c` 管时钟和电源检测，`capture.c` 管相机及 DMA，`stream.c` 管帧状态，`usb_video.c` 管 UVC。上电与主机测试均不需要安装 U7、J2、J3。

DCMI 同步极性参照 [ST 的 OV5640 并口示例](https://github.com/STMicroelectronics/stm32h747i-disco-bsp/blob/main/stm32h747i_discovery_camera.c)，PCLK 上升沿采样，行场同步均设高。项目模组没有引出 XCLK，首板要用示波器核对同步信号与实际数据窗口。
