import ctypes
from enum import Enum
from ctypes import c_int, c_char_p, c_bool, c_uint8, c_uint16, c_uint32, POINTER, Structure, byref
import os

ERR_INVAL = -1
ERR_RANGE = -2
ERR_IOCTL = -3

TYPE_TTY = 0
TYPE_HID = 1
TYPE_VCP = 2

INT_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.c_int)

class LinuxCH347API:
    def __init__(self):
        try:
            # 尝试加载库
            self.dll = ctypes.CDLL("libch347.so")
        except OSError as e:
            raise RuntimeError(f"无法加载 libch347.so（具体原因：{e}）。请检查该动态库是否存在，以及其处理器架构是否与当前系统匹配。") 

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

        class CHIP_TYPE(Enum):
            CHIP_CH341 = 0
            CHIP_CH347T = 1
            CHIP_CH347F = 2
            CHIP_CH339W = 3
            CHIP_CH346C = 4
        self.CHIP_TYPE = CHIP_TYPE

        class FUNCTYPE(Enum):
            TYPE_TTY = 0
            TYPE_HID = 1
            TYPE_VCP = 2
        self.FUNCTYPE = FUNCTYPE
        
        class mSpiCfgS(Structure):
            _pack_ = 1
            _fields_ = [
                ("iMode", c_uint8),
                ("iClock", c_uint8),
                ("iByteOrder", c_uint8),
                ("iSpiWriteReadInterval", c_uint16),
                ("iSpiOutDefaultData", c_uint8),
                ("iChipSelect", c_uint32),
                ("CS1Polarity", c_uint8),
                ("CS2Polarity", c_uint8),
                ("iIsAutoDeativeCS", c_uint16),
                ("iActiveDelay", c_uint16),
                ("iDelayDeactive", c_uint32),
            ]
        self.mSpiCfgS = mSpiCfgS

        class SPI_InitTypeDef(Structure):
            _pack_ = 1
            _fields_ = [
                ("SPI_Direction", c_uint16),
                ("SPI_Mode", c_uint16),
                ("SPI_DataSize", c_uint16),
                ("SPI_CPOL", c_uint16),
                ("SPI_CPHA", c_uint16),
                ("SPI_NSS", c_uint16),
                ("SPI_BaudRatePrescaler", c_uint16),
                ("SPI_FirstBit", c_uint16),
                ("SPI_CRCPolynomial", c_uint16),
            ]
        self.SPI_InitTypeDef = SPI_InitTypeDef

        class StreamHwCfgS(Structure):
            _pack_ = 1
            _fields_ = [
                ("SPIInitCfg", SPI_InitTypeDef),
                ("SpiWriteReadInterval", c_uint16),
                ("SpiOutDefaultData", c_uint8),
                ("OtherCfg", c_uint8),
                ("Reserved", c_uint8 * 4),
            ]
        self.StreamHwCfgS = StreamHwCfgS

        class mDeviceInforS(Structure):
            _pack_ = 1
            _fields_ = [
                ("fd", c_int),
                ("FuncType", c_uint8),
                ("DeviceID", ctypes.c_char * 64),
                ("ChipMode", c_uint8),
                ("BulkOutEndpMaxSize", c_uint16),
                ("BulkInEndpMaxSize", c_uint16),
                ("UsbSpeedType", c_uint8),
                ("CH347IfNum", c_uint8),
                ("ProductString", ctypes.c_char * 64),
                ("ManufacturerString", ctypes.c_char * 64),
                ("WriteTimeout", c_uint32),
                ("ReadTimeout", c_uint32),
                ("FirewareVer", c_uint8),
                ("CmdDataMaxSize", c_uint32),
                ("dllUserSpiCfg", mSpiCfgS),
                ("dllHwCfg", StreamHwCfgS),
                ("CMDPKT_DATA_MAX_BITS", c_int),
                ("MaxBitsPerBulk", c_int),
                ("MaxBytesPerBulk", c_int),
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

        class mI2CCfgS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("i2cClock", ctypes.c_ubyte),      # 0=100KHz, 1=400KHz, 2=1MHz
                ("i2cSetStretch ", ctypes.c_bool), # 0=禁用时钟延展, 1=开启时钟延展
                ("i2cSetDelayms", ctypes.c_ulong), # 下一次流传输前进行 x 毫秒延时
                ("i2cDriverMode", ctypes.c_bool),  # 0=标准模式, 1=驱动模式
            ]
        self.mI2CCfgS = mI2CCfgS

        self.interrupt_c_callback = None

        # CH347_GetLibInfo
        self.dll.CH347GetLibInfo.argtypes = []
        self.dll.CH347GetLibInfo.restype = c_char_p

        self.dll.CH347OpenDevice.argtypes = [c_char_p]
        self.dll.CH347OpenDevice.restype = c_int

        # CH347CloseDevice
        self.dll.CH347CloseDevice.argtypes = [c_int]
        self.dll.CH347CloseDevice.restype = c_bool

        # CH34xSetTimeout
        self.dll.CH34xSetTimeout.argtypes = [c_int, c_uint32, c_uint32]
        self.dll.CH34xSetTimeout.restype = c_bool

        # CH34x_GetDriverVersion
        self.dll.CH34x_GetDriverVersion.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte)]
        self.dll.CH34x_GetDriverVersion.restype = c_bool

        # CH34x_GetChipVersion
        self.dll.CH34x_GetChipVersion.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte)]
        self.dll.CH34x_GetChipVersion.restype = c_bool

        # CH34x_GetChipType
        self.dll.CH34x_GetChipType.argtypes = [c_int, ctypes.POINTER(ctypes.c_ulong)]
        self.dll.CH34x_GetChipType.restype = c_bool

        # CH34X_GetDeviceID
        self.dll.CH34X_GetDeviceID.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32)]
        self.dll.CH34X_GetDeviceID.restype = c_bool

        # CH347_OE_Enable
        self.dll.CH347_OE_Enable.argtypes = [c_int]
        self.dll.CH347_OE_Enable.restype = c_bool

        # CH347SPI_GetHwStreamCfg
        self.dll.CH347SPI_GetHwStreamCfg.argtypes = [c_int, POINTER(StreamHwCfgS)]
        self.dll.CH347SPI_GetHwStreamCfg.restype = c_bool

        # CH347SPI_SetFrequency
        self.dll.CH347SPI_SetFrequency.argtypes = [c_int, c_uint32]
        self.dll.CH347SPI_SetFrequency.restype = c_bool

        # CH347SPI_SetAutoCS
        self.dll.CH347SPI_SetAutoCS.argtypes = [c_int, c_bool]
        self.dll.CH347SPI_SetAutoCS.restype = c_bool

        # CH347SPI_SetDataBits
        self.dll.CH347SPI_SetDataBits.argtypes = [c_int, c_uint8]
        self.dll.CH347SPI_SetDataBits.restype = c_bool

        # CH347SPI_Init
        self.dll.CH347SPI_Init.argtypes = [c_int, ctypes.POINTER(mSpiCfgS)]
        self.dll.CH347SPI_Init.restype = c_bool

        # CH347SPI_GetCfg
        self.dll.CH347SPI_GetCfg.argtypes = [c_int, ctypes.POINTER(mSpiCfgS)]
        self.dll.CH347SPI_GetCfg.restype = c_bool

        # CH347SPI_ChangeCS
        self.dll.CH347SPI_ChangeCS.argtypes = [c_int, c_uint8]
        self.dll.CH347SPI_ChangeCS.restype = c_bool

        # CH347SPI_Write
        self.dll.CH347SPI_Write.argtypes = [c_int, c_bool, c_uint8, c_int, c_int, ctypes.c_void_p]
        self.dll.CH347SPI_Write.restype = c_bool

        # CH347SPI_Read
        self.dll.CH347SPI_Read.argtypes = [c_int, c_bool, c_uint8, c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
        self.dll.CH347SPI_Read.restype = c_bool

        # CH347SPI_WriteRead
        self.dll.CH347SPI_WriteRead.argtypes = [c_int, c_bool, c_uint8, c_int, ctypes.c_void_p]
        self.dll.CH347SPI_WriteRead.restype = c_bool

        # CH347Jtag_Reset
        self.dll.CH347Jtag_Reset.argtypes = [c_int]
        self.dll.CH347Jtag_Reset.restype = c_int

        # CH347Jtag_ResetTrst
        self.dll.CH347Jtag_ResetTrst.argtypes = [c_int, c_bool]
        self.dll.CH347Jtag_ResetTrst.restype = c_bool

        # CH347Jtag_INIT
        self.dll.CH347Jtag_INIT.argtypes = [c_int, c_uint8]
        self.dll.CH347Jtag_INIT.restype = c_bool

        # CH347Jtag_GetCfg
        self.dll.CH347Jtag_GetCfg.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte)]
        self.dll.CH347Jtag_GetCfg.restype = c_bool

        # CH347Jtag_ClockTms
        self.dll.CH347Jtag_ClockTms.argtypes = [ctypes.POINTER(ctypes.c_ubyte), c_uint32, c_uint32]
        self.dll.CH347Jtag_ClockTms.restype = c_uint32

        # CH347Jtag_IdleClock
        self.dll.CH347Jtag_IdleClock.argtypes = [ctypes.POINTER(ctypes.c_ubyte), c_uint32]
        self.dll.CH347Jtag_IdleClock.restype = c_uint32

        # CH347Jtag_TmsChange
        self.dll.CH347Jtag_TmsChange.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte), c_uint32, c_uint32]
        self.dll.CH347Jtag_TmsChange.restype = c_bool

        # CH347Jtag_IoScan
        self.dll.CH347Jtag_IoScan.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte), c_uint32, c_bool]
        self.dll.CH347Jtag_IoScan.restype = c_bool

        # CH347Jtag_IoScanT
        self.dll.CH347Jtag_IoScanT.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte), c_uint32, c_bool, c_bool]
        self.dll.CH347Jtag_IoScanT.restype = c_bool

        # CH347Jtag_WriteRead
        self.dll.CH347Jtag_WriteRead.argtypes = [
            c_int,          # fd
            c_bool,         # IsDR
            c_int,          # iWriteBitLength
            ctypes.c_void_p,       # iWriteBitBuffer
            ctypes.POINTER(ctypes.c_uint32),  # oReadBitLength
            ctypes.c_void_p        # oReadBitBuffer
        ]
        self.dll.CH347Jtag_WriteRead.restype = c_bool

        # CH347Jtag_WriteRead_Fast
        self.dll.CH347Jtag_WriteRead_Fast.argtypes = [
            c_int,          # fd
            c_bool,         # IsDR
            c_int,          # iWriteLength
            ctypes.c_void_p,       # iWriteBuffer
            ctypes.POINTER(ctypes.c_uint32),  # oReadLength
            ctypes.c_void_p        # oReadBuffer
        ]
        self.dll.CH347Jtag_WriteRead_Fast.restype = c_bool

        # CH347Jtag_SwitchTapState
        self.dll.CH347Jtag_SwitchTapState.argtypes = [c_int, c_uint8]
        self.dll.CH347Jtag_SwitchTapState.restype = c_bool

        # CH347Jtag_ByteWriteDR
        self.dll.CH347Jtag_ByteWriteDR.argtypes = [c_int, c_int, ctypes.c_void_p]
        self.dll.CH347Jtag_ByteWriteDR.restype = c_bool

        # CH347Jtag_ByteReadDR
        self.dll.CH347Jtag_ByteReadDR.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
        self.dll.CH347Jtag_ByteReadDR.restype = c_bool

        # CH347Jtag_ByteWriteIR
        self.dll.CH347Jtag_ByteWriteIR.argtypes = [c_int, c_int, ctypes.c_void_p]
        self.dll.CH347Jtag_ByteWriteIR.restype = c_bool

        # CH347Jtag_ByteReadIR
        self.dll.CH347Jtag_ByteReadIR.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
        self.dll.CH347Jtag_ByteReadIR.restype = c_bool

        # CH347Jtag_BitWriteDR
        self.dll.CH347Jtag_BitWriteDR.argtypes = [c_int, c_int, ctypes.c_void_p]
        self.dll.CH347Jtag_BitWriteDR.restype = c_bool

        # CH347Jtag_BitWriteIR
        self.dll.CH347Jtag_BitWriteIR.argtypes = [c_int, c_int, ctypes.c_void_p]
        self.dll.CH347Jtag_BitWriteIR.restype = c_bool

        # CH347Jtag_BitReadIR
        self.dll.CH347Jtag_BitReadIR.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
        self.dll.CH347Jtag_BitReadIR.restype = c_bool

        # CH347Jtag_BitReadDR
        self.dll.CH347Jtag_BitReadDR.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p]
        self.dll.CH347Jtag_BitReadDR.restype = c_bool

        # CH347GPIO_Get
        self.dll.CH347GPIO_Get.argtypes = [c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]
        self.dll.CH347GPIO_Get.restype = c_bool

        # CH347GPIO_Set
        self.dll.CH347GPIO_Set.argtypes = [c_int, c_uint8, c_uint8, c_uint8]
        self.dll.CH347GPIO_Set.restype = c_bool

        # CH347GPIO_IRQ_Set
        self.dll.CH347GPIO_IRQ_Set.argtypes = [c_int, c_uint8, c_bool, c_uint8, ctypes.c_void_p]
        self.dll.CH347GPIO_IRQ_Set.restype = c_bool

        # CH347Uart_Open
        self.dll.CH347Uart_Open.argtypes = [c_char_p]  # const char *pathname
        self.dll.CH347Uart_Open.restype = c_int

        # CH347Uart_Close
        self.dll.CH347Uart_Close.argtypes = [c_int]
        self.dll.CH347Uart_Close.restype = c_bool

        # CH347Uart_GetCfg
        self.dll.CH347Uart_GetCfg.argtypes = [
            c_int,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_ubyte), 
            ctypes.POINTER(ctypes.c_ubyte),   
            ctypes.POINTER(ctypes.c_ubyte),   
            ctypes.POINTER(ctypes.c_ubyte) 
        ]
        self.dll.CH347Uart_GetCfg.restype = c_bool  

            # CH347Uart_Init
        self.dll.CH347Uart_Init.argtypes = [
            c_int,
            c_int,        # BaudRate
            c_uint8,      # ByteSize
            c_uint8,      # Parity
            c_uint8,      # StopBits
            c_uint8       # ByteTimeout
        ]
        self.dll.CH347Uart_Init.restype = c_bool

        # CH347Uart_Read
        self.dll.CH347Uart_Read.argtypes = [
            c_int,
            ctypes.c_void_p,           
            ctypes.POINTER(ctypes.c_uint32)    
        ]
        self.dll.CH347Uart_Read.restype = c_bool

        # CH347Uart_Write
        self.dll.CH347Uart_Write.argtypes = [
            c_int,
            ctypes.c_void_p,       
            ctypes.POINTER(ctypes.c_uint32)  
        ]
        self.dll.CH347Uart_Write.restype = c_bool

        # CH347I2C_Set
        self.dll.CH347I2C_Set.argtypes = [c_int, c_int] 
        self.dll.CH347I2C_Set.restype = c_bool

        # CH347I2C_SetStretch
        self.dll.CH347I2C_SetStretch.argtypes = [c_int, c_bool]
        self.dll.CH347I2C_SetStretch.restype = c_bool

        # CH347I2C_SetDriveMode
        self.dll.CH347I2C_SetDriveMode.argtypes = [c_int, c_uint8]
        self.dll.CH347I2C_SetDriveMode.restype = c_bool

        # CH347I2C_SetIgnoreNack
        self.dll.CH347I2C_SetIgnoreNack.argtypes = [c_int, c_uint8]
        self.dll.CH347I2C_SetIgnoreNack.restype = c_bool

        self.dll.CH347I2C_SetDelaymS.argtypes = [c_int, c_int]
        self.dll.CH347I2C_SetDelaymS.restype = c_bool

        self.dll.CH347I2C_SetAckClk_DelayuS.argtypes = [c_int, c_int]
        self.dll.CH347I2C_SetAckClk_DelayuS.restype = c_bool

        self.dll.CH347StreamI2C.argtypes = [
            c_int,          
            c_int,          
            ctypes.c_void_p,    
            c_int,     
            ctypes.c_void_p       
        ]
        self.dll.CH347StreamI2C.restype = c_bool

        self.dll.CH347StreamI2C_RetAck.argtypes = [
            c_int,        
            c_int,     
            ctypes.c_void_p,    
            c_int,     
            ctypes.c_void_p,     
            ctypes.POINTER(ctypes.c_uint)
        ]
        self.dll.CH347StreamI2C_RetAck.restype = c_bool

        self.dll.CH347ReadEEPROM.argtypes = [
            c_int,          
            c_int,            
            c_int,     
            c_int,            
            ctypes.POINTER(ctypes.c_ubyte)
        ]
        self.dll.CH347ReadEEPROM.restype = c_bool

        self.dll.CH347WriteEEPROM.argtypes = [
            c_int,          
            c_int,          
            c_int,         
            c_int,            
            ctypes.POINTER(ctypes.c_ubyte)   
        ]
        self.dll.CH347WriteEEPROM.restype = c_bool

    def get_lib_info(self):
        result = self.dll.CH347GetLibInfo()
        return result.decode('utf-8')

    def open_device(self, device_path):
        return self.dll.CH347OpenDevice(device_path.encode('utf-8'))

    def close_device(self, fd=0):
        return self.dll.CH347CloseDevice(fd)

    def set_device_timeout(self, fd=0, write_timeout=500, read_timeout=500):
        return self.dll.CH34xSetTimeout(fd, write_timeout, read_timeout)

    def get_driver_version(self, fd=0):
        version = ctypes.c_ubyte()
        result = self.dll.CH34x_GetDriverVersion(fd, ctypes.byref(version))
        return str(version.value) if result else None

    def get_chip_version(self, fd=0):
        version = ctypes.c_ubyte()
        result = self.dll.CH34x_GetChipVersion(fd, ctypes.byref(version))
        return str(version.value) if result else None

    def get_chip_type(self, fd=0):
        chip_type = ctypes.c_ulong()
        result = self.dll.CH34x_GetChipType(fd, ctypes.byref(chip_type))
        return str(chip_type.value) if result else None

    def get_device_id(self, fd=0):
        device_id = c_uint32
        result = self.dll.CH34X_GetDeviceID(fd, ctypes.byref(device_id))
        return device_id.value if result else None

    def oe_enable(self, fd=0):
        result = self.dll.CH347_OE_Enable(fd)
        return bool(result)
    
