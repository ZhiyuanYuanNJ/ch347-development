# CH347DLL API 参考（V1.4）

> 文中的 CH347F Mode4 沿用头文件命名。Windows DLL 1.50 配合固件 0x20 时，实测 `CH347GetChipType=2`、`FuncType=3`、`ChipMode=0`，SPI 与 I2C 联调通过。按芯片和功能字段联合判断，保留模式及功能描述原值用于诊断。

> 数据来源：`CH347DLL.H` V1.4（2025-03-19），与 CH347DLL.DLL / CH347DLLA64.DLL 配套。
> 运行环境：Windows 98/ME/2000/XP/WIN7/8/10/11。支持芯片：CH341、CH341A、CH347、CH339W。
> 函数统一返回 `BOOL`（TRUE=成功，FALSE=失败），特殊返回在函数中注明。

> 头文件声明和 DLL 导出可能不同。使用前检查实际加载文件，尤其是 CH347Jtag_WriteReadEx、CH347Jtag_WriteRead_FastEx 和 SPI 扩展系列。缺少 Ex 函数时核对普通接口或 Fast 版本的 TAP 起止状态和参数，不能直接按名称替换。Python 目录的 pyCH347/include/CH347DLL.H 标注 V1.5。版本关系见[驱动与语言绑定](01-驱动安装与配置.md)。

## 目录

