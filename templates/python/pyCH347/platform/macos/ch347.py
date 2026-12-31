from ...ch347 import BaseAPI
import ctypes
from enum import Enum
from ctypes import wintypes
from ctypes import c_int, c_char_p, c_bool, c_uint8, c_uint16, c_uint32, POINTER, Structure, byref
import platform
import os

ERR_INVAL = -1
ERR_RANGE = -2
ERR_IOCTL = -3

CH347_SPI_MAX_FREQ = 60e6
CH347_SPI_MIN_FREQ = 218750

IRQ_TYPE_NONE          =  0
IRQ_TYPE_EDGE_RISING   =  1
IRQ_TYPE_EDGE_FALLING  =  2

CH347_MAX_NUMBER     =   16
MAX_BUFFER_LENGTH    =   0x1000
DEV_MAX_NUM          =   (CH347_MAX_NUMBER*2)

WCH_VENDOR_ID       =     0x1a86
WCH_PRODUCT_CH341   =     0x5512
WCH_PRODUCT_CH347T_MODE0 =   0x55da
WCH_PRODUCT_CH347T_MODE1 =   0x55db
WCH_PPODUCT_CH347T_MODE2 =   0x55dc
WCH_PRODUCT_CH347T_MODE3 =   0x55dd
WCH_PRODUCT_CH347F       =   0x55de
WCH_PRODUCT_CH339W       =   0x55e7
WCH_PRODUCT_CH346D       =   0x55eb

IRQ_TYPE_EDGE_BOTH = (IRQ_TYPE_EDGE_FALLING | IRQ_TYPE_EDGE_RISING)

NOTIFY_ROUTINE_IN = ctypes.CFUNCTYPE(None, ctypes.c_uint32, ctypes.c_ulong, ctypes.c_ulong)
NOTIFY_ROUTINE_OUT = ctypes.CFUNCTYPE(None, ctypes.c_uint32, ctypes.c_ulong, ctypes.c_ulong)

