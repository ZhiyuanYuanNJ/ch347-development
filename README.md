# ch347-development

用 AI 编程助手开发和调试 **CH347T / CH347F**，覆盖 SPI、I2C、JTAG、SWD、GPIO 和 UART。

把 CH347 接到电脑后，系统能识别设备，程序却读不到外设数据。该先换驱动、改接线，还是检查读写时序？这个 Skill 让助手从设备枚举开始，结合板卡引脚、外设手册和实际返回值，逐步定位问题，再给出可运行的代码或工具命令。

[安装](#安装) · [第一次使用](#第一次使用) · [选型与接口](#选型与接口) · [开发资料](#开发资料) · [开源工具](#开源工具)

## 安装

选择你使用的编程助手，运行对应命令。以下命令安装到当前用户的 Skill 目录，适用于 PowerShell 和 Bash。

**[Codex](https://developers.openai.com/codex/skills/)**

```sh
git clone https://github.com/ZhiyuanYuanNJ/ch347-development.git "$HOME/.agents/skills/ch347-development"
```

**[Claude Code](https://code.claude.com/docs/en/skills)**

```sh
git clone https://github.com/ZhiyuanYuanNJ/ch347-development.git "$HOME/.claude/skills/ch347-development"
```

也可以[下载 ZIP](https://github.com/ZhiyuanYuanNJ/ch347-development/archive/refs/heads/main.zip)，解压后将目录改名为 `ch347-development`，放入对应的 Skill 目录。确保 [SKILL.md](SKILL.md)、`references/` 和 `templates/` 在同一级。

## 第一次使用

在 Codex 中输入 `$ch347-development`，或在 Claude Code 中输入 `/ch347-development`，再描述任务。即使还没接硬件，也可以先核对选型和接线。

> 我有一块 CH347T，想同时用 SPI、I2C 和一路串口。请列出所需工作模式、接线表和还能用的 GPIO，标出引脚冲突。

已经接好设备时，可以从一次只读操作开始。

> Windows 上接了一块 CH347F。请用 Python 读取设备信息，确认 DLL 位数、芯片型号和当前接口。暂时不要初始化总线或改变 GPIO 电平。

> 我的 I2C 外设在写命令后有 ACK，但读回的数据总是错一位。请根据附件中的时序图和抓包记录，检查地址、重复起始、等待时间和接收长度。

提供**外设完整型号、板卡版本和实际接线**有助于缩短排查时间。资料不足时，助手会先检索原厂手册、模块原理图和参考驱动。仍有关键参数无法确认时，再请你补充资料。

### Windows 设备自检

在安装目录中运行以下命令。第一条只加载 DLL 并检查部分导出函数。第二条打开索引为 0 的设备读取身份信息，随后关闭，期间不初始化外设总线。

```powershell
python templates/python/ch347_info.py --dll-only
python templates/python/ch347_info.py --index 0
```

实测一块 CH347F 返回了 `chip=2 mode=0 func=3 firmware=0x20`。这块板已通过 SPI 与 I2C 联调。排查时应结合芯片类型和功能字段判断，单看 `mode=0` 会把它误判为 CH347T 的双串口模式。

多设备环境请先核对索引。实际操作硬件需要本机驱动、USB 访问权限和正确接线。若已有程序占用设备，先结束占用或只检查 DLL。

## 选型与接口

**新项目优先推荐 CH347F**。它提供独立 VIO，双串口和同步接口可以配合使用，切换任务时无需像 CH347T 那样在复位时选模。JTAG 与 SWD 共用引脚，GPIO、串口流控和部分总线信号也有复用，接线前请核对[芯片引脚和板级限制](references/00-芯片总览.md)。

| 任务 | 已有 CH347T 时怎么选 | 首次验证 |
|---|---|---|
| SPI | Mode1，HID 应用可选 Mode2 | 核对片选、时钟极性和采样沿，读取已知标识 |
| I2C | Mode1 或 Mode2 | 确认上拉、7 位地址、ACK 和返回长度 |
| JTAG | Mode3，与 SPI 共脚 | 低速识别扫描链，核对 IDCODE 或 BYPASS |
| SWD | 先核对固件、适配板接法和工具支持 | 读取 DPIDR，检查 ACK 和奇偶校验 |
| GPIO | 按当前模式排除已复用引脚 | 先读方向和电平，再用掩码操作指定引脚 |
| UART | Mode0 双串口，Mode1/3 保留 UART1，Mode2 走 HID | 确认通道、波特率和帧格式，接收已知数据 |

## 开发资料

| 要做的事 | 从这里开始 |
|---|---|
| 选择驱动、配置开发环境 | [驱动与语言绑定](references/01-驱动安装与配置.md) |
| 编写外设通信程序 | [六接口开发指南](references/06-接口开发.md) · [Windows API 参考](references/03-API参考.md) |
| 分析 USB 数据包、JTAG TAP 和原生 SWD | [底层协议速查](references/05-底层协议.md) |
| 定位超时、无应答、错位和接口冲突 | [故障排查](references/02-故障排查.md) · [返回值与错误码](references/04-错误码对照表.md) |

仓库提供 [C/C++ 头文件和库](templates/c/)、[Python 封装](templates/python/)和 [C# 绑定](templates/csharp/)。随附 Windows DLL。Linux 和 macOS 需要另配对应动态库，各平台封装支持的接口有所不同。

## 开源工具

调试 MCU 可先看 [OpenOCD](https://github.com/openocd-org/openocd/blob/master/src/jtag/drivers/ch347.c)，识别 FPGA 扫描链可用 [openFPGALoader](https://github.com/OpenChipLab/openFPGALoader)，读取和备份 SPI Flash 可用 [flashrom](https://github.com/OpenChipLab/flashrom)。先确认本机安装的版本包含 CH347 后端。

[开源工具选型指南](references/07-开源工具.md) 收录了检测命令、版本差异，以及 Keil、Vivado、Quartus 和边界扫描等工作流。更多项目见 [OpenChipLab](https://github.com/OpenChipLab?tab=repositories)。

## 许可证

本项目的原创内容采用 [MIT 许可证](LICENSE)。随附的 WCH 头文件、库及其他第三方文件保留各自的版权和许可条款。
