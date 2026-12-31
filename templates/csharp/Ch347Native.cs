// ============================================================================
// Ch347Native.cs - CH347DLL P/Invoke 声明（C# 互操作层）
// 版权：CH347DLL 及头文件版权归南京沁恒微电子（WCH），本封装仅作开发参考
// 注意：CH347Jtag_WriteReadEx/FastEx 在多数 DLL 版本中未导出，此处未声明
// ============================================================================
using System;
using System.Runtime.InteropServices;

namespace Ch347
{
    /// <summary>驱动形态常量</summary>
    public static class UsbClass
    {
        public const byte VENDOR = 0;
        public const byte HID = 2;
        public const byte VCP = 3;
    }

    /// <summary>芯片类型常量</summary>
    public static class ChipType
    {
        public const byte CH341 = 0;
        public const byte CH347 = 1;
        public const byte CH347F = 2;
        public const byte CH339W = 3;
    }

    /// <summary>功能类型常量</summary>
    public static class FuncType
    {
        public const byte UART = 0;
        public const byte SPI_IIC = 1;
        public const byte JTAG_IIC = 2;
        public const byte JTAG_IIC_SPI = 3;
    }

    /// <summary>SPI 配置结构体（对应 mSpiCfgS，#pragma pack(1)）</summary>
    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct SpiCfgS
    {
        public byte iMode;                 // 0-3: SPI Mode0/1/2/3
        public byte iClock;                // 0=60MHz ... 7=468.75KHz
        public byte iByteOrder;            // 0=LSB, 1=MSB
        public ushort iSpiWriteReadInterval;
        public byte iSpiOutDefaultData;
        public uint iChipSelect;           // 位7=1 启用片选, 位1:0 选 CS1/CS2
        public byte CS1Polarity;
        public byte CS2Polarity;
        public ushort iIsAutoDeativeCS;
        public ushort iActiveDelay;
        public uint iDelayDeactive;
    }