INT_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.c_uint32, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_uint32)
# macOS平台实现
class MacCH347API(BaseAPI):
    def __init__(self):
        try:
            # 尝试加载库
            self.dll = ctypes.CDLL("CH347_Lib.dylib")
        except OSError as e:
            raise RuntimeError(f"无法加载 CH347_Lib.dylib: {e}")
        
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

        class DEVICE_FUNC(Enum):
            func_HID_uart = 0
            func_HID_spii2c = 1
            func_VD_uart = 2
            func_VD_spii2c =3
        self.DEVICE_FUNC = DEVICE_FUNC

        class CHIP_TYPE(Enum):
            CHIP_CH341 = 0
            CHIP_CH347T = 1
            CHIP_CH347F = 2
            CHIP_CH339W = 3
            CHIP_CH346C = 4
        self.CHIP_TYPE = CHIP_TYPE

        class CH347T_mode_t(Enum):
            mode0_DoubUart = 0
            mode1_vcp = 1
            mode2_hid = 2
            mode3_uart_jtag = 3
        self.CH347T_mode_t = CH347T_mode_t

        class DEV_OBJ(Structure):
            _pack_ = 1
            _fields_ = [
                ("dev_handle", ctypes.c_uint32),
                ("locationid", ctypes.c_uint32),
                ("dev_name", ctypes.c_ubyte*200),
                ("dev_func", c_uint32),
                ("interface_num", ctypes.c_uint32),
                ("chip_type", c_uint32),
                ("ch347t_mode_t",c_uint32),
                ("venID", ctypes.c_uint32),
                ("productID",ctypes.c_uint32),
            ]
        self.DEV_OBJ = DEV_OBJ

        class DEV_LIST(Structure):
            _pack_ = 1
            _fields_ = [
                ("objs",DEV_OBJ*DEV_MAX_NUM),
                ("dev_num",c_uint8),
            ]
        self.DEV_LIST = DEV_LIST

        class mSpiCfgS(Structure):
            _pack_ = 1
            _fields_ = [
                ("iMode", ctypes.c_uint8),
                ("iClock", ctypes.c_uint8),
                ("iByteOrder", ctypes.c_uint8),
                ("iSpiWriteReadInterval", ctypes.c_uint16),
                ("iSpiOutDefaultData", ctypes.c_uint8),
                ("iChipSelect", ctypes.c_uint32),
                ("CS1Polarity", ctypes.c_uint8),
                ("CS2Polarity", ctypes.c_uint8),
                ("iIsAutoDeativeCS", ctypes.c_uint16),
                ("iActiveDelay", ctypes.c_uint16),
                ("iDelayDeactive", ctypes.c_uint32),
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

        class mDeviceInforS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("locationID", ctypes.c_uint32),
                ("FuncType", ctypes.c_ubyte),
                ("DeviceID", ctypes.c_char * 64),
                ("ChipMode", ctypes.c_ubyte),
                ("BulkOutEndpMaxSize", ctypes.c_ushort),
                ("BulkInEndpMaxSize", ctypes.c_ushort),
                ("UsbSpeedType", ctypes.c_ubyte),
                ("CH347IfNum", ctypes.c_ubyte),
                ("ProductString", ctypes.c_char * 64),
                ("ManufacturerString", ctypes.c_char * 64),
                ("WriteTimeout", ctypes.c_ulong),
                ("ReadTimeout", ctypes.c_ulong),
                ("FirewareVer", ctypes.c_ubyte),
                ("CmdDataMaxSize",ctypes.c_uint32),
                ("dllUserSpiCfg", mSpiCfgS),
                ("dllHwCfg",StreamHwCfgS),
                ("CMDPKT_DATA_MAX_BITS",ctypes.c_int),
                ("MaxBitsPerBulk",ctypes.c_int),
                ("MaxBytesPerBulk",ctypes.c_int),
            ]
        self.mDeviceInforS = mDeviceInforS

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

        class mI2CCfgS(ctypes.Structure):
            _pack_ = 1
            _fields_ = [
                ("i2cClock", ctypes.c_ubyte),      # 0=100KHz, 1=400KHz, 2=1MHz
                ("i2cSetStretch ", ctypes.c_bool), # 0=禁用时钟延展, 1=开启时钟延展
                ("i2cSetDelayms", ctypes.c_ulong), # 下一次流传输前进行 x 毫秒延时
                ("i2cDriverMode", ctypes.c_bool),  # 0=标准模式, 1=驱动模式
            ]
        self.mI2CCfgS = mI2CCfgS

        self.plugInCallback = None
        self.plugOutCallback = None
        self.interrupt_c_callback = None

        self.dll.CH34xInit.restype = ctypes.c_int
        self.dll.CH34xInit.argtypes = [
            NOTIFY_ROUTINE_IN,
            NOTIFY_ROUTINE_OUT,
        ]

        self.dll.CH34xGetDeviceList.restype = ctypes.c_int
        self.dll.CH34xGetDeviceList.argtypes = [ctypes.POINTER(DEV_LIST)]

        self.dll.CH347GetLibInfo.restype = ctypes.c_char_p
        self.dll.CH347GetLibInfo.argtypes = []

        self.dll.CH347OpenDevice.restype = ctypes.c_int
        self.dll.CH347OpenDevice.argtypes = [ctypes.c_uint32]

        self.dll.CH347CloseDevice.restype = None
        self.dll.CH347CloseDevice.argtypes = [ctypes.c_uint32]

        self.dll.CH34x_GetDriverVersion.restype = ctypes.c_bool
        self.dll.CH34x_GetDriverVersion.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_ubyte)
        ]

        self.dll.CH34x_GetChipVersion.restype = ctypes.c_bool
        self.dll.CH34x_GetChipVersion.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_ubyte)
        ]

        self.dll.CH34x_GetChipType.restype = ctypes.c_bool
        self.dll.CH34x_GetChipType.argtypes = [ctypes.c_uint32]


        self.dll.CH34x_GetDeviceID.restype = ctypes.c_bool
        self.dll.CH34x_GetDeviceID.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32)
        ]

        self.dll.CH34xSetTimeout.restype = ctypes.c_bool
        self.dll.CH34xSetTimeout.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]

        self.dll.CH347_OE_Enable.restype = ctypes.c_bool
        self.dll.CH347_OE_Enable.argtypes = [ctypes.c_uint32]

        self.dll.CH347SPI_GetHwStreamCfg = ctypes.c_bool
        self.dll.CH347SPI_GetHwStreamCfg = [
            ctypes.c_uint32,
            ctypes.POINTER(StreamHwCfgS)
        ]
        self.dll.CH347SPI_SetFrequency = ctypes.c_bool
        self.dll.CH347SPI_SetFrequency = [
            ctypes.c_uint32,
            ctypes.c_uint32
        ]

        self.dll.CH347SPI_SetAutoCS.argtypes = [ctypes.c_uint32, ctypes.c_bool]
        self.dll.CH347SPI_SetAutoCS.restype = ctypes.c_bool

        self.dll.CH347SPI_SetDataBits.argtypes = [ctypes.c_uint32, ctypes.c_uint8]
        self.dll.CH347SPI_SetDataBits.restype = ctypes.c_bool

        self.dll.CH347SPI_Init.restype = ctypes.c_bool
        self.dll.CH347SPI_Init.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(mSpiCfgS)
        ]

        self.dll.CH347SPI_GetCfg.restype = ctypes.c_uint32
        self.dll.CH347SPI_GetCfg.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(mSpiCfgS)
        ]

        self.dll.CH347SPI_ChangeCS.argtypes = [ctypes.c_uint32, ctypes.c_uint8]
        self.dll.CH347SPI_ChangeCS.restype = ctypes.c_bool

        self.dll.CH347SPI_SetChipSelect.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_uint16,      # iEnableSelect
            ctypes.c_uint16,      # iChipSelect
            ctypes.c_int,         # iIsAutoDeativeCS
            ctypes.c_int,         # iActiveDelay
            ctypes.c_int          # iDelayDeactive
        ]
        self.dll.CH347SPI_SetChipSelect.restype = ctypes.c_bool

        self.dll.CH347SPI_Write.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_bool,        # ignoreCS
            ctypes.c_int,         # iChipSelect
            ctypes.c_int,         # iLength
            ctypes.c_int,         # iWriteStep
            ctypes.c_void_p         # ioBuffer (void*)
        ]
        self.dll.CH347SPI_Write.restype = ctypes.c_bool

        self.dll.CH347SPI_Read.argtypes = [
            ctypes.c_uint32,         
            ctypes.c_bool,        
            ctypes.c_int,              
            ctypes.c_int,               
            ctypes.POINTER(ctypes.c_uint32), 
            ctypes.c_void_p              
        ]
        self.dll.CH347SPI_Read.restype = ctypes.c_bool

        self.dll.CH347SPI_WriteRead.argtypes = [
            ctypes.c_uint32,  
            ctypes.c_bool,     
            ctypes.c_int,    
            ctypes.c_int,     
            ctypes.c_void_p      
        ]
        self.dll.CH347SPI_WriteRead.restype = ctypes.c_bool
        
        self.dll.CH347GPIO_Get.argtypes = [
            ctypes.c_uint32,         
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.POINTER(ctypes.c_uint8) 
        ]
        self.dll.CH347GPIO_Get.restype = ctypes.c_bool

        self.dll.CH347GPIO_Set.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_uint8,       # iEnable
            ctypes.c_uint8,       # iSetDirOut
            ctypes.c_uint8        # iSetDataOut
        ]
        self.dll.CH347GPIO_Set.restype = ctypes.c_bool

        self.dll.CH347I2C_Set.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_int          # iMode
        ]
        self.dll.CH347I2C_Set.restype = ctypes.c_bool

        self.dll.CH347I2C_SetStretch.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_bool         # enable
        ]
        self.dll.CH347I2C_SetStretch.restype = ctypes.c_bool

        self.dll.CH347I2C_SetDriveMode.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_uint8        # mode
        ]
        self.dll.CH347I2C_SetDriveMode.restype = ctypes.c_bool

        self.dll.CH347I2C_SetDelaymS.argtypes = [
            ctypes.c_uint32,     
            ctypes.c_int         
        ]
        self.dll.CH347I2C_SetDelaymS.restype = ctypes.c_bool

        self.dll.CH347I2C_SetAckClk_DelayuS.argtypes = [
            ctypes.c_uint32,     
            ctypes.c_int       
        ]
        self.dll.CH347I2C_SetAckClk_DelayuS.restype = ctypes.c_bool

        self.dll.CH347StreamI2C.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_int,         # iWriteLength
            ctypes.c_void_p,        # void* iWriteBuffer
            ctypes.c_int,         # iReadLength
            ctypes.c_void_p         # void* oReadBuffer
        ]
        self.dll.CH347StreamI2C.restype = ctypes.c_bool

        self.dll.CH347StreamI2C_RetAck.argtypes = [
            ctypes.c_uint32,      # dev_handle
            ctypes.c_int,         # iWriteLength
            ctypes.c_void_p,        # void* iWriteBuffer
            ctypes.c_int,         # iReadLength
            ctypes.c_void_p,        # void* oReadBuffer
            ctypes.POINTER(ctypes.c_int)  # int* retAck (返回 ACK/NACK 状态)
        ]
        self.dll.CH347StreamI2C_RetAck.restype = ctypes.c_bool

        self.dll.CH347ReadEEPROM.argtypes = [
            ctypes.c_uint32,
            ctypes.c_ulong,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.POINTER(c_uint8)
        ]
        self.dll.CH347ReadEEPROM.restype = ctypes.c_bool

        self.dll.CH347WriteEEPROM.argtypes = [
            ctypes.c_uint32,
            ctypes.c_ulong,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.POINTER(c_uint8)
        ]
        self.dll.CH347WriteEEPROM.restype = ctypes.c_bool

        self.dll.CH347Uart_Open.argtypes = [ctypes.c_uint32]
        self.dll.CH347Uart_Open.restype = c_int

        self.dll.CH347Uart_Close.argtypes = [ctypes.c_uint32]
        self.dll.CH347Uart_Close.restype = None

        self.dll.CH347Uart_GetCfg.argtypes = [
            ctypes.c_uint32,               
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint8), 
            ctypes.POINTER(ctypes.c_uint8), 
            ctypes.POINTER(ctypes.c_uint8),   
            ctypes.POINTER(ctypes.c_uint8) 
        ]
        self.dll.CH347Uart_GetCfg.restype = ctypes.c_bool

        self.dll.CH347Uart_Init.argtypes = [
            ctypes.c_uint32,    
            ctypes.c_int,      
            ctypes.c_uint8,   
            ctypes.c_uint8,  
            ctypes.c_uint8,     
            ctypes.c_uint8   
        ]
        self.dll.CH347Uart_Init.restype = ctypes.c_bool

        self.dll.CH347Uart_Read.argtypes = [
            ctypes.c_uint32,             
            ctypes.c_void_p,                
            ctypes.POINTER(ctypes.c_uint32)
        ]
        self.dll.CH347Uart_Read.restype = ctypes.c_bool

        self.dll.CH347Uart_Write.argtypes = [
            ctypes.c_uint32,             
            ctypes.c_void_p,          
            ctypes.POINTER(ctypes.c_uint32) 
        ]
        self.dll.CH347Uart_Write.restype = ctypes.c_bool

    def ch34x_init(self, callback_in=None, callback_out=None):
        self.plugInCallback = NOTIFY_ROUTINE_IN(callback_in) if callback_in else None
        self.plugOutCallback = NOTIFY_ROUTINE_OUT(callback_out) if callback_out else None
        return self.dll.CH34xInit(self.plugInCallback, self.plugOutCallback)

    def get_device_list(self):
        dev_list = self.DEV_LIST()
        result = self.dll.CH34xGetDeviceList(ctypes.byref(dev_list))
        if result == 0:
            return dev_list
        else:
            return None

    def open_device(self, dev_handle=0):
        return self.dll.CH347OpenDevice(dev_handle)

    def close_device(self, dev_handle=0):
        return self.dll.CH347CloseDevice(dev_handle)
    
    def get_driver_version(self, dev_handle=0):
        version = ctypes.c_ubyte()
        result = self.dll.CH34x_GetDriverVersion(dev_handle, ctypes.byref(version))
        return str(version.value) if result else None

    def get_chip_version(self, dev_handle=0):
        version = ctypes.c_ubyte()
        result = self.dll.CH34x_GetChipVersion(dev_handle, ctypes.byref(version))
        return str(version.value) if result else None

    def get_chip_type(self, dev_handle=0):
        chip_type = ctypes.c_ulong()
        result = self.dll.CH34x_GetChipType(dev_handle, ctypes.byref(chip_type))
        return str(chip_type.value) if result else None

    def get_device_id(self, dev_handle=0):
        device_id = c_uint32
        result = self.dll.CH34X_GetDeviceID(dev_handle, ctypes.byref(device_id))
        return device_id.value if result else None
    
    def set_device_timeout(self, dev_handle=0, write_timeout=500, read_timeout=500):
        return self.dll.CH34xSetTimeout(dev_handle, write_timeout, read_timeout)

    def oe_enable(self, dev_handle=0):
        result = self.dll.CH347_OE_Enable(dev_handle)
        return bool(result)