#SPI Part
    def spi_get_hw_stream_cfg(self, fd=0):
        cfg = self.StreamHwCfgS
        result = self.dll.CH347SPI_GetHwStreamCfg(fd, ctypes.byref(cfg))
        return cfg if result else None

    def spi_set_frequency(self, fd, freq):
        return bool(self.dll.CH347SPI_SetFrequency(fd, c_uint32(freq)))

    def spi_set_auto_cs(self, fd, enable):
        return bool(self.dll.CH347SPI_SetAutoCS(fd, c_bool(enable)))

    def spi_set_data_bits(self, fd, bits):
        return bool(self.dll.CH347SPI_SetDataBits(fd, c_uint8(bits)))

    def spi_init(self, fd, config):
        return bool(self.dll.CH347SPI_Init(fd, ctypes.byref(config)))

    def spi_get_cfg(self, fd):
        cfg = self.mSpiCfgS
        result = self.dll.CH347SPI_GetCfg(fd, ctypes.byref(cfg))
        return cfg if result else None

    def spi_change_cs(self, fd, cs):
        return bool(self.dll.CH347SPI_ChangeCS(fd, c_uint8(cs)))

    def spi_write(self, fd, ignoreCS, chip_select, o_length, o_step_size, write_buffer):
        if isinstance(write_buffer, list):
            data = bytes(write_buffer)
        elif isinstance(write_buffer, (bytes, bytearray)):
            data = bytes(write_buffer)
        else:
            raise TypeError("write_buffer must be list, bytes, or bytearray")
        o_length = min(o_length, len(data))
        c_buffer = (c_uint8 * len(data))(*data)
        result = self.dll.CH347SPI_Write(
            fd,
            c_bool(ignoreCS),        
            c_uint8(chip_select),   
            o_length,       
            o_step_size, 
            c_buffer         
        )
        return bool(result)

    def spi_read(self, fd, ignoreCS, chip_select, o_length, i_length, buffer):
        io_length = max(i_length, o_length)
        read_buffer = (ctypes.c_ubyte * io_length)()
        for i in range(o_length):
            read_buffer[i] = buffer[i]
        
        result = self.dll.CH347SPI_Read(fd, c_bool(ignoreCS), chip_select, o_length, ctypes.byref(ctypes.c_uint32(i_length)), read_buffer)
        if result:
            return bytes(read_buffer[:i_length]) 
        else:
            return None

    def spi_write_read(self, fd, ignoreCS, chip_select, length, buffer):
        rw_buffer = (ctypes.c_ubyte * length)(*buffer)
        result = self.dll.CH347SPI_WriteRead(fd, c_bool(ignoreCS), chip_select, length, rw_buffer)
        if result:
            return bytes(rw_buffer)
        else:
            return None
        