    /// <summary>设备信息结构体（对应 mDeviceInforS，#pragma pack(1)）</summary>
    [StructLayout(LayoutKind.Sequential, Pack = 1, CharSet = CharSet.Ansi)]
    public struct DeviceInforS
    {
        public byte iIndex;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)]
        public string DevicePath;
        public byte UsbClass;
        public byte FuncType;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string DeviceID;
        public byte ChipMode;
        public IntPtr DevHandle;
        public ushort BulkOutEndpMaxSize;
        public ushort BulkInEndpMaxSize;
        public byte UsbSpeedType;
        public byte CH347IfNum;
        public byte DataUpEndp;
        public byte DataDnEndp;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string ProductString;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string ManufacturerString;
        public uint WriteTimeout;
        public uint ReadTimeout;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 64)]
        public string FuncDescStr;
        public byte FirewareVer;
    }

    /// <summary>设备事件回调（对应 mPCH347_NOTIFY_ROUTINE）</summary>
    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    public delegate void NotifyRoutine(uint iEventStatus);

    /// <summary>GPIO 中断回调（对应 mPCH347_INT_ROUTINE）</summary>
    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    public delegate void IntRoutine(IntPtr iStatus);

    /// <summary>
    /// CH347DLL P/Invoke 静态声明。
    /// 默认导入 CH347DLL。64 位进程请将导入名改为 CH347DLLA64 或配置 DLL 解析器。
    /// </summary>
    internal static class Native
    {
        // ---- 公用 ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        internal static extern IntPtr CH347OpenDevice(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347CloseDevice(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347GetDeviceInfor(uint iIndex, out DeviceInforS info);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        internal static extern byte CH347GetChipType(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347GetVersion(uint iIndex, out byte drvVer, out byte dllVer, out byte bcdDevice, out byte chipType);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347GetSerialNumber(uint iIndex, byte[] serial);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SetDeviceNotify(uint iIndex, string deviceId, NotifyRoutine routine);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347ReadData(uint iIndex, byte[] buffer, ref uint length);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347WriteData(uint iIndex, byte[] buffer, ref uint length);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SetTimeout(uint iIndex, uint wTimeout, uint rTimeout);

        // ---- SPI ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_Init(uint iIndex, ref SpiCfgS cfg);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_SetFrequency(uint iIndex, uint speedHz);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_SetDataBits(uint iIndex, byte dataBits);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_GetCfg(uint iIndex, out SpiCfgS cfg);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_ChangeCS(uint iIndex, byte status);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_Write(uint iIndex, uint chipSelect, uint length, uint writeStep, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_Read(uint iIndex, uint chipSelect, uint outLength, ref uint inLength, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SPI_WriteRead(uint iIndex, uint chipSelect, uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347StreamSPI4(uint iIndex, uint chipSelect, uint length, byte[] buffer);

        // ---- JTAG ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_INIT(uint iIndex, byte clockRate);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_GetCfg(uint iIndex, out byte clockRate);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_TmsChange(uint iIndex, byte[] tmsValue, uint step, uint skip);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_IoScan(uint iIndex, byte[] dataBits, uint dataBitsNb,
            [MarshalAs(UnmanagedType.Bool)] bool isRead);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_IoScanT(uint iIndex, byte[] dataBits, uint dataBitsNb,
            [MarshalAs(UnmanagedType.Bool)] bool isRead,
            [MarshalAs(UnmanagedType.Bool)] bool isLastPkt);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        internal static extern uint CH347Jtag_Reset(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_ResetTrst(uint iIndex,
            [MarshalAs(UnmanagedType.Bool)] bool level);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_WriteRead(uint iIndex,
            [MarshalAs(UnmanagedType.Bool)] bool isDR, uint writeBitLength,
            byte[] writeBuf, ref uint readBitLength, byte[] readBuf);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_WriteRead_Fast(uint iIndex,
            [MarshalAs(UnmanagedType.Bool)] bool isDR, uint writeBitLength,
            byte[] writeBuf, ref uint readBitLength, byte[] readBuf);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_SwitchTapState(byte tapState);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_SwitchTapStateEx(uint iIndex, byte tapState);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_ByteWriteDR(uint iIndex, uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_ByteReadDR(uint iIndex, ref uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_ByteWriteIR(uint iIndex, uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_ByteReadIR(uint iIndex, ref uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_BitWriteDR(uint iIndex, uint bitLength, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_BitWriteIR(uint iIndex, uint bitLength, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_BitReadIR(uint iIndex, ref uint bitLength, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Jtag_BitReadDR(uint iIndex, ref uint bitLength, byte[] buffer);

        // ---- GPIO ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347GPIO_Get(uint iIndex, out byte dir, out byte data);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347GPIO_Set(uint iIndex, byte enable, byte dirOut, byte dataOut);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347SetIntRoutine(uint iIndex, byte int0PinN, byte int0TripMode,
            byte int1PinN, byte int1TripMode, IntRoutine routine);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347ReadInter(uint iIndex, byte[] status);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347AbortInter(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347StartIapFwUpate(uint iIndex, uint fwSize);

        // ---- UART ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        internal static extern IntPtr CH347Uart_Open(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_Close(uint iIndex);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_Init(uint iIndex, uint baudRate, byte byteSize, byte parity, byte stopBits, byte byteTimeout);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_GetCfg(uint iIndex, out uint baudRate, out byte byteSize, out byte parity, out byte stopBits, out byte byteTimeout);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_SetTimeout(uint iIndex, uint wTimeout, uint rTimeout);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_Read(uint iIndex, byte[] buffer, ref uint length);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_Write(uint iIndex, byte[] buffer, ref uint length);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_QueryBufUpload(uint iIndex, out long remainBytes);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347Uart_GetDeviceInfor(uint iIndex, out DeviceInforS info);

        // ---- I2C ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347I2C_Set(uint iIndex, uint iMode);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347I2C_SetStretch(uint iIndex,
            [MarshalAs(UnmanagedType.Bool)] bool enable);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347I2C_SetDelaymS(uint iIndex, uint delay);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347I2C_SetDriverMode(uint iIndex, byte mode);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347StreamI2C(uint iIndex, uint writeLength, byte[] writeBuffer, uint readLength, byte[] readBuffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347StreamI2C_RetACK(uint iIndex, uint writeLength, byte[] writeBuffer, uint readLength, byte[] readBuffer, out uint ackCount);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347ReadEEPROM(uint iIndex, int eepromId, uint addr, uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347WriteEEPROM(uint iIndex, int eepromId, uint addr, uint length, byte[] buffer);

        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        [return: MarshalAs(UnmanagedType.Bool)]
        internal static extern bool CH347I2C_SetAckClk_DelayuS(uint iIndex, uint delay);

        // ---- 其他 ----
        [DllImport("CH347DLL", CallingConvention = CallingConvention.StdCall)]
        internal static extern byte CH339GetChipFuncState(uint iIndex);
    }
}