# spi part

    def spi_get_hw_stream_cfg(self, dev_handle=0):
        cfg = self.StreamHwCfgS
        result = self.dll.CH347SPI_GetHwStreamCfg(dev_handle, ctypes.byref(cfg))
        return cfg if result else None

    def spi_set_frequency(self, dev_handle, freq):
        return bool(self.dll.CH347SPI_SetFrequency(dev_handle, c_uint32(freq)))

    def spi_set_auto_cs(self, dev_handle, enable):
        return bool(self.dll.CH347SPI_SetAutoCS(dev_handle, c_bool(enable)))

    def spi_set_data_bits(self, dev_handle, bits):
        return bool(self.dll.CH347SPI_SetDataBits(dev_handle, c_uint8(bits)))

    def spi_init(self, dev_handle, config):
        return bool(self.dll.CH347SPI_Init(dev_handle, ctypes.byref(config)))

    def spi_get_cfg(self, dev_handle):
        cfg = self.mSpiCfgS
        result = self.dll.CH347SPI_GetCfg(dev_handle, ctypes.byref(cfg))
        return cfg if result else None

    def spi_change_cs(self, dev_handle, cs):
        return bool(self.dll.CH347SPI_ChangeCS(dev_handle, c_uint8(cs)))

    def spi_write(self, dev_handle, ignoreCS, chip_select, o_length, o_step_size, write_buffer):
        if isinstance(write_buffer, list):
            data = bytes(write_buffer)
        elif isinstance(write_buffer, (bytes, bytearray)):
            data = bytes(write_buffer)
        else:
            raise TypeError("write_buffer must be list, bytes, or bytearray")
        o_length = min(o_length, len(data))
        c_buffer = (c_uint8 * len(data))(*data)
        result = self.dll.CH347SPI_Write(
            dev_handle,
            c_bool(ignoreCS),
            chip_select,
            o_length,
            o_step_size,
            c_buffer
        )
        return bool(result)

    def spi_read(self, dev_handle, ignoreCS, chip_select, o_length, i_length, buffer):
        io_length = max(i_length, o_length)
        read_buffer = (ctypes.c_ubyte * io_length)()
        for i in range(o_length):
            read_buffer[i] = buffer[i]

        result = self.dll.CH347SPI_Read(dev_handle, c_bool(ignoreCS), chip_select, o_length, ctypes.byref(ctypes.c_uint32(i_length)), read_buffer)
        if result:	
            return bytes(read_buffer[:i_length])
        else:
            return None

    def spi_write_read(self, dev_handle, ignoreCS, chip_select, length, buffer):
        rw_buffer = (ctypes.c_ubyte * length)(*buffer)
        result = self.dll.CH347SPI_WriteRead(dev_handle, c_bool(ignoreCS), chip_select, length, rw_buffer)
        if result:
            return bytes(rw_buffer)
        else:
            return None

