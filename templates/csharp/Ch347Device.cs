// ============================================================================
// Ch347Device.cs - CH347 面向对象封装类（IDisposable）
// 统一 5 步流程：OpenDevice → GetDeviceInfor → 接口初始化 → 业务读写 → Close
// 版权：CH347DLL 版权归南京沁恒微电子（WCH），本封装仅作开发参考
// ============================================================================
using System;
using System.Text;

namespace Ch347
{
    /// <summary>CH347 设备封装类。默认打开设备 0，多设备可传 index。</summary>
    public class Ch347Device : IDisposable
    {
        private readonly uint _index;
        private bool _opened;

        /// <summary>设备序号</summary>
        public uint Index => _index;

        /// <summary>是否已打开</summary>
        public bool IsOpened => _opened;

        /// <summary>最近一次失败描述（用于错误排查）</summary>
        public string LastError { get; private set; } = "";

        public Ch347Device(uint index = 0)
        {
            _index = index;
        }

        // ---------------- 生命周期 ----------------

        /// <summary>打开设备。失败时 LastError 说明原因。</summary>
        public bool Open()
        {
            IntPtr h = Native.CH347OpenDevice(_index);
            if (h == new IntPtr(-1))
            {
                LastError = $"打开设备 {_index} 失败。检查驱动(VENDOR)、设备占用、DLL 位数(x86/x64)";
                return false;
            }
            _opened = true;
            return true;
        }

        public void Close()
        {
            if (_opened)
            {
                Native.CH347CloseDevice(_index);
                _opened = false;
            }
        }

        public void Dispose()
        {
            Close();
            GC.SuppressFinalize(this);
        }

        // ---------------- 设备信息 ----------------

        /// <summary>获取设备信息（FuncType/ChipMode/固件版本等）</summary>
        public bool GetDeviceInfor(out DeviceInforS info)
        {
            if (Native.CH347GetDeviceInfor(_index, out info))
                return true;
            LastError = "GetDeviceInfor 失败";
            return false;
        }

        /// <summary>获取芯片类型：0=CH341, 1=CH347/CH347T, 2=CH347F, 3=CH339W</summary>
        public byte GetChipType() => Native.CH347GetChipType(_index);

        /// <summary>获取驱动/DLL/设备版本与芯片类型</summary>
        public bool GetVersion(out byte drvVer, out byte dllVer, out byte bcdDev, out byte chipType)
            => Native.CH347GetVersion(_index, out drvVer, out dllVer, out bcdDev, out chipType);

        /// <summary>获取设备序列号</summary>
        public string GetSerialNumber()
        {
            byte[] buf = new byte[64];
            if (Native.CH347GetSerialNumber(_index, buf))
            {
                int len = Array.IndexOf(buf, (byte)0);
                if (len < 0) len = buf.Length;
                return Encoding.ASCII.GetString(buf, 0, len);
            }
            return "";
        }

        /// <summary>设置读写超时（毫秒，0xFFFFFFFF=不超时）</summary>
        public bool SetTimeout(uint writeTimeout = 500, uint readTimeout = 500)
            => Native.CH347SetTimeout(_index, writeTimeout, readTimeout);

        /// <summary>设置设备插拔通知回调（deviceId 可填 "VID_1A86&PID_xxxx"，null 监控全部）</summary>
        public bool SetDeviceNotify(string deviceId, NotifyRoutine routine)
            => Native.CH347SetDeviceNotify(_index, deviceId, routine);

        /// <summary>底层 USB 读（命令包接口用）</summary>
        public bool ReadData(byte[] buffer, ref uint length)
            => Native.CH347ReadData(_index, buffer, ref length);

        /// <summary>底层 USB 写（命令包接口用）</summary>
        public bool WriteData(byte[] buffer, ref uint length)
            => Native.CH347WriteData(_index, buffer, ref length);

        // ---------------- SPI ----------------

        /// <summary>SPI 初始化（Mode/时钟/字节序/片选）</summary>
        public bool SpiInit(ref SpiCfgS cfg) => Native.CH347SPI_Init(_index, ref cfg);

        /// <summary>设置 SPI 频率（Hz），调用后需重新 SpiInit</summary>
        public bool SpiSetFrequency(uint hz) => Native.CH347SPI_SetFrequency(_index, hz);

        /// <summary>SPI 数据位：0=8bit, 1=16bit</summary>
        public bool SpiSetDataBits(byte bits) => Native.CH347SPI_SetDataBits(_index, bits);

        /// <summary>SPI 全双工传输（读写同一缓冲区）</summary>
        public bool SpiWriteRead(uint chipSelect, byte[] buffer, uint length)
            => Native.CH347SPI_WriteRead(_index, chipSelect, length, buffer);

        /// <summary>SPI 写</summary>
        public bool SpiWrite(uint chipSelect, byte[] buffer, uint length, uint step = 0)
            => Native.CH347SPI_Write(_index, chipSelect, length, step == 0 ? length : step, buffer);

        /// <summary>SPI 读（纯读，效率高）</summary>
        public bool SpiRead(uint chipSelect, uint outLength, ref uint inLength, byte[] buffer)
            => Native.CH347SPI_Read(_index, chipSelect, outLength, ref inLength, buffer);

        // ---------------- JTAG ----------------

        /// <summary>JTAG 初始化（clockRate 0-7）</summary>
        public bool JtagInit(byte clockRate = 3) => Native.CH347Jtag_INIT(_index, clockRate);

        /// <summary>JTAG 复位（回 Test-Logic Reset）</summary>
        public uint JtagReset() => Native.CH347Jtag_Reset(_index);