# JTAG Part
    
    def jtag_init(self, fd, clock_rate=0):
        return self.dll.CH347Jtag_INIT(fd, clock_rate)
    
    def jtag_get_config(self, fd):
        clock_rate = ctypes.c_ubyte()
        result = self.dll.CH347Jtag_GetCfg(fd, ctypes.byref(clock_rate))
        return clock_rate.value if result else None
    
    def jtag_tms_change(self, fd, tms_value=None, step=0, skip=0):
        if tms_value is None:
            return False
        
        tms_buffer = (ctypes.c_ubyte * len(tms_value)).from_buffer_copy(tms_value)
        return self.dll.CH347Jtag_TmsChange(fd, tms_buffer, step, skip)
    
    def jtag_io_scan(self, fd, data_bits=None, data_bits_nb=0, is_read=False):
        if data_bits is None:
            return False

        data_buffer = (ctypes.c_ubyte * len(data_bits)).from_buffer_copy(data_bits)   
        result = self.dll.CH347Jtag_IoScan(fd, data_buffer, data_bits_nb, is_read)
        if result:
            if is_read == False:
                return True
            else:
                return bytes(data_buffer[:len(data_bits)])
        else:
            return None
    
    def jtag_io_scan_t(self, fd, data_bits=None, data_bits_nb=0, is_read=False, is_last_pkt=False):
        if data_bits is None:
            return False

        data_buffer = (ctypes.c_ubyte * len(data_bits)).from_buffer_copy(data_bits)
        result = self.dll.CH347Jtag_IoScanT(fd, data_buffer, data_bits_nb, is_read, is_last_pkt)
        if result:
            if is_read == False:
                return True
            else:
                return bytes(data_buffer[:len(data_bits)])
        else:
            return None

    def jtag_reset(self, fd):
        return self.dll.CH347Jtag_Reset(fd)
    
    def jtag_reset_trst(self, fd, level=False):
        return self.dll.CH347Jtag_ResetTrst(fd, level)
    
    def jtag_write_read(self, fd, is_dr=True, write_bit_length=0, write_bit_buffer=None, 
                       read_bit_length=0, read_bit_buffer=None):
        if write_bit_buffer is None:
            write_bit_buffer = b''

        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_WriteRead(fd, is_dr, write_bit_length, write_buffer, 
                                             ctypes.byref(read_length), read_buffer)
        
        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None
    
    def jtag_write_read_fast(self, fd, is_dr=True, write_bit_length=0, write_bit_buffer=None, 
                            read_bit_length=0, read_bit_buffer=None):
        if write_bit_buffer is None:
            write_bit_buffer = b''
        
        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_WriteRead_Fast(fd, is_dr, write_bit_length, write_buffer, 
                                                  ctypes.byref(read_length), read_buffer)
        
        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None
        
    def jtag_write_read_fast_ex(self, fd, is_in_dr_or_ir=False, is_dr=True, write_bit_length=0, 
                               write_bit_buffer=None, read_bit_length=0, read_bit_buffer=None):
        if write_bit_buffer is None:
            write_bit_buffer = b''
        
        write_buffer = (ctypes.c_ubyte * len(write_bit_buffer))(*write_bit_buffer)
        read_length = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            read_buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            read_buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_WriteRead_FastEx(fd, is_in_dr_or_ir, is_dr, write_bit_length, write_buffer, 
                                                    ctypes.byref(read_length), read_buffer)
        
        if result:
            return bytes(read_buffer[:read_length.value])
        else:
            return None
    
    def jtag_switch_tap_state(self, tap_state=0):
        return self.dll.CH347Jtag_SwitchTapState(tap_state)
    
    def jtag_byte_write_dr(self, fd, write_length=0, write_buffer=None):
        if write_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_buffer))(*write_buffer)
        return self.dll.CH347Jtag_ByteWriteDR(fd, write_length, buffer)
    
    def jtag_byte_read_dr(self, fd, read_length=0, read_buffer=None):

        read_len = ctypes.c_ulong(read_length)
        
        if read_buffer is None:
            buffer = (ctypes.c_ubyte * read_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_buffer))(*read_buffer)
        
        result = self.dll.CH347Jtag_ByteReadDR(fd, ctypes.byref(read_len), buffer)
        
        if result:
            return  bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_byte_write_ir(self, fd, write_length=0, write_buffer=None):
        if write_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_buffer)).from_buffer_copy(write_buffer)
        return self.dll.CH347Jtag_ByteWriteIR(fd, write_length, buffer)
    
    def jtag_byte_read_ir(self, fd, read_length=0, read_buffer=None):

        read_len = ctypes.c_ulong(read_length)
        
        if read_buffer is None:
            buffer = (ctypes.c_ubyte * read_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_buffer)).from_buffer_copy(read_buffer)
        
        result = self.dll.CH347Jtag_ByteReadIR(fd, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_bit_write_dr(self, fd, write_bit_length=0, write_bit_buffer=None):

        if write_bit_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        return self.dll.CH347Jtag_BitWriteDR(fd, write_bit_length, buffer)
    
    def jtag_bit_write_ir(self, fd, write_bit_length=0, write_bit_buffer=None):

        if write_bit_buffer is None:
            return False
        
        buffer = (ctypes.c_ubyte * len(write_bit_buffer)).from_buffer_copy(write_bit_buffer)
        return self.dll.CH347Jtag_BitWriteIR(fd, write_bit_length, buffer)
    
    def jtag_bit_read_ir(self, fd, read_bit_length=0, read_bit_buffer=None):

        read_len = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_BitReadIR(fd, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
    
    def jtag_bit_read_dr(self, fd, read_bit_length=0, read_bit_buffer=None):
        read_len = ctypes.c_ulong(read_bit_length)
        
        if read_bit_buffer is None:
            buffer = (ctypes.c_ubyte * read_bit_length)()
        else:
            buffer = (ctypes.c_ubyte * len(read_bit_buffer)).from_buffer_copy(read_bit_buffer)
        
        result = self.dll.CH347Jtag_BitReadDR(fd, ctypes.byref(read_len), buffer)
        
        if result:
            return bytes(buffer[:read_len.value])
        else:
            return None
        
# GPIO Part
    def gpio_get(self, fd):
        direction = ctypes.c_ubyte()
        value = ctypes.c_ubyte()
        result = self.dll.CH347GPIO_Get(fd, ctypes.byref(direction), ctypes.byref(value))
        if result:
            return (direction.value, value.value)
        else:
            return None
        
    def gpio_set(self, dev_index=0, direction=0xFF, value=0x00, mask=0xFF):
        result = self.dll.CH347GPIO_Set(dev_index, direction, value, mask)
        return result
    
 #Interrupt Part
 # extern bool CH347GPIO_IRQ_Set(int fd, uint8_t gpioindex, bool enable, uint8_t irqtype, void *isr_handler);
    def set_interrupt_routing(self, fd, gpioindex, enable=True, irq_type=0, callback=None):
        self.interrupt_c_callback = INT_ROUTINE(callback) if callback else None
        result = self.dll.CH347GPIO_IRQ_Set(fd, gpioindex, c_bool(gpioindex), irq_type, self.interrupt_c_callback)
        return result

    def read_interrupt_status(self, fd):
        status = ctypes.c_ubyte()
        result = self.dll.CH347ReadInter(fd, ctypes.byref(status))
        if result:
            return status.value
        else:
            return None
        
    def abort_interrupt(self, fd):
        result = self.dll.CH347AbortInter(fd)
        return result
    
# UART Part
    def uart_open(self, fd):
        result = self.dll.CH347Uart_Open(fd)
        return result
    
    def uart_close(self, fd):
        result = self.dll.CH347Uart_Close(fd)
        return result       
    
    def uart_set_dev_notify(self, fd, device_id=None, callback=None):
        if callback is None:
            return False

        if device_id is None:
            return False            

        device_id_bytes = device_id.encode('utf-8') 
        result = self.dll.CH347Uart_SetDeviceNotify(fd, device_id_bytes, callback)
        return result
    
    def uart_init(self, fd, baud_rate=9600, data_bit=8, parity=0, stop_bits=1, byte_timeout=0):
        result = self.dll.CH347Uart_Init(fd, baud_rate, data_bit, parity, stop_bits, byte_timeout)
        return result
    
    def uart_read(self, fd, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_uint32(length)
        result = self.dll.CH347Uart_Read(fd, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None
    
    def uart_write(self, fd, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_uint32(length)
        result = self.dll.CH347Uart_Write(fd, buffer, ctypes.byref(io_length))
        return result

# I2C part
    def i2c_init(self, fd, mI2cCfg=None):
        if mI2cCfg is None:
            return False
        if mI2cCfg.i2cSetStretch is True:
            self.dll.CH347I2C_SetStretch(fd, mI2cCfg.i2cSetStretch)
        
        if mI2cCfg.i2cSetDelayms > 0:
            self.dll.CH347I2C_SetDelayms(fd, mI2cCfg.i2cSetDelayms)

        if mI2cCfg.i2cDriverMode is True:
            self.dll.CH347I2C_SetDriverMode(fd, mI2cCfg.i2cDriverMode)
        
        result = self.dll.CH347I2C_Set(fd, mI2cCfg.i2cClock)
        return result
    
    def i2c_stream(self, fd, slave_addr, register_addr, write_data, read_length):
        if write_data is not None:
            data = bytes([slave_addr, register_addr]) + write_data
        else:
            data = bytes([slave_addr, register_addr])

        if write_data is None:
            write_length = 0
        else:
            write_length = len(write_data)

        if (write_length == 0):
            read_buffer = (ctypes.c_ubyte * read_length)()
        else:
            read_buffer = None

        result = self.dll.CH347StreamI2C(fd, write_length+2, data, read_length, read_buffer)
        if result:
            if read_length == 0:
                return True
            return read_buffer[:read_length]
        else:
            if read_length == 0:
                return False
            return None
        
    def eeprom_read(self, fd, eeprom_type, start_addr, length):
        read_buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH347ReadEEPROM(fd, eeprom_type, start_addr, length, read_buffer)
        if result:
            return read_buffer[:length]
        else:
            return None
        
    def eeprom_write(self, fd, eeprom_type, start_addr, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH347WriteEEPROM(fd, eeprom_type, start_addr, length, write_buffer)
        return result 