- [一、公用函数（10）](#一公用函数10)
- [二、SPI 函数（10）](#二spi-函数10)
- [三、JTAG 函数（21）](#三jtag-函数21)
- [四、GPIO 函数（6）](#四gpio-函数6)
- [五、UART 函数（10）](#五uart-函数10)
- [六、I2C 函数（9）](#六i2c-函数9)
- [七、其他（1）](#七其他1)
- [附录 A：结构体定义](#附录-a结构体定义)
- [附录 B：常量与宏](#附录-b常量与宏)

---

## 一、公用函数（10）

这里的 OpenDevice 和 CloseDevice 用于同步接口。UART 采用第五节独立的打开与关闭函数。

### 1.1 CH347OpenDevice

- 原型：`HANDLE WINAPI CH347OpenDevice(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号，0 对应第一个设备，最大 31（mCH341_MAX_NUMBER=32） |
- 返回值：成功返回设备句柄；失败返回 `INVALID_HANDLE_VALUE`（注意：不是 FALSE！）
- 注意事项：
  - 失败最常见原因：VENDOR 驱动未安装、设备被其他进程独占、序号越界
  - 打开成功后应调用 `CH347GetDeviceInfor` 确认设备信息
  - 打开后需用 `CH347CloseDevice` 关闭

### 1.2 CH347CloseDevice

- 原型：`BOOL WINAPI CH347CloseDevice(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：程序退出前必须调用，否则设备句柄泄漏导致后续无法打开

### 1.3 CH347GetSerialNumber

- 原型：`BOOL WINAPI CH347GetSerialNumber(ULONG iIndex, PUCHAR iSerialNumberStr);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iSerialNumberStr | PUCHAR | 输出缓冲区，接收设备序列号字符串（以 \0 结束） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：多设备区分时使用；缓冲区需足够大

### 1.4 CH347GetDeviceInfor

- 原型：`BOOL WINAPI CH347GetDeviceInfor(ULONG iIndex, mDeviceInforS *DevInformation);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | DevInformation | mDeviceInforS* | 输出结构体，见 [附录 A](#附录-a结构体定义) |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**开发必调**。通过 `FuncType`/`ChipMode` 确认当前设备接口能力，防止"接口与模式不匹配"类问题（如 Mode1 下调用 JTAG 函数会失败）

### 1.5 CH347GetChipType

- 原型：`UCHAR WINAPI CH347GetChipType(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：芯片类型 `0=CHIP_TYPE_CH341`，`1=CH347/CH347T`，`2=CH347F`，`3=CH339W`
- 注意事项：CH347F 与 CH347T 的接口能力不同（CH347F 无需硬件选模）

### 1.6 CH347GetVersion

- 原型：`BOOL WINAPI CH347GetVersion(ULONG iIndex, PUCHAR iDriverVer, PUCHAR iDLLVer, PUCHAR ibcdDevice, PUCHAR iChipType);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iDriverVer | PUCHAR | 输出：驱动程序版本号 |
  | iDLLVer | PUCHAR | 输出：DLL 库版本号 |
  | ibcdDevice | PUCHAR | 输出：设备版本号 |
  | iChipType | PUCHAR | 输出：芯片类型 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：用于版本核对；固件异常排查时可先看 DLL 与驱动版本是否配套

### 1.7 CH347SetDeviceNotify

- 原型：`BOOL WINAPI CH347SetDeviceNotify(ULONG iIndex, PCHAR iDeviceID, mPCH347_NOTIFY_ROUTINE iNotifyRoutine);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号，0 对应第一个设备 |
  | iDeviceID | PCHAR | 可选，被监控设备的 ID 字符串（如 "VID_1A86&PID_55D"，\0 结束），NULL 表示全部 |
  | iNotifyRoutine | mPCH347_NOTIFY_ROUTINE | 事件回调，NULL 取消通知 |
- 返回值：TRUE 成功 / FALSE 失败
- 回调原型：`VOID CALLBACK Notify(ULONG iEventStatus);`
- 事件常量：`CH347_DEVICE_ARRIVAL(3)=设备插入` / `CH347_DEVICE_REMOVE_PEND(1)=设备将拔出` / `CH347_DEVICE_REMOVE(0)=设备已拔出`
- 注意事项：回调在驱动线程中执行，勿在回调内做阻塞操作

### 1.8 CH347ReadData

- 原型：`BOOL WINAPI CH347ReadData(ULONG iIndex, PVOID oBuffer, PULONG ioLength);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | oBuffer | PVOID | 输出缓冲区 |
  | ioLength | PULONG | 输入=准备读取长度，返回=实际读取长度 |
- 返回值：TRUE 成功 / FALSE 失败（含超时）
- 注意事项：
  - 底层命令包接口（SWD/SRST/TRST 直接操作时）使用此函数读回
  - 单次建议 ≤ 512 字节（mCH347_PACKET_LENGTH），超长需分包
  - 超时用 `CH347SetTimeout` 设置

### 1.9 CH347WriteData

- 原型：`BOOL WINAPI CH347WriteData(ULONG iIndex, PVOID iBuffer, PULONG ioLength);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iBuffer | PVOID | 输入缓冲区 |
  | ioLength | PULONG | 输入=准备写出长度，返回=实际写出长度 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：底层命令包接口使用；建议按 512 字节分包；返回值成功且长度一致才算完整发送

### 1.10 CH347SetTimeout

- 原型：`BOOL WINAPI CH347SetTimeout(ULONG iIndex, ULONG iWriteTimeout, ULONG iReadTimeout);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iWriteTimeout | ULONG | 写超时毫秒数，0xFFFFFFFF=不超时 |
  | iReadTimeout | ULONG | 读超时毫秒数，0xFFFFFFFF=不超时 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：默认 500ms（DEFAULT_READ/WRITE_TIMEOUT）；批量大数据传输建议调大；阻塞读时设置有限超时避免死等

---

## 二、SPI 函数（10）

CH347T 选 Mode1/Mode2。CH347F 无需选模。确认 FuncType 为 1 或 3。
SPI 接口引脚：SCS、SCK、MISO、MOSI，支持双片选 CS1/CS2，时钟最高 60MHz。

### 2.1 CH347SPI_Init

- 原型：`BOOL WINAPI CH347SPI_Init(ULONG iIndex, mSpiCfgS *SpiCfg);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | SpiCfg | mSpiCfgS* | SPI 配置结构体（见附录 A） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：
  - **必须先于所有 SPI 操作调用**（除 SetFrequency/SetDataBits 外）
  - `iChipSelect` 位 7=1 才启用片选控制；位 1:0 = 00/01 选择 CS1/CS2
  - 配置了片选后如需手动拉片选，用 `CH347SPI_ChangeCS`

### 2.2 CH347SPI_SetFrequency

- 原型：`BOOL WINAPI CH347SPI_SetFrequency(ULONG iIndex, ULONG iSpiSpeedHz);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iSpiSpeedHz | ULONG | SPI 时钟频率，单位 Hz（218.75KHz ~ 60MHz） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**调用后必须重新调用 CH347SPI_Init** 才生效（头文件明确要求）

### 2.3 CH347SPI_SetDataBits

- 原型：`BOOL WINAPI CH347SPI_SetDataBits(ULONG iIndex, UCHAR iDataBits);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iDataBits | UCHAR | 0=8bit，1=16bit |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：设置后同样需重新 Init 生效

### 2.4 CH347SPI_GetCfg

- 原型：`BOOL WINAPI CH347SPI_GetCfg(ULONG iIndex, mSpiCfgS *SpiCfg);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | SpiCfg | mSpiCfgS* | 输出：当前 SPI 配置 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：用于读取当前生效配置，排查配置未生效问题

### 2.5 CH347SPI_ChangeCS

- 原型：`BOOL WINAPI CH347SPI_ChangeCS(ULONG iIndex, UCHAR iStatus);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iStatus | UCHAR | 0=撤消片选，1=设置片选 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：使用前必须先调 CH347SPI_Init 配置 CS（否则片选引脚无输出）

### 2.6 CH347SPI_SetChipSelect

- 原型：`BOOL WINAPI CH347SPI_SetChipSelect(ULONG iIndex, USHORT iEnableSelect, USHORT iChipSelect, ULONG iIsAutoDeativeCS, ULONG iActiveDelay, ULONG iDelayDeactive);`
- 参数（均为 16 位打包，低 8 位 CS1、高 8 位 CS2）：
  | 参数 | 说明 |
  |---|---|
  | iEnableSelect | 字节值 1=设置该 CS，0=忽略该 CS |
  | iChipSelect | 片选输出，0=撤消，1=设置 |
  | iIsAutoDeativeCS | 操作完成后是否自动撤消片选 |
  | iActiveDelay | 设置片选后到执行读写的延时（us） |
  | iDelayDeactive | 撤消片选后的延时（us） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：比 ChangeCS 更精细（可独立控制 CS1/CS2 及延时）；先 Init 配置 CS 引脚

### 2.7 CH347SPI_Write

- 原型：`BOOL WINAPI CH347SPI_Write(ULONG iIndex, ULONG iChipSelect, ULONG iLength, ULONG iWriteStep, PVOID ioBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iChipSelect | ULONG | 片选控制，位 7=0 忽略片选，位 7=1 进行片选操作 |
  | iLength | ULONG | 传输数据字节数 |
  | iWriteStep | ULONG | 单个块的长度（分块传输） |
  | ioBuffer | PVOID | 待写出数据（MOSI） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：纯写操作；大批量数据时分块（iWriteStep）传输

### 2.8 CH347SPI_Read

- 原型：`BOOL WINAPI CH347SPI_Read(ULONG iIndex, ULONG iChipSelect, ULONG oLength, PULONG iLength, PVOID ioBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iChipSelect | ULONG | 片选控制（同上） |
  | oLength | ULONG | 准备发出的字节数 |
  | iLength | PULONG | 输入=准备读入字节数，输出=实际读入字节数 |
  | ioBuffer | PVOID | 输入=DOUT 默认输出数据，返回=DIN 读入数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**无需先写数据**，效率较 WriteRead 高很多（纯读场景用这个）

### 2.9 CH347SPI_WriteRead

- 原型：`BOOL WINAPI CH347SPI_WriteRead(ULONG iIndex, ULONG iChipSelect, ULONG iLength, PVOID ioBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iChipSelect | ULONG | 片选控制（同上） |
  | iLength | ULONG | 传输数据字节数 |
  | ioBuffer | PVOID | 输入=DOUT 写出数据，返回=DIN 读入数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**SPI 全双工通用接口**，读写同一缓冲区；Flash 读数据等场景的标准用法

### 2.10 CH347StreamSPI4

- 原型：`BOOL WINAPI CH347StreamSPI4(ULONG iIndex, ULONG iChipSelect, ULONG iLength, PVOID ioBuffer);`
- 参数：同 WriteRead
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：4 线 SPI 数据流处理，功能等价 WriteRead；两者可互换使用

---

## 三、JTAG 函数（21）

CH347T 选 Mode3。CH347F 无需选模。确认 FuncType 为 2 或 3。
引脚：TMS/TCK/TDI/TDO/TRST(可选)/SRST(可选)。硬件 4K 缓冲区。
JTAG 标准状态机：Test-Logic Reset → Run-Test/Idle → Select-DR/IR → Capture → Shift → Exit1 → Pause → Exit2 → Update。

### 3.1 CH347Jtag_INIT

- 原型：`BOOL WINAPI CH347Jtag_INIT(ULONG iIndex, UCHAR iClockRate);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iClockRate | UCHAR | 0=468.75KHz, 1=937.5KHz, 2=1.875MHz, 3=3.75MHz, 4=7.5MHz, 5=15MHz, 6=30MHz, 7=60MHz |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：JTAG 操作前必须先初始化；高速率对线材/电平要求高，调试先低后高

### 3.2 CH347Jtag_GetCfg

- 原型：`BOOL WINAPI CH347Jtag_GetCfg(ULONG iIndex, UCHAR *ClockRate);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | ClockRate | UCHAR* | 输出：当前速度档 0-7 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：值越大通信速度越快

### 3.3 CH347Jtag_TmsChange

- 原型：`BOOL WINAPI CH347Jtag_TmsChange(ULONG iIndex, PUCHAR tmsValue, ULONG Step, ULONG Skip);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | tmsValue | PUCHAR | TMS 位值（按字节存放） |
  | Step | ULONG | tmsValue 内 TMS 的有效位数 |
  | Skip | ULONG | 有效起始位 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**状态机切换核心函数**。典型值：`0x02/4位`=Reset→Shift-DR，`0x06/5位`=Reset→Shift-IR，`0xff/6位`=复位。低位先发

### 3.4 CH347Jtag_IoScan

- 原型：`BOOL WINAPI CH347Jtag_IoScan(ULONG iIndex, PUCHAR DataBits, ULONG DataBitsNb, BOOL IsRead);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | DataBits | PUCHAR | 传输数据（写=输出，读=接收） |
  | DataBitsNb | ULONG | 传输位数 |
  | IsRead | BOOL | TRUE=读取数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：在 Shift-DR/IR 状态进行读写，执行完自动切至 Exit DR/IR

### 3.5 CH347Jtag_IoScanT

- 原型：`BOOL WINAPI CH347Jtag_IoScanT(ULONG iIndex, PUCHAR DataBits, ULONG DataBitsNb, BOOL IsRead, BOOL IsLastPkt);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | DataBits | PUCHAR | 传输数据 |
  | DataBitsNb | ULONG | 传输位数 |
  | IsRead | BOOL | TRUE=读取 |
  | IsLastPkt | BOOL | TRUE=最后一包（结束后切 Exit DR/IR），FALSE=停在 Shift 状态 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：用于**分包连续传输**；配合 TmsChange 使用可实现任意状态切换

### 3.6 CH347Jtag_Reset

- 原型：`ULONG WINAPI CH347Jtag_Reset(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：状态码（非 BOOL，注意！）
- 注意事项：连续 6 个以上 TCK 且 TMS 为高将状态机置为 Test-Logic Reset；读写 IDCODE 前调用

### 3.7 CH347Jtag_ResetTrst

- 原型：`BOOL WINAPI CH347Jtag_ResetTrst(ULONG iIndex, BOOL iLevel);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iLevel | BOOL | 0=TRST 拉低，1=TRST 拉高 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：TRST 为低时目标芯片 JTAG 被硬件复位；低脉冲后恢复高

### 3.8 CH347Jtag_WriteRead

- 原型：`BOOL WINAPI CH347Jtag_WriteRead(ULONG iIndex, BOOL IsDR, ULONG iWriteBitLength, PVOID iWriteBitBuffer, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | IsDR | BOOL | TRUE=DR 数据读写，FALSE=IR 数据读写 |
  | iWriteBitLength | ULONG | 写长度（位） |
  | iWriteBitBuffer | PVOID | 待写数据 |
  | oReadBitLength | PULONG | 输出：实际读取长度 |
  | oReadBitBuffer | PVOID | 输出：读取数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 状态机：Run-Test → Shift-IR/DR → Exit IR/DR → Run-Test
- 注意事项：**位带方式**，适用于少量数据（指令操作、状态机切换等控制类）；批量数据用 WriteRead_Fast

### 3.9 CH347Jtag_WriteRead_Fast

- 原型：`BOOL WINAPI CH347Jtag_WriteRead_Fast(ULONG iIndex, BOOL IsDR, ULONG iWriteBitLength, PVOID iWriteBitBuffer, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：同 WriteRead
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**批量读写**（JTAG 固件下载等）。裸包按收发各 4096 字节独立计数，含命令头。DLL 位长度参数另按原型处理，见 `05-底层协议.md`

### 3.10 CH347Jtag_WriteReadEx

- 原型：`BOOL WINAPI CH347Jtag_WriteReadEx(ULONG iIndex, BOOL IsInDrOrIr, BOOL IsDR, ULONG iWriteBitLength, PVOID iWriteBitBuffer, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | IsInDrOrIr | BOOL | TRUE=在 SHIFT-DR/IR 状态直接交互；FALSE=Run-Test→Shift 完整路径 |
  | IsDR | BOOL | TRUE=DR，FALSE=IR |
  | 其余 | | 同 WriteRead |
- 返回值：TRUE 成功 / FALSE 失败
- ⚠️ **注意**：头文件 V1.4 声明但**实测 DLL 未导出**，需批量读写请用 `CH347Jtag_WriteRead_Fast`。
- 注意事项：位带方式；`IsInDrOrIr=TRUE` 时要求当前已处于 Shift 状态（配合 TmsChange 手工切换）

### 3.11 CH347Jtag_WriteRead_FastEx

- 原型：`BOOL WINAPI CH347Jtag_WriteRead_FastEx(ULONG iIndex, BOOL IsInDrOrIr, BOOL IsDR, ULONG iWriteBitLength, PVOID iWriteBitBuffer, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：同 WriteReadEx
- 返回值：TRUE 成功 / FALSE 失败
- ⚠️ **注意**：头文件 V1.4 声明但**实测 DLL 未导出**，需批量读写请用 `CH347Jtag_WriteRead_Fast`。

### 3.12 CH347Jtag_SwitchTapState

- 原型：`BOOL WINAPI CH347Jtag_SwitchTapState(UCHAR TapState);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | TapState | UCHAR | 0=Test-Logic Reset；1=Run-Test/Idle；2=RTI→Shift-DR；3=Shift-DR→RTI；4=RTI→Shift-IR；5=Shift-IR→RTI；6=Exit1-DR/IR→Update→RTI |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：单步切换，**需按顺序执行**；此函数无 iIndex 参数，多设备场景用 Ex 版本

### 3.13 CH347Jtag_SwitchTapStateEx

- 原型：`BOOL WINAPI CH347Jtag_SwitchTapStateEx(ULONG iIndex, UCHAR TapState);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | TapState | UCHAR | 同 SwitchTapState |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：多设备场景用此版本

### 3.14 CH347Jtag_ByteWriteDR

- 原型：`BOOL WINAPI CH347Jtag_ByteWriteDR(ULONG iIndex, ULONG iWriteLength, PVOID iWriteBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iWriteLength | ULONG | 写字节长度 |
  | iWriteBuffer | PVOID | 待写数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 状态机：Run-Test→Shift-DR→Exit DR→Run-Test
- 注意事项：**以字节为单位**的 DR 连续写，适合固件下载

### 3.15 CH347Jtag_ByteReadDR

- 原型：`BOOL WINAPI CH347Jtag_ByteReadDR(ULONG iIndex, PULONG oReadLength, PVOID oReadBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | oReadLength | PULONG | 输入=期望读取长度，输出=实际长度 |
  | oReadBuffer | PVOID | 输出缓冲区 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：字节为单位 DR 连续读；注意 BitReadDR 最多只能读 248 位，字节读无此限制

### 3.16 CH347Jtag_ByteWriteIR / 3.17 CH347Jtag_ByteReadIR

- 原型：`BOOL CH347Jtag_ByteWriteIR(ULONG iIndex, ULONG iWriteLength, PVOID iWriteBuffer);` / `BOOL CH347Jtag_ByteReadIR(ULONG iIndex, PULONG oReadLength, PVOID oReadBuffer);`
- 参数：同 DR 版本，数据为 IR（指令寄存器）
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：指令序列写入/读出。BYPASS 为 IR 全 1，IR 长度和 IDCODE 指令编码查目标 BSDL

### 3.18 CH347Jtag_BitWriteDR

- 原型：`BOOL WINAPI CH347Jtag_BitWriteDR(ULONG iIndex, ULONG iWriteBitLength, PVOID iWriteBitBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iWriteBitLength | ULONG | 写位数 |
  | iWriteBitBuffer | PVOID | 待写数据（位打包） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：位带方式 DR 写，少量数据用；批量用 ByteWriteDR

### 3.19 CH347Jtag_BitWriteIR

- 原型：`BOOL WINAPI CH347Jtag_BitWriteIR(ULONG iIndex, ULONG iWriteBitLength, PVOID iWriteBitBuffer);`
- 参数：同 BitWriteDR
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：位带方式 IR 写

### 3.20 CH347Jtag_BitReadIR

- 原型：`BOOL WINAPI CH347Jtag_BitReadIR(ULONG iIndex, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | oReadBitLength | PULONG | 输入=期望位数，输出=实际位数 |
  | oReadBitBuffer | PVOID | 输出缓冲区 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：位带方式 IR 读

### 3.21 CH347Jtag_BitReadDR

- 原型：`BOOL WINAPI CH347Jtag_BitReadDR(ULONG iIndex, PULONG oReadBitLength, PVOID oReadBitBuffer);`
- 参数：同 BitReadIR
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：位带方式 DR 读，**最多读 248 位**；更大数据用 ByteReadDR

---

## 四、GPIO 函数（6）

GPIO0–7 对应八个位，只有未被复用且板上引出的 GPIO 可用。

### 4.1 CH347GPIO_Get

- 原型：`BOOL WINAPI CH347GPIO_Get(ULONG iIndex, UCHAR *iDir, UCHAR *iData);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iDir | UCHAR* | 输出：方向，GPIO0-7 对应位 0-7，0=输入，1=输出 |
  | iData | UCHAR* | 输出：电平，对应位 0=低，1=高 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：获取当前所有 GPIO 的方向与电平快照

### 4.2 CH347GPIO_Set

- 原型：`BOOL WINAPI CH347GPIO_Set(ULONG iIndex, UCHAR iEnable, UCHAR iSetDirOut, UCHAR iSetDataOut);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iEnable | UCHAR | 数据有效标志，对应位 0-7=GPIO0-7（只改置 1 的位） |
  | iSetDirOut | UCHAR | 方向：某位 1=输出，0=输入 |
  | iSetDataOut | UCHAR | 输出数据：方向为输出时，某位 1=高电平，0=低电平 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：iEnable 掩码控制只更新指定引脚，避免影响其他 GPIO

### 4.3 CH347SetIntRoutine

- 原型：`BOOL WINAPI CH347SetIntRoutine(ULONG iIndex, UCHAR Int0PinN, UCHAR Int0TripMode, UCHAR Int1PinN, UCHAR Int1TripMode, mPCH347_INT_ROUTINE iIntRoutine);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | Int0PinN | UCHAR | 中断 0 引脚号 0-7，大于 7=不启用 |
  | Int0TripMode | UCHAR | 0=下降沿，1=上升沿，2=双边沿，3=保留 |
  | Int1PinN | UCHAR | 中断 1 引脚号 0-7，大于 7=不启用 |
  | Int1TripMode | UCHAR | 同上 |
  | iIntRoutine | mPCH347_INT_ROUTINE | 中断回调，NULL=取消 |
- 返回值：TRUE 成功 / FALSE 失败
- 回调原型：`VOID CALLBACK IntRoutine(PUCHAR iStatus);`
- 中断状态字节位定义：位7=GPIO0方向(0入/1出)，位6=电平，位5=是否中断模式，位4-3=触发模式，位2-0=保留
- 注意事项：回调在中断上下文，勿做阻塞操作；中断后读 `CH347ReadInter` 取 8 引脚状态

### 4.4 CH347ReadInter

- 原型：`BOOL WINAPI CH347ReadInter(ULONG iIndex, PUCHAR iStatus);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iStatus | PUCHAR | 输出：8 字节，分别为 GPIO0-7 状态（位定义见 4.3） |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：中断服务触发后读取具体引脚状态

### 4.5 CH347AbortInter

- 原型：`BOOL WINAPI CH347AbortInter(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：放弃未完成的中断数据读操作

### 4.6 CH347StartIapFwUpate

- 原型：`BOOL WINAPI CH347StartIapFwUpate(ULONG iIndex, ULONG FwSize);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | FwSize | ULONG | 固件长度 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：进入 IAP 固件升级模式；升级流程请遵循官方工具（CH34xSerCfg）操作，避免中途断电

---

## 五、UART 函数（10）

支持 VCP（产生 COM 口，可用串口助手）与 HID（无 COM 口，需 API 访问）两种形态。
波特率 1200bps ~ 9Mbps，5/6/7/8/16 数据位，None/Odd/Even/Mark/Space 校验，1/1.5/2 停止位。

### 5.1 CH347Uart_Open

- 原型：`HANDLE WINAPI CH347Uart_Open(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：成功返回串口句柄（HANDLE），失败返回 INVALID_HANDLE_VALUE
- 注意事项：HID 模式串口必须先用此函数打开才能 Init/Read/Write

### 5.2 CH347Uart_Close

- 原型：`BOOL WINAPI CH347Uart_Close(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：关闭串口，与 Open 成对

### 5.3 CH347Uart_SetDeviceNotify

- 原型：`BOOL WINAPI CH347Uart_SetDeviceNotify(ULONG iIndex, PCHAR iDeviceID, mPCH347_NOTIFY_ROUTINE iNotifyRoutine);`
- 参数：同 CH347SetDeviceNotify
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：串口设备的插拔通知

### 5.4 CH347Uart_GetCfg

- 原型：`BOOL WINAPI CH347Uart_GetCfg(ULONG iIndex, PULONG BaudRate, PUCHAR ByteSize, PUCHAR Parity, PUCHAR StopBits, PUCHAR ByteTimeout);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | BaudRate | PULONG | 输出：波特率 |
  | ByteSize | PUCHAR | 输出：数据位 5/6/7/8/16 |
  | Parity | PUCHAR | 输出：0=None, 1=Odd, 2=Even, 3=Mark, 4=Space |
  | StopBits | PUCHAR | 输出：0=1位, 1=1.5位, 2=2位 |
  | ByteTimeout | PUCHAR | 输出：字节超时 |
- 返回值：TRUE 成功 / FALSE 失败

### 5.5 CH347Uart_Init

- 原型：`BOOL WINAPI CH347Uart_Init(ULONG iIndex, DWORD BaudRate, UCHAR ByteSize, UCHAR Parity, UCHAR StopBits, UCHAR ByteTimeout);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | BaudRate | DWORD | 波特率 1200~9000000 |
  | ByteSize | UCHAR | 数据位 5/6/7/8/16 |
  | Parity | UCHAR | 0=None, 1=Odd, 2=Even, 3=Mark, 4=Space |
  | StopBits | UCHAR | 0=1位, 1=1.5位, 2=2位 |
  | ByteTimeout | UCHAR | 字节超时，单位 100us |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：初始化后即可 Read/Write；9Mbps 需高速 USB 线缆

### 5.6 CH347Uart_SetTimeout

- 原型：`BOOL WINAPI CH347Uart_SetTimeout(ULONG iIndex, ULONG iWriteTimeout, ULONG iReadTimeout);`
- 参数：同 CH347SetTimeout（ms，0xFFFFFFFF=不超时）
- 返回值：TRUE 成功 / FALSE 失败

### 5.7 CH347Uart_Read

- 原型：`BOOL WINAPI CH347Uart_Read(ULONG iIndex, PVOID oBuffer, PULONG ioLength);`
- 参数：同 CH347ReadData（oBuffer 输出，ioLength 输入=期望/输出=实际）
- 返回值：TRUE 成功 / FALSE 失败（超时或缓冲区空）
- 注意事项：读取前可先 `CH347Uart_QueryBufUpload` 查询可用字节数

### 5.8 CH347Uart_Write

- 原型：`BOOL WINAPI CH347Uart_Write(ULONG iIndex, PVOID iBuffer, PULONG ioLength);`
- 参数：同 CH347WriteData
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：HID 模式建议按 512 字节分包

### 5.9 CH347Uart_QueryBufUpload

- 原型：`BOOL WINAPI CH347Uart_QueryBufUpload(ULONG iIndex, LONGLONG *RemainBytes);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | RemainBytes | LONGLONG* | 输出：读缓冲区未取字节数 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**适用于 HID 模式串口**；轮询此值 > 0 再 Read，可避免无效阻塞

### 5.10 CH347Uart_GetDeviceInfor

- 原型：`BOOL WINAPI CH347Uart_GetDeviceInfor(ULONG iIndex, mDeviceInforS *DevInformation);`
- 参数：同 CH347GetDeviceInfor
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：UART 场景下获取设备信息

---

## 六、I2C 函数（9）

2 线接口（SCL/SDA），Host/Master 模式，速度 20KHz ~ 1MHz。

### 6.1 CH347I2C_Set

- 原型：`BOOL WINAPI CH347I2C_Set(ULONG iIndex, ULONG iMode);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iMode | ULONG | 位0-2：000=20KHz, 001=100KHz(默认), 010=400KHz, 011=750KHz, 100=50KHz, 101=200KHz, 110=1MHz；其它位必须为 0 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：I2C 操作前必须先调用

### 6.2 CH347I2C_SetStretch

- 原型：`BOOL WINAPI CH347I2C_SetStretch(ULONG iIndex, BOOL iEnable);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iEnable | BOOL | 0=关闭时钟延展（默认），1=开启 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：从机拉低 SCL 延展时钟时开启（慢速 MCU 从机场景）

### 6.3 CH347I2C_SetDelaymS

- 原型：`BOOL WINAPI CH347I2C_SetDelaymS(ULONG iIndex, ULONG iDelay);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iDelay | ULONG | 延时毫秒数 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**硬件异步延时**，调用后很快返回，在下一个流操作之前延时指定毫秒数

### 6.4 CH347I2C_SetDriverMode

- 原型：`BOOL WINAPI CH347I2C_SetDriverMode(ULONG iIndex, UCHAR iMode);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iMode | UCHAR | 0=开漏模式，1=推挽模式 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：开漏模式需外部上拉；推挽模式由芯片内部驱动

### 6.5 CH347StreamI2C

- 原型：`BOOL WINAPI CH347StreamI2C(ULONG iIndex, ULONG iWriteLength, PVOID iWriteBuffer, ULONG iReadLength, PVOID oReadBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iWriteLength | ULONG | 写数据字节数 |
  | iWriteBuffer | PVOID | 写数据，首字节为 7 位地址左移一位，读方向由库按读长度产生 |
  | iReadLength | ULONG | 读数据字节数 |
  | oReadBuffer | PVOID | 输出：读入数据 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：**I2C 核心通用接口**；一次调用可实现写+读（如"写寄存器地址→读数据"）；无 ACK 检查，需要 ACK 用 _RetACK 版本

### 6.6 CH347StreamI2C_RetACK

分两次读写时，第二次纯读仅提供地址字节，写长度为 1，读方向由 DLL 生成。Windows Python 的 `i2c_transfer` 接受 7 位地址，原 `i2c_stream` 仍接收已移位的地址字节和寄存器。

- 原型：`BOOL WINAPI CH347StreamI2C_RetACK(ULONG iIndex, ULONG iWriteLength, PVOID iWriteBuffer, ULONG iReadLength, PVOID oReadBuffer, PULONG rAckCount);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iWriteLength | ULONG | 写数据字节数 |
  | iWriteBuffer | PVOID | 写数据 |
  | iReadLength | ULONG | 读数据字节数 |
  | oReadBuffer | PVOID | 输出：读入数据 |
  | rAckCount | PULONG | 输出：主机获取到的 ACK 数量 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：返回 ACK 数量可用于判断从机是否应答（设备地址错误时 ACK 少）

### 6.7 CH347ReadEEPROM

- 原型：`BOOL WINAPI CH347ReadEEPROM(ULONG iIndex, EEPROM_TYPE iEepromID, ULONG iAddr, ULONG iLength, PUCHAR oBuffer);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iEepromID | EEPROM_TYPE | 型号 ID_24C01 ~ ID_24C4096（见附录 A） |
  | iAddr | ULONG | 起始地址 |
  | iLength | ULONG | 读取字节数 |
  | oBuffer | PUCHAR | 输出缓冲区 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：EEPROM 专用封装，无需手拼设备地址

### 6.8 CH347WriteEEPROM

- 原型：`BOOL WINAPI CH347WriteEEPROM(ULONG iIndex, EEPROM_TYPE iEepromID, ULONG iAddr, ULONG iLength, PUCHAR iBuffer);`
- 参数：同 ReadEEPROM（iBuffer 为待写数据）
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：注意 EEPROM 页写限制（一般按页分次写，页大小见器件手册）

### 6.9 CH347I2C_SetAckClk_DelayuS

- 原型：`BOOL WINAPI CH347I2C_SetAckClk_DelayuS(ULONG iIndex, ULONG iDelay);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
  | iDelay | ULONG | 延时微秒数 |
- 返回值：TRUE 成功 / FALSE 失败
- 注意事项：设置第 8 位时钟低周期延时时间，**仅适用于 CH347T**

---

## 七、其他（1）

### 7.1 CH339GetChipFuncState

- 原型：`UCHAR WINAPI CH339GetChipFuncState(ULONG iIndex);`
- 参数：
  | 参数 | 类型 | 说明 |
  |---|---|---|
  | iIndex | ULONG | 设备序号 |
- 返回值：功能使能状态位图（CH339W 芯片）：
  | 位 | 掩码 | 含义 |
  |---|---|---|
  | 位7 | 0x80 | USB 转 JTAG 使能（1=使能） |
  | 位6 | 0x40 | USB 转 SPI 使能 |
  | 位5 | 0x20 | USB 转 UART（无流控）使能 |
  | 位4 | 0x10 | USB 转 UART 流控使能 |
  | 位3 | 0x08 | USB 转 I2C 使能 |
  | 位2-0 | | 保留 |
- 注意事项：仅 CH339W 有效；查询当前各接口功能启用状态

---

## 附录 A：结构体定义

### mSpiCfgS（SPI 控制器配置）

```c
typedef struct _SPI_CONFIG {
    UCHAR  iMode;                 // 0-3: SPI Mode0/1/2/3
    UCHAR  iClock;                // 0=60MHz,1=30MHz,2=15MHz,3=7.5MHz,4=3.75MHz,5=1.875MHz,6=937.5KHz,7=468.75KHz
    UCHAR  iByteOrder;            // 0=LSB 低位在前, 1=MSB 高位在前
    USHORT iSpiWriteReadInterval; // SPI 常规读写命令间隔, 单位 uS
    UCHAR  iSpiOutDefaultData;    // SPI 读数据时默认输出数据
    ULONG  iChipSelect;           // 片选控制: 位7=0 忽略片选, 位7=1 有效; 位1:0 = 00/01 选择 CS1/CS2 低有效
    UCHAR  CS1Polarity;           // 位0: CS1 极性, 0=低有效, 1=高有效
    UCHAR  CS2Polarity;           // 位0: CS2 极性, 0=低有效, 1=高有效
    USHORT iIsAutoDeativeCS;      // 操作完成后是否自动撤消片选
    USHORT iActiveDelay;          // 设置片选后到执行读写的延时, 单位 us
    ULONG  iDelayDeactive;        // 撤消片选后的延时, 单位 us
} mSpiCfgS, *mPSpiCfgS;           // #pragma pack(1)
```

### mDeviceInforS（设备信息）

```c
typedef struct _DEV_INFOR {
    UCHAR  iIndex;                 // 当前打开序号
    UCHAR  DevicePath[MAX_PATH];   // 设备链接名, 用于 CreateFile
    UCHAR  UsbClass;               // 驱动类别 0:CH347_USB_CH341, 2:CH347_USB_HID, 3:CH347_USB_VCP
    UCHAR  FuncType;               // 功能类别 0:UART, 1:SPI_I2C, 2:JTAG_I2C, 3:JTAG_IIC_SPI
    CHAR   DeviceID[64];           // USB\VID_xxxx&PID_xxxx
    UCHAR  ChipMode;               // 芯片工作模式 0:Mode0, 1:Mode1, 2:Mode2, 3:Mode3, 4:CH347F
    HANDLE DevHandle;              // 设备句柄
    USHORT BulkOutEndpMaxSize;     // 批量上传端点大小
    USHORT BulkInEndpMaxSize;      // 批量下传端点大小
    UCHAR  UsbSpeedType;           // USB 速度 0:FS, 1:HS, 2:SS
    UCHAR  CH347IfNum;             // USB 接口号，以实际枚举为准
    UCHAR  DataUpEndp;             // 批量上传端点地址
    UCHAR  DataDnEndp;             // 批量下传端点地址
    CHAR   ProductString[64];      // USB 产品字符串
    CHAR   ManufacturerString[64]; // USB 厂商字符串
    ULONG  WriteTimeout;           // USB 写超时
    ULONG  ReadTimeout;            // USB 读超时
    CHAR   FuncDescStr[64];        // 接口功能描述符
    UCHAR  FirewareVer;            // 固件版本（十六进制）
} mDeviceInforS, *mPDeviceInforS;  // #pragma pack(1)
```

### EEPROM_TYPE（EEPROM 型号枚举）

```c
typedef enum _EEPROM_TYPE {
    ID_24C01, ID_24C02, ID_24C04, ID_24C08, ID_24C16,
    ID_24C32, ID_24C64, ID_24C128, ID_24C256, ID_24C512,
    ID_24C1024, ID_24C2048, ID_24C4096
} EEPROM_TYPE;
```

### mUSB_SETUP_PKT / mWIN32_COMMAND（底层命令结构）

```c
typedef struct _USB_SETUP_PKT {   // USB 控制传输建立阶段数据请求包
    UCHAR  mUspReqType;           // 请求类型
    UCHAR  mUspRequest;           // 请求代码
    union  { USHORT mUspValue; struct { UCHAR mUspValueLow; UCHAR mUspValueHigh; }; };
    union  { USHORT mUspIndex; struct { UCHAR mUspIndexLow;  UCHAR mUspIndexHigh;  }; };
    USHORT mLength;               // 数据阶段数据长度
} mUSB_SETUP_PKT, *mPUSB_SETUP_PKT;

typedef struct _WIN32_COMMAND {   // WIN32 命令接口结构
    union  { ULONG mFunction; NTSTATUS mStatus; };  // 输入=功能代码/管道号, 输出=操作状态
    ULONG  mLength;               // 存取长度
    union  { mUSB_SETUP_PKT mSetupPkt; UCHAR mBuffer[512]; };
} mWIN32_COMMAND, *mPWIN32_COMMAND;
```

## 附录 B：常量与宏

| 常量 | 值 | 含义 |
|---|---|---|
| CH347_USB_VENDOR | 0 | VENDOR 驱动形态（SPI/I2C/JTAG/GPIO 全功能） |
| CH347_USB_HID | 2 | HID 驱动形态（免驱，Uart1+SPI+I2C） |
| CH347_USB_VCP | 3 | VCP 串口驱动形态（产生 COM 口） |
| CHIP_TYPE_CH341 | 0 | 芯片类型：CH341 |
| CHIP_TYPE_CH347 | 1 | 芯片类型：CH347/CH347T |
| CHIP_TYPE_CH347F | 2 | 芯片类型：CH347F |
| CHIP_TYPE_CH339W | 3 | 芯片类型：CH339W |
| CH347_FUNC_UART | 0 | 功能：仅 UART |
| CH347_FUNC_SPI_IIC | 1 | 功能：SPI+I2C |
| CH347_FUNC_JTAG_IIC | 2 | 功能：JTAG+I2C |
| CH347_FUNC_JTAG_IIC_SPI | 3 | 功能：JTAG+I2C+SPI（CH347F） |
| mCH347_PACKET_LENGTH | 512 | 数据包最大长度（字节） |
| DEFAULT_READ_TIMEOUT | 500 | 默认读超时（ms） |
| DEFAULT_WRITE_TIMEOUT | 500 | 默认写超时（ms） |
| mCH341_MAX_NUMBER | 32 | 最多同时连接设备数 |
| mCH347_ENDP_DATA_UP | 0x86 | 数据块上传端点地址 |
| mCH347_ENDP_DATA_DOWN | 0x06 | 数据块下传端点地址 |
| CH347_DEVICE_ARRIVAL | 3 | 设备插入事件 |
| CH347_DEVICE_REMOVE_PEND | 1 | 设备将拔出事件 |
| CH347_DEVICE_REMOVE | 0 | 设备拔出事件 |

### 中断状态字节位定义（GPIO 中断 iStatus）

每 GPIO 一个字节：位7=方向（0入/1出），位6=电平（0低/1高），位5=中断模式（0查询/1中断），位4-3=触发模式（00下降/01上升/10双边/11保留），位2-0=保留。

### CH347 底层命令包命令字（供 ReadData/WriteData 使用，详见 `05-底层协议.md`）

| 命令 | 值 | 用途 |
|---|---|---|
| CH347_CMD_INFO_RD | 0xCA | 参数获取（固件版本、JTAG 参数） |
| CH347_CMD_JTAG_INIT | 0xD0 | JTAG 接口初始化 |
| CH347_CMD_JTAG_BIT_OP | 0xD1 | JTAG 引脚位控制 |
| CH347_CMD_JTAG_BIT_OP_RD | 0xD2 | JTAG 引脚位控制并读取 |
| CH347_CMD_JTAG_DATA_SHIFT | 0xD3 | JTAG 数据移位 |
| CH347_CMD_JTAG_DATA_SHIFT_RD | 0xD4 | JTAG 数据移位并读取 |
| CH347_CMD_PIN_CONTROL | 0xE2 | JTAG 引脚（SRST 等）控制 |
| GPIO 控制 | 0xCC | GPIO 方向/电平设置 |
