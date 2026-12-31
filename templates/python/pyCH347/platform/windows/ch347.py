from ...ch347 import BaseAPI
from enum import Enum
import ctypes
from ctypes import wintypes
from pathlib import Path

NOTIFY_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.c_ulong)
INT_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_ubyte))
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
# Windows平台实现
class WindowsCH347API(BaseAPI):
    def __init__(self):
        dll_name = "CH347DLLA64.dll" if ctypes.sizeof(ctypes.c_void_p) == 8 else "CH347DLL.dll"
        bundled = Path(__file__).resolve().parents[2] / "lib" / dll_name
        self.dll = ctypes.WinDLL(str(bundled) if bundled.is_file() else dll_name)
        self.callback = None

        # 定义常用结构体
        class mDeviceInforS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("iIndex", ctypes.c_ubyte),
                ("DevicePath", ctypes.c_char * 260),  # MAX_PATH = 260
                ("UsbClass", ctypes.c_ubyte),
                ("FuncType", ctypes.c_ubyte),
                ("DeviceID", ctypes.c_char * 64),
                ("ChipMode", ctypes.c_ubyte),
                ("DevHandle", wintypes.HANDLE),
                ("BulkOutEndpMaxSize", ctypes.c_ushort),
                ("BulkInEndpMaxSize", ctypes.c_ushort),
                ("UsbSpeedType", ctypes.c_ubyte),
                ("CH347IfNum", ctypes.c_ubyte),
                ("DataUpEndp", ctypes.c_ubyte),
                ("DataDnEndp", ctypes.c_ubyte),
                ("ProductString", ctypes.c_char * 64),
                ("ManufacturerString", ctypes.c_char * 64),
                ("WriteTimeout", ctypes.c_ulong),
                ("ReadTimeout", ctypes.c_ulong),
                ("FuncDescStr", ctypes.c_char * 64),
                ("FirewareVer", ctypes.c_ubyte),
            ]
        self.mDeviceInforS = mDeviceInforS

        class mSpiCfgS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("iMode", ctypes.c_ubyte),
                ("iClock", ctypes.c_ubyte),
                ("iByteOrder", ctypes.c_ubyte),
                ("iSpiWriteReadInterval", ctypes.c_ushort),
                ("iSpiOutDefaultData", ctypes.c_ubyte),
                ("iChipSelect", ctypes.c_ulong),
                ("CS1Polarity", ctypes.c_ubyte),
                ("CS2Polarity", ctypes.c_ubyte),
                ("iIsAutoDeativeCS", ctypes.c_ushort),
                ("iActiveDelay", ctypes.c_ushort),
                ("iDelayDeactive", ctypes.c_ulong),
            ]
        self.mSpiCfgS = mSpiCfgS

        class mSpiConfigS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("SpiCfg", mSpiCfgS),
                ("iSpiFrequency", ctypes.c_ulong), # 频率，单位Hz， 范围218.75KHz ~ 60Mhz
                ("iSpiDataBits", ctypes.c_ubyte),  # 0 = 8, 1 = 16
            ]
        self.mSpiConfigS = mSpiConfigS

        class mI2CCfgS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("i2cClock", ctypes.c_ubyte),      # CH347I2C_Set: 0=20, 1=100, 2=400, 6=1000 kHz
                ("i2cSetStretch", ctypes.c_bool),  # 0=禁用时钟延展, 1=开启时钟延展
                ("i2cSetDelayms", ctypes.c_ulong), # 下一次流传输前进行 x 毫秒延时
                ("i2cDriverMode", ctypes.c_bool),  # 0=标准模式, 1=驱动模式
            ]
        self.mI2CCfgS = mI2CCfgS

        class EEPROM_TYPE(Enum):
            ID_24C01 = 0
            ID_24C02 = 1
            ID_24C04 = 2
            ID_24C08 = 3
            ID_24C16 = 4
            ID_24C32 = 5
            ID_24C64 = 6
            ID_24C128 = 7
            ID_24C256 = 8
            ID_24C512 = 9
            ID_24C1024 = 10
            ID_24C2048 = 11
            ID_24C4096 = 12
        self.EEPROM_TYPE = EEPROM_TYPE

        self.interrupt_c_callback = None
        self.notify_c_callback = None
        # 公共函数绑定
        self.dll.CH347OpenDevice.restype = wintypes.HANDLE
        self.dll.CH347OpenDevice.argtypes = [ctypes.c_ulong]

        self.dll.CH347CloseDevice.restype = wintypes.BOOL
        self.dll.CH347CloseDevice.argtypes = [ctypes.c_ulong]

        self.dll.CH347GetDeviceInfor.restype = wintypes.BOOL
        self.dll.CH347GetDeviceInfor.argtypes = [ctypes.c_ulong, ctypes.POINTER(mDeviceInforS)]

        self.dll.CH347GetChipType.restype = ctypes.c_ubyte
        self.dll.CH347GetChipType.argtypes = [ctypes.c_ulong]

        self.dll.CH347ReadData.restype = wintypes.BOOL
        self.dll.CH347ReadData.argtypes = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH347WriteData.restype = wintypes.BOOL
        self.dll.CH347WriteData.argtypes = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH347SetTimeout.restype = wintypes.BOOL
        self.dll.CH347SetTimeout.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH347GetSerialNumber.restype = wintypes.BOOL
        self.dll.CH347GetSerialNumber.argtypes = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        # 事件通知函数绑定
        self.dll.CH347SetDeviceNotify.restype = wintypes.BOOL
        self.dll.CH347SetDeviceNotify.argtypes = [
            ctypes.c_ulong,      # iIndex
            ctypes.c_char_p,     # iDeviceID
            NOTIFY_ROUTINE  # iNotifyRoutine
        ]

        # SPI 函数绑定
        self.dll.CH347SPI_Init.restype = wintypes.BOOL
        self.dll.CH347SPI_Init.argtypes = [ctypes.c_ulong, ctypes.POINTER(mSpiCfgS)]

        self.dll.CH347SPI_SetFrequency.restype = wintypes.BOOL
        self.dll.CH347SPI_SetFrequency.argtypes = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH347SPI_SetDataBits.restype = wintypes.BOOL
        self.dll.CH347SPI_SetDataBits.argtypes = [ctypes.c_ulong, ctypes.c_ubyte]

        self.dll.CH347SPI_GetCfg.restype = wintypes.BOOL
        self.dll.CH347SPI_GetCfg.argtypes = [ctypes.c_ulong, ctypes.POINTER(mSpiCfgS)]

        self.dll.CH347SPI_ChangeCS.restype = wintypes.BOOL
        self.dll.CH347SPI_ChangeCS.argtypes = [ctypes.c_ulong, ctypes.c_ubyte]

        self.dll.CH347SPI_Read.restype = wintypes.BOOL
        self.dll.CH347SPI_Read.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong), ctypes.c_void_p]

        self.dll.CH347SPI_Write.restype = wintypes.BOOL
        self.dll.CH347SPI_Write.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]

        self.dll.CH347SPI_WriteRead.restype = wintypes.BOOL
        self.dll.CH347SPI_WriteRead.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]

        # I2C 函数绑定
        self.dll.CH347I2C_Set.restype = wintypes.BOOL
        self.dll.CH347I2C_Set.argtypes = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH347I2C_SetStretch.restype = wintypes.BOOL
        self.dll.CH347I2C_SetStretch.argtypes = [ctypes.c_ulong, ctypes.c_bool]

        self.dll.CH347I2C_SetDelaymS.restype = wintypes.BOOL
        self.dll.CH347I2C_SetDelaymS.argtypes = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH347I2C_SetDriverMode.restype = wintypes.BOOL
        self.dll.CH347I2C_SetDriverMode.argtypes = [ctypes.c_ulong, ctypes.c_ubyte]

        self.dll.CH347StreamI2C.restype = wintypes.BOOL
        self.dll.CH347StreamI2C.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p]
        if hasattr(self.dll, "CH347StreamI2C_RetACK"):
            self.dll.CH347StreamI2C_RetACK.restype = wintypes.BOOL
            self.dll.CH347StreamI2C_RetACK.argtypes = [
                *self.dll.CH347StreamI2C.argtypes, ctypes.POINTER(ctypes.c_ulong)
            ]

        self.dll.CH347ReadEEPROM.restype = wintypes.BOOL
        self.dll.CH347ReadEEPROM.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH347WriteEEPROM.restype = wintypes.BOOL
        self.dll.CH347WriteEEPROM.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        # GPIO 函数绑定
        self.dll.CH347GPIO_Get.restype = wintypes.BOOL
        self.dll.CH347GPIO_Get.argtypes = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH347GPIO_Set.restype = wintypes.BOOL
        self.dll.CH347GPIO_Set.argtypes = [ctypes.c_ulong, ctypes.c_ubyte, ctypes.c_ubyte, ctypes.c_ubyte]

        # 中断函数绑定
        self.dll.CH347SetIntRoutine.restype = wintypes.BOOL
        self.dll.CH347SetIntRoutine.argtypes = [
            ctypes.c_ulong,      # iIndex
            ctypes.c_ubyte,      # Int0PinN
            ctypes.c_ubyte,      # Int0TripMode
            ctypes.c_ubyte,      # Int1PinN
            ctypes.c_ubyte,      # Int1TripMode
            INT_ROUTINE   # IntRoutine
        ]
        
        self.dll.CH347ReadInter.restype = wintypes.BOOL
        self.dll.CH347ReadInter.argtypes = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH347AbortInter.restype = wintypes.BOOL
        self.dll.CH347AbortInter.argtypes = [ctypes.c_ulong]

        # UART 函数绑定
        self.dll.CH347Uart_Open.restype = wintypes.HANDLE   # 头文件返回 HANDLE
        self.dll.CH347Uart_Open.argtypes = [ctypes.c_ulong]

        self.dll.CH347Uart_Close.restype = wintypes.BOOL
        self.dll.CH347Uart_Close.argtypes = [ctypes.c_ulong]

        self.dll.CH347Uart_SetDeviceNotify.restype = wintypes.BOOL
        self.dll.CH347Uart_SetDeviceNotify.argtypes = [
            ctypes.c_ulong,                     # iIndex
            ctypes.POINTER(ctypes.c_ubyte),     # iDeviceID
            NOTIFY_ROUTINE                # iNotifyRoutine
        ]

        self.dll.CH347Uart_Init.restype = wintypes.BOOL
        self.dll.CH347Uart_Init.argtypes = [
            ctypes.c_ulong,  # iIndex
            ctypes.c_ulong,  # BaudRate
            ctypes.c_ubyte,  # DataBit
            ctypes.c_ubyte,  # Parity
            ctypes.c_ubyte,  # StopBits
            ctypes.c_ubyte   # ByteTimeout
        ]

        self.dll.CH347Uart_SetTimeout.restype = wintypes.BOOL
        self.dll.CH347Uart_SetTimeout.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH347Uart_Read.restype = wintypes.BOOL
        self.dll.CH347Uart_Read.argtypes = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH347Uart_Write.restype = wintypes.BOOL
        self.dll.CH347Uart_Write.argtypes = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        # JTAG 函数绑定
        self.dll.CH347Jtag_INIT.restype = wintypes.BOOL
        self.dll.CH347Jtag_INIT.argtypes = [ctypes.c_ulong, ctypes.c_ubyte]
        
        self.dll.CH347Jtag_GetCfg.restype = wintypes.BOOL
        self.dll.CH347Jtag_GetCfg.argtypes = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]
        
        self.dll.CH347Jtag_TmsChange.restype = wintypes.BOOL
        self.dll.CH347Jtag_TmsChange.argtypes = [
            ctypes.c_ulong, 
            ctypes.POINTER(ctypes.c_ubyte), 
            ctypes.c_ulong, 
            ctypes.c_ulong
        ]
        
        self.dll.CH347Jtag_IoScan.restype = wintypes.BOOL
        self.dll.CH347Jtag_IoScan.argtypes = [
            ctypes.c_ulong, 
            ctypes.POINTER(ctypes.c_ubyte), 
            ctypes.c_ulong, 
            ctypes.c_bool
        ]
        
        self.dll.CH347Jtag_IoScanT.restype = wintypes.BOOL
        self.dll.CH347Jtag_IoScanT.argtypes = [
            ctypes.c_ulong, 
            ctypes.POINTER(ctypes.c_ubyte), 
            ctypes.c_ulong, 
            ctypes.c_bool,
            ctypes.c_bool
        ]
        
        self.dll.CH347Jtag_Reset.restype = ctypes.c_ulong
        self.dll.CH347Jtag_Reset.argtypes = [ctypes.c_ulong]
        
        self.dll.CH347Jtag_ResetTrst.restype = wintypes.BOOL
        self.dll.CH347Jtag_ResetTrst.argtypes = [ctypes.c_ulong, ctypes.c_bool]
        
        self.dll.CH347Jtag_WriteRead.restype = wintypes.BOOL
        self.dll.CH347Jtag_WriteRead.argtypes = [
            ctypes.c_ulong,
            ctypes.c_bool,
            ctypes.c_ulong,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_WriteRead_Fast.restype = wintypes.BOOL
        self.dll.CH347Jtag_WriteRead_Fast.argtypes = [
            ctypes.c_ulong,
            ctypes.c_bool,
            ctypes.c_ulong,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]
        
        # 注意：CH347Jtag_WriteReadEx / WriteRead_FastEx 在部分 DLL 版本中未导出
        # （头文件 V1.4 有声明，但实测 CH347DLL.DLL 139 导出版与 CH347DLLA64.DLL 132 导出版均无），
        # 因此这里条件绑定，避免加载失败。调用前请用 hasattr 检查。
        if hasattr(self.dll, "CH347Jtag_WriteReadEx"):
            self.dll.CH347Jtag_WriteReadEx.restype = wintypes.BOOL
            self.dll.CH347Jtag_WriteReadEx.argtypes = [
                ctypes.c_ulong,
                ctypes.c_bool,
                ctypes.c_bool,
                ctypes.c_ulong,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.c_void_p
            ]

        if hasattr(self.dll, "CH347Jtag_WriteRead_FastEx"):
            self.dll.CH347Jtag_WriteRead_FastEx.restype = wintypes.BOOL
            self.dll.CH347Jtag_WriteRead_FastEx.argtypes = [
                ctypes.c_ulong,
                ctypes.c_bool,
                ctypes.c_bool,
                ctypes.c_ulong,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.c_void_p
            ]

        self.dll.CH347Jtag_SwitchTapState.restype = wintypes.BOOL
        self.dll.CH347Jtag_SwitchTapState.argtypes = [ctypes.c_ubyte]
        
        self.dll.CH347Jtag_SwitchTapStateEx.restype = wintypes.BOOL
        self.dll.CH347Jtag_SwitchTapStateEx.argtypes = [ctypes.c_ulong, ctypes.c_ubyte]
        
        self.dll.CH347Jtag_ByteWriteDR.restype = wintypes.BOOL
        self.dll.CH347Jtag_ByteWriteDR.argtypes = [
            ctypes.c_ulong,
            ctypes.c_ulong,
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_ByteReadDR.restype = wintypes.BOOL
        self.dll.CH347Jtag_ByteReadDR.argtypes = [
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_ByteWriteIR.restype = wintypes.BOOL
        self.dll.CH347Jtag_ByteWriteIR.argtypes = [
            ctypes.c_ulong,
            ctypes.c_ulong,
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_ByteReadIR.restype = wintypes.BOOL
        self.dll.CH347Jtag_ByteReadIR.argtypes = [
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_BitWriteDR.restype = wintypes.BOOL
        self.dll.CH347Jtag_BitWriteDR.argtypes = [
            ctypes.c_ulong,
            ctypes.c_ulong,
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_BitWriteIR.restype = wintypes.BOOL
        self.dll.CH347Jtag_BitWriteIR.argtypes = [
            ctypes.c_ulong,
            ctypes.c_ulong,
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_BitReadIR.restype = wintypes.BOOL
        self.dll.CH347Jtag_BitReadIR.argtypes = [
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]
        
        self.dll.CH347Jtag_BitReadDR.restype = wintypes.BOOL
        self.dll.CH347Jtag_BitReadDR.argtypes = [
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.c_void_p
        ]

    # 基本方法实现
    def open_device(self, dev_index=0):
        handle = self.dll.CH347OpenDevice(dev_index)
        if not handle or handle == INVALID_HANDLE_VALUE:
            return False
        else:
            return True

    def close_device(self, dev_index=0):
        return self.dll.CH347CloseDevice(dev_index)

    def get_device_info(self, dev_index=0):
        info = self.mDeviceInforS()
        result = self.dll.CH347GetDeviceInfor(dev_index, ctypes.byref(info))
        return info if result else None

    def get_chip_type(self, dev_index=0):
        return self.dll.CH347GetChipType(dev_index)

    def get_serial_number(self, dev_index=0) -> str:
        serial_number_buffer = (ctypes.c_ubyte * 64)()
        result = self.dll.CH347GetSerialNumber(dev_index, serial_number_buffer)
        
        if not result:
            return None      
        raw_bytes = bytes(serial_number_buffer)
        
        null_index = raw_bytes.find(b'\x00')
        if null_index != -1:
            raw_bytes = raw_bytes[:null_index]
        
        try:
            return raw_bytes.decode('utf-8').strip()
        except UnicodeDecodeError:
            return raw_bytes.hex()

    def set_device_timeout(self, dev_index=0, write_timeout=500, read_timeout=500):
        return self.dll.CH347SetTimeout(dev_index, write_timeout, read_timeout)

    def read_data(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH347ReadData(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None

    def write_data(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH347WriteData(dev_index, buffer, ctypes.byref(io_length))
        return bool(result) and io_length.value == length

    def set_device_notify(self, dev_index=0, device_id=None, callback=None):
        self.notify_c_callback = NOTIFY_ROUTINE(callback) if callback else None
        device_id_bytes = ctypes.create_string_buffer(device_id) if device_id else None
        return self.dll.CH347SetDeviceNotify(dev_index, device_id_bytes, self.notify_c_callback)
    
    # SPI 方法实现
    def spi_init(self, dev_index=0, config=None):
        if config is None:
            return False

        # 注意：ctypes 结构体字段默认值为 0，需显式判断（0 频率/0 数据位不合法则跳过）
        if config.iSpiFrequency and config.iSpiFrequency > 0:
            if not self.dll.CH347SPI_SetFrequency(dev_index, config.iSpiFrequency):
                return False

        if config.iSpiDataBits is not None and config.iSpiDataBits in (0, 1):
            if not self.dll.CH347SPI_SetDataBits(dev_index, config.iSpiDataBits):
                return False

        result = self.dll.CH347SPI_Init(dev_index, ctypes.byref(config.SpiCfg))
        return result

    def spi_read(self, dev_index, chip_select, o_length, i_length, buffer):
        io_length = max(i_length, o_length)
        read_buffer = (ctypes.c_ubyte * io_length)()
        for i in range(o_length):
            read_buffer[i] = buffer[i]
        
        result = self.dll.CH347SPI_Read(dev_index, chip_select, o_length, ctypes.byref(ctypes.c_ulong(i_length)), read_buffer)
        if result:
            return bytes(read_buffer[:i_length]) 
        else:
            return None
        
    def spi_write(self, dev_index, chip_select, o_length, o_step_size, buffer):
        if isinstance(buffer, bytes) and len(buffer) == o_length:
            write_buffer = (ctypes.c_ubyte * o_length).from_buffer_copy(buffer)
        else:
            write_buffer = (ctypes.c_ubyte * o_length)(*buffer)
        result = self.dll.CH347SPI_Write(dev_index, chip_select, o_length, o_step_size, write_buffer)
        return result
    
    def spi_write_read(self, dev_index, chip_select, length, buffer):
        rw_buffer = (ctypes.c_ubyte * length)(*buffer)
        result = self.dll.CH347SPI_WriteRead(dev_index, chip_select, length, rw_buffer)
        if result:
            return bytes(rw_buffer)
        else:
            return None
    
    # I2C 方法实现
    def i2c_init(self, dev_index=0, mI2cCfg=None):
        if mI2cCfg is None:
            return False
        if mI2cCfg.i2cSetStretch is True:
            self.dll.CH347I2C_SetStretch(dev_index, mI2cCfg.i2cSetStretch)
        
        if mI2cCfg.i2cSetDelayms > 0:
            self.dll.CH347I2C_SetDelaymS(dev_index, mI2cCfg.i2cSetDelayms)   # 注意 DLL 导出名大小写

        if mI2cCfg.i2cDriverMode is True:
            self.dll.CH347I2C_SetDriverMode(dev_index, mI2cCfg.i2cDriverMode)
        
        result = self.dll.CH347I2C_Set(dev_index, mI2cCfg.i2cClock)
        return result
    
    def i2c_transfer(self, dev_index, address7, payload=b"", read_length=0):
        """7 位地址。纯读仅向 DLL 传地址字节，写后立即读可在同一调用完成。"""
        if not 0 <= address7 <= 0x7f or not 0 <= read_length <= 4096:
            raise ValueError("invalid I2C address or read length")
        if not payload and not read_length:
            raise ValueError("empty I2C transfer")
        if not hasattr(self.dll, "CH347StreamI2C_RetACK"):
            raise OSError("CH347StreamI2C_RetACK unavailable")
        data = bytes([address7 << 1]) + payload
        tx = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
        rx = (ctypes.c_ubyte * read_length)() if read_length else None
        ack = ctypes.c_ulong()
        if not self.dll.CH347StreamI2C_RetACK(
            dev_index, len(data), tx, read_length, rx, ctypes.byref(ack)
        ) or ack.value < len(data):
            raise OSError(f"I2C 0x{address7:02X} TX={data.hex(' ')} RX={read_length} ACK={ack.value}")
        return bytes(rx) if rx is not None else b""

    def i2c_stream(self, dev_index, slave_addr, register_addr, write_data, read_length):
        if write_data is not None:
            # 拼接设备地址与数据
            data = bytes([slave_addr, register_addr]) + write_data
        else:
            data = bytes([slave_addr, register_addr])

        if write_data is None:
            write_length = 0
        else:
            write_length = len(write_data)

        if (read_length != 0):
            read_buffer = (ctypes.c_ubyte * read_length)(0)
        else:
            read_buffer = None
        
        data_buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)

        result = self.dll.CH347StreamI2C(dev_index, ctypes.c_ulong(write_length+2), data_buffer, ctypes.c_ulong(read_length), read_buffer)
        if result:          
            if read_length == 0:
                return True
            return bytes(read_buffer[:read_length])
        else:
            return None
        
    def eeprom_read(self, dev_index, eeprom_type, start_addr, length):
        read_buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH347ReadEEPROM(dev_index, eeprom_type, start_addr, length, read_buffer)
        if result:
            return read_buffer[:length]
        else:
            return None
        
    def eeprom_write(self, dev_index, eeprom_type, start_addr, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH347WriteEEPROM(dev_index, eeprom_type, start_addr, length, write_buffer)
        return result   
    
    # GPIO 方法实现 
    def gpio_get(self, dev_index=0):
        direction = ctypes.c_ubyte()
        value = ctypes.c_ubyte()
        result = self.dll.CH347GPIO_Get(dev_index, ctypes.byref(direction), ctypes.byref(value))
        if result:
            return (direction.value, value.value)
        else:
            return None
        
    def gpio_set(self, dev_index=0, enable=0xFF, direction=0xFF, value=0x00):
        # DLL: CH347GPIO_Set(iIndex, iEnable=有效掩码, iSetDirOut=方向, iSetDataOut=数据)
        result = self.dll.CH347GPIO_Set(dev_index, enable, direction, value)
        return result
    
    # 中断方法实现
    def set_interrupt_routing(self, 
                              dev_index=0, 
                              int0_pin_n=0, 
                              int0_trip_mode=0, 
                              int1_pin_n=0, 
                              int1_trip_mode=0, 
                              callback=None):
        self.interrupt_c_callback = INT_ROUTINE(callback) if callback else None
        result = self.dll.CH347SetIntRoutine(dev_index, int0_pin_n, int0_trip_mode, int1_pin_n, int1_trip_mode, self.interrupt_c_callback)
        return result 
    
    def read_interrupt_status(self, dev_index=0):
        status = ctypes.c_ubyte()
        result = self.dll.CH347ReadInter(dev_index, ctypes.byref(status))
        if result:
            return status.value
        else:
            return None
        
    def abort_interrupt(self, dev_index=0):
        result = self.dll.CH347AbortInter(dev_index)
        return result
    
    # UART 方法实现
    def uart_open(self, dev_index=0):
        handle = self.dll.CH347Uart_Open(dev_index)
        return bool(handle) and handle != INVALID_HANDLE_VALUE
    
    def uart_close(self, dev_index=0):
        result = self.dll.CH347Uart_Close(dev_index)
        return result       
    
    def uart_set_dev_notify(self, dev_index=0, device_id=None, callback=None):
        if callback is None:
            return False

        if device_id is None:
            return False            
        self.notify_c_callback = NOTIFY_ROUTINE(callback) if callback else None
        device_id_bytes = device_id.encode('utf-8') 
        result = self.dll.CH347Uart_SetDeviceNotify(dev_index, device_id_bytes, self.notify_c_callback)
        return result
    
    def uart_init(self, dev_index=0, baud_rate=9600, data_bit=8, parity=0, stop_bits=0, byte_timeout=0):
        result = self.dll.CH347Uart_Init(dev_index, baud_rate, data_bit, parity, stop_bits, byte_timeout)
        return result
    
    def uart_set_timeout(self, dev_index=0, write_timeout=500, read_timeout=500):
        result = self.dll.CH347Uart_SetTimeout(dev_index, write_timeout, read_timeout)
        return result
    
    def uart_read(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH347Uart_Read(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None
    
    def uart_write(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH347Uart_Write(dev_index, buffer, ctypes.byref(io_length))
        return bool(result) and io_length.value == length
    

    # JTAG 函数绑定
    def jtag_init(self, dev_index=0, clock_rate=0):
        return self.dll.CH347Jtag_INIT(dev_index, clock_rate)

    def jtag_get_config(self, dev_index=0):
        clock_rate = ctypes.c_ubyte()
        result = self.dll.CH347Jtag_GetCfg(dev_index, ctypes.byref(clock_rate))
        return clock_rate.value if result else None
    
    def jtag_tms_change(self, dev_index=0, tms_value=None, step=0, skip=0):
        if tms_value is None:
            return False
        tms_buffer = (ctypes.c_ubyte * len(tms_value)).from_buffer_copy(tms_value)
        return self.dll.CH347Jtag_TmsChange(dev_index, tms_buffer, step, skip)
    
    def jtag_io_scan(self, dev_index=0, data_bits=None, data_bits_nb=0, is_read=False):
        if data_bits is None:
            return False

        data_buffer = (ctypes.c_ubyte * len(data_bits)).from_buffer_copy(data_bits)   
        result = self.dll.CH347Jtag_IoScan(dev_index, data_buffer, data_bits_nb, is_read)
        if result:
            if is_read == False:
                return True
            else:
                return bytes(data_buffer[:len(data_bits)])
        else:
            return None
    
    def jtag_io_scan_t(self, dev_index=0, data_bits=None, data_bits_nb=0, is_read=False, is_last_pkt=False):
        if data_bits is None:
            return False

        data_buffer = (ctypes.c_ubyte * len(data_bits)).from_buffer_copy(data_bits)
        result = self.dll.CH347Jtag_IoScanT(dev_index, data_buffer, data_bits_nb, is_read, is_last_pkt)
        if result:
            if is_read == False:
                return True
            else:
                return bytes(data_buffer[:len(data_bits)])
        else:
            return None
    
    def jtag_reset(self, dev_index=0):
        return self.dll.CH347Jtag_Reset(dev_index)
    
    def jtag_reset_trst(self, dev_index=0, level=False):
        return self.dll.CH347Jtag_ResetTrst(dev_index, level)
    
    def jtag_write_read(self, dev_index=0, is_dr=True, write_bit_length=0, write_bit_buffer=None, 
                       read_bit_length=0, read_bit_buffer=None):
        if write_bit_buffer is None:
            write_bit_buffer = b''

        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_WriteRead(dev_index, is_dr, write_bit_length, write_buffer, 
                                             ctypes.byref(read_length), read_buffer)
        
        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None
    
    def jtag_write_read_fast(self, dev_index=0, is_dr=True, write_bit_length=0, write_bit_buffer=None, 
                            read_bit_length=0, read_bit_buffer=None):
        if write_bit_buffer is None:
            write_bit_buffer = b''
        
        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_WriteRead_Fast(dev_index, is_dr, write_bit_length, write_buffer, 
                                                  ctypes.byref(read_length), read_buffer)
        
        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None
    
    def jtag_write_read_ex(self, dev_index=0, is_in_dr_or_ir=False, is_dr=True, write_bit_length=0,
                          write_bit_buffer=None, read_bit_length=0, read_bit_buffer=None):
        if not hasattr(self.dll, "CH347Jtag_WriteReadEx"):
            print("当前 DLL 未导出 CH347Jtag_WriteReadEx，请升级官方 DLL 或改用 jtag_write_read")
            return None
        if write_bit_buffer is None:
            write_bit_buffer = b''

        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)

        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)

        result = self.dll.CH347Jtag_WriteReadEx(dev_index, is_in_dr_or_ir, is_dr, write_bit_length, write_buffer,
                                              ctypes.byref(read_length), read_buffer)

        if result:
            return (True, read_length.value, bytes(read_buffer[:read_length.value]))
        else:
            return (False, 0, None)

    def jtag_write_read_fast_ex(self, dev_index=0, is_in_dr_or_ir=False, is_dr=True, write_bit_length=0,
                               write_bit_buffer=None, read_bit_length=0, read_bit_buffer=None):
        if not hasattr(self.dll, "CH347Jtag_WriteRead_FastEx"):
            print("当前 DLL 未导出 CH347Jtag_WriteRead_FastEx，请升级官方 DLL 或改用 jtag_write_read_fast")
            return None
        if write_bit_buffer is None:
            write_bit_buffer = b''

        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)

        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)

        result = self.dll.CH347Jtag_WriteRead_FastEx(dev_index, is_in_dr_or_ir, is_dr, write_bit_length, write_buffer,
                                                    ctypes.byref(read_length), read_buffer)

        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None

    def jtag_switch_tap_state(self, tap_state=0):
        return self.dll.CH347Jtag_SwitchTapState(tap_state)

    def jtag_switch_tap_state_ex(self, dev_index=0, tap_state=0):
        return self.dll.CH347Jtag_SwitchTapStateEx(dev_index, tap_state)

    def jtag_byte_write_dr(self, dev_index=0, write_length=0, write_buffer=None):
        if write_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_buffer)).from_buffer_copy(write_buffer)
        return self.dll.CH347Jtag_ByteWriteDR(dev_index, write_length, buffer)
    
    def jtag_byte_read_dr(self, dev_index=0, read_length=0, read_buffer=None):

        read_len = ctypes.c_ulong(read_length)
        
        if read_buffer is None:
            buffer = (ctypes.c_ubyte * read_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_buffer)).from_buffer_copy(read_buffer)
        
        result = self.dll.CH347Jtag_ByteReadDR(dev_index, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_byte_write_ir(self, dev_index=0, write_length=0, write_buffer=None):
        if write_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_buffer)).from_buffer_copy(write_buffer)
        return self.dll.CH347Jtag_ByteWriteIR(dev_index, write_length, buffer)
    
    def jtag_byte_read_ir(self, dev_index=0, read_length=0, read_buffer=None):

        read_len = ctypes.c_ulong(read_length)
        
        if read_buffer is None:
            buffer = (ctypes.c_ubyte * read_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_buffer)).from_buffer_copy(read_buffer)
        
        result = self.dll.CH347Jtag_ByteReadIR(dev_index, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_bit_write_dr(self, dev_index=0, write_bit_length=0, write_bit_buffer=None):

        if write_bit_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        return self.dll.CH347Jtag_BitWriteDR(dev_index, write_bit_length, buffer)
    
    def jtag_bit_write_ir(self, dev_index=0, write_bit_length=0, write_bit_buffer=None):

        if write_bit_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        return self.dll.CH347Jtag_BitWriteIR(dev_index, write_bit_length, buffer)
    
    def jtag_bit_read_ir(self, dev_index=0, read_bit_length=0, read_bit_buffer=None):

        read_len = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_BitReadIR(dev_index, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_bit_read_dr(self, dev_index=0, read_bit_length=0, read_bit_buffer=None):
        read_len = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_BitReadDR(dev_index, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None

        
    
        
