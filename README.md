# lmCam

基于 MonoRepo 的便携相机与 Linux Pad 硬件工程。

## 仓库边界

- `hardware/` 保存可制造的板卡、原理图、BOM、机械约束和验证记录。
- `firmware/` 保存 STM32H743 相机控制固件及其公共接口。
- `linux-sdk/` 保存后续 Linux SDK、设备树、驱动和板级启动配置。
- `pad-linux/` 保存触屏 Pad 的 Linux 用户态系统与设备适配。
- `desktop/` 保存触屏桌面应用，只通过 Linux 用户态接口访问硬件。
- `tools/` 保存构建、检查和导出工具。
- `docs/` 保存系统决策、资料来源和验证证据。

所有模块保持单向依赖。硬件引脚定义由 `hardware/` 维护，设备树和驱动归 `linux-sdk/`，桌面不直接依赖硬件实现文件。