        /// <summary>TMS 状态切换（低位先发）</summary>
        public bool JtagTmsChange(byte[] tmsValue, uint step, uint skip = 0)
            => Native.CH347Jtag_TmsChange(_index, tmsValue, step, skip);

        /// <summary>Shift-DR/IR 移位（执行后切 Exit）</summary>
        public bool JtagIoScan(byte[] dataBits, uint dataBitsNb, bool isRead)
            => Native.CH347Jtag_IoScan(_index, dataBits, dataBitsNb, isRead);

        /// <summary>Shift-DR/IR 移位（可停留 Shift 状态用于分包）</summary>
        public bool JtagIoScanT(byte[] dataBits, uint dataBitsNb, bool isRead, bool isLastPkt)
            => Native.CH347Jtag_IoScanT(_index, dataBits, dataBitsNb, isRead, isLastPkt);

        /// <summary>JTAG 位流读写（少量数据）</summary>
        public bool JtagWriteRead(bool isDR, byte[] writeBuf, uint writeBitLength, out byte[] readBuf)
        {
            readBuf = new byte[writeBitLength / 8 + 8];
            uint readLen = (uint)readBuf.Length;
            return Native.CH347Jtag_WriteRead(_index, isDR, writeBitLength, writeBuf, ref readLen, readBuf);
        }

        /// <summary>JTAG 位流批量读写（≤4096 字节）</summary>
        public bool JtagWriteReadFast(bool isDR, byte[] writeBuf, uint writeBitLength, out byte[] readBuf)
        {
            readBuf = new byte[writeBitLength / 8 + 8];
            uint readLen = (uint)readBuf.Length;
            return Native.CH347Jtag_WriteRead_Fast(_index, isDR, writeBitLength, writeBuf, ref readLen, readBuf);
        }

        /// <summary>单步切换 TAP 状态机（0-6）</summary>
        public bool JtagSwitchTapState(byte tapState) => Native.CH347Jtag_SwitchTapState(tapState);

        /// <summary>TRST 硬件复位（level: false=拉低, true=拉高）</summary>
        public bool JtagResetTrst(bool level) => Native.CH347Jtag_ResetTrst(_index, level);

        // ---------------- GPIO ----------------

        /// <summary>读取 GPIO 方向与电平</summary>
        public bool GpioGet(out byte dir, out byte data)
            => Native.CH347GPIO_Get(_index, out dir, out data);

        /// <summary>设置 GPIO（enable=掩码, dirOut=方向, dataOut=电平）</summary>
        public bool GpioSet(byte enable, byte dirOut, byte dataOut)
            => Native.CH347GPIO_Set(_index, enable, dirOut, dataOut);

        /// <summary>设置 GPIO 中断回调</summary>
        public bool SetIntRoutine(byte int0PinN, byte int0TripMode, byte int1PinN, byte int1TripMode, IntRoutine routine)
            => Native.CH347SetIntRoutine(_index, int0PinN, int0TripMode, int1PinN, int1TripMode, routine);

        // ---------------- UART ----------------

        /// <summary>打开串口</summary>
        public bool UartOpen()
        {
            IntPtr h = Native.CH347Uart_Open(_index);
            if (h == new IntPtr(-1))
            {
                LastError = "UartOpen 失败（VCP 驱动未装或模式不含 UART）";
                return false;
            }
            return true;
        }

        /// <summary>串口初始化（baud 1200-9000000; parity 0=None 1=Odd 2=Even 3=Mark 4=Space; stop 0=1位 1=1.5位 2=2位）</summary>
        public bool UartInit(uint baudRate, byte byteSize = 8, byte parity = 0, byte stopBits = 0, byte byteTimeout = 0)
            => Native.CH347Uart_Init(_index, baudRate, byteSize, parity, stopBits, byteTimeout);

        public bool UartRead(byte[] buffer, ref uint length)
            => Native.CH347Uart_Read(_index, buffer, ref length);

        public bool UartWrite(byte[] buffer, ref uint length)
            => Native.CH347Uart_Write(_index, buffer, ref length);

        public bool UartClose() => Native.CH347Uart_Close(_index);

        /// <summary>查询读缓冲区未取字节数（HID 模式串口适用）</summary>
        public bool UartQueryBufUpload(out long remain)
            => Native.CH347Uart_QueryBufUpload(_index, out remain);

        // ---------------- I2C ----------------

        /// <summary>I2C 速度设置（位0-2: 000=20K 001=100K 010=400K 011=750K 100=50K 101=200K 110=1M）</summary>
        public bool I2CSet(uint mode) => Native.CH347I2C_Set(_index, mode);

        /// <summary>时钟延展开关（慢速从机开启）</summary>
        public bool I2CSetStretch(bool enable) => Native.CH347I2C_SetStretch(_index, enable);

        /// <summary>I2C 数据流（首字节=设备地址+方向位）</summary>
        public bool I2CStream(byte[] writeBuffer, uint writeLength, byte[] readBuffer, uint readLength)
            => Native.CH347StreamI2C(_index, writeLength, writeBuffer, readLength, readBuffer);

        /// <summary>读 EEPROM（eepromId: 0=24C01 ... 12=24C4096）</summary>
        public bool EepromRead(int eepromId, uint addr, byte[] buffer, uint length)
            => Native.CH347ReadEEPROM(_index, eepromId, addr, length, buffer);

        /// <summary>写 EEPROM</summary>
        public bool EepromWrite(int eepromId, uint addr, byte[] buffer, uint length)
            => Native.CH347WriteEEPROM(_index, eepromId, addr, length, buffer);
    }
}