# GPIO Part
    def gpio_get(self, dev_handle):
        direction = ctypes.c_ubyte()
        value = ctypes.c_ubyte()
        result = self.dll.CH347GPIO_Get(dev_handle, ctypes.byref(direction), ctypes.byref(value))
        if result:
            return (direction.value, value.value)
        else:
            return None
        
    def gpio_set(self, dev_index=0, direction=0xFF, value=0x00, mask=0xFF):
        result = self.dll.CH347GPIO_Set(dev_index, direction, value, mask)
        return result
    
    def set_interrupt_routing(self, dev_handle, gpioindex, enable=True, irq_type=0, callback=None):
        self.interrupt_c_callback = INT_ROUTINE(callback) if callback else None
        result = self.dll.CH347GPIO_IRQ_Set(dev_handle, gpioindex, c_bool(gpioindex), irq_type, self.interrupt_c_callback)
        return result

# I2C Part

    def i2c_init(self, dev_handle, mI2cCfg=None):
        if mI2cCfg is None:
            return False
        if mI2cCfg.i2cSetStretch is True:
            self.dll.CH347I2C_SetStretch(dev_handle, mI2cCfg.i2cSetStretch)
        
        if mI2cCfg.i2cSetDelayms > 0:
            self.dll.CH347I2C_SetDelayms(dev_handle, mI2cCfg.i2cSetDelayms)

        if mI2cCfg.i2cDriverMode is True:
            self.dll.CH347I2C_SetDriverMode(dev_handle, mI2cCfg.i2cDriverMode)
        
        result = self.dll.CH347I2C_Set(dev_handle, mI2cCfg.i2cClock)
        return result

    def i2c_stream(self, dev_handle, slave_addr, register_addr, write_data, read_length):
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

        result = self.dll.CH347StreamI2C(dev_handle, write_length+2, data, read_length, read_buffer)
        if result == 0:
            if read_length == 0:
                return True
            return read_buffer[:read_length]
        else:
            if read_length == 0:
                return False
            return None
        
    def eeprom_read(self, dev_handle, eeprom_type, start_addr, length):
        read_buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH347ReadEEPROM(dev_handle, eeprom_type, start_addr, length, read_buffer)
        if result == 0:
            return read_buffer[:length]
        else:
            return None
        
    def eeprom_write(self, dev_handle, eeprom_type, start_addr, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH347WriteEEPROM(dev_handle, eeprom_type, start_addr, length, write_buffer)
        return result
# Uart part
    def uart_open(self, dev_handle):
        result = self.dll.CH347Uart_Open(dev_handle)
        return result
    
    def uart_close(self, dev_handle):
        result = self.dll.CH347Uart_Close(dev_handle)
        return result
    
    def uart_init(self, dev_handle, baud_rate=9600, data_bit=8, parity=0, stop_bits=1, byte_timeout=0):
        result = self.dll.CH347Uart_Init(dev_handle, baud_rate, data_bit, parity, stop_bits, byte_timeout)
        return result
    
    def uart_read(self, dev_handle, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_uint32(length)
        result = self.dll.CH347Uart_Read(dev_handle, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None
    
    def uart_write(self, dev_handle, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_uint32(length)
        result = self.dll.CH347Uart_Write(dev_handle, buffer, ctypes.byref(io_length))
        return result

# another function 

    def jtag_init(self, *args, **kwargs):
        raise NotImplementedError("ch347:jtag_init is not supported on this platform.")

    def jtag_tms_change(self, *args, **kwargs):
        raise NotImplementedError("ch347:jtag_tms_change is not supported on this platform.")

    def jtag_io_scan_t(self, *args, **kwargs):
        raise NotImplementedError("ch347:jtag_io_scan_t is not supported on this platform.")
    
    def jtag_reset(self, *args, **kwargs):
        raise NotImplementedError("ch347:jtag_reset is not supported on this platform.")