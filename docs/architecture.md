# Monorepo Architecture

依赖方向为 `desktop -> pad-linux -> linux-sdk -> hardware`，相机固件通过定义好的数据协议与 Linux 侧交互。硬件原理图、PCB 和 BOM 不被桌面代码直接导入。

公开接口集中在各模块的 `include/` 或 `api/` 目录。实现文件保持模块私有，外部系统访问通过窄接口封装。
