from ...ch347 import BaseAPI
import ctypes
from ctypes import wintypes
from ctypes import Structure, c_uint8, c_uint32, c_ubyte
from enum import Enum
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

class MacCH341API(BaseAPI):
    def __init__(self):
        try:
            # 尝试加载库
            self.dll = ctypes.CDLL("libch347.dylib")
        except OSError as e:
            raise RuntimeError(f"无法加载 libch347.dylib: {e}")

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
                ("dev_handle", c_uint32),
                ("locationid", c_uint32),
                ("dev_name", c_ubyte*200),
                ("dev_func", c_uint32),
                ("interface_num", c_uint32),
                ("chip_type", c_uint32),
                ("ch347t_mode_t", c_uint32),
                ("venID", c_uint32),
                ("productID",c_uint32),
            ]
        self.DEV_OBJ = DEV_OBJ

        class DEV_LIST(Structure):
            _pack_ = 1
            _fields_ = [
                ("objs",DEV_OBJ*DEV_MAX_NUM),
                ("dev_num",c_uint8),
            ]
        self.DEV_LIST = DEV_LIST

        self.dll.CH34xInit.restype = wintypes.c_int
        self.dll.CH34xInit.argtypes = [
            NOTIFY_ROUTINE_IN,
            NOTIFY_ROUTINE_OUT,
        ]

        self.dll.CH34xGetDeviceList.restype = wintypes.c_int
        self.dll.CH34xGetDeviceList.argtypes = ctypes.POINTER(DEV_LIST)

        self.dll.CH34xOpenDevice.restype = ctypes.c_int
        self.dll.CH34xOpenDevice.argtypes = [ctypes.c_uint32]

        self.dll.CH34xCloseDevice.restype = None
        self.dll.CH34xCloseDevice.argtypes = [ctypes.c_uint32]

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

        self.dll.CH34xGetInput.restype = ctypes.c_bool
        self.dll.CH34xGetInput.argtypes = [
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32)
        ]

        self.dll.CH34xSetOutput.restype = ctypes.c_bool
        self.dll.CH34xSetOutput.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32
        ]

        self.dll.CH34xSet_D5_D0.restype = ctypes.c_bool
        self.dll.CH34xSet_D5_D0.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint8,
            ctypes.c_uint8
        ]

#EPP PART

        self.dll.CH34xSetParaMode.restype = ctypes.c_bool
        self.dll.CH34xSetParaMode.argtypes = [ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xInitParallel.restype = ctypes.c_bool
        self.dll.CH34xInitParallel.argtypes = [ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xEppRead.restype = ctypes.c_int
        self.dll.CH34xEppRead.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32, ctypes.c_uint8]
        
        self.dll.CH34xEppWrite.restype = ctypes.c_int
        self.dll.CH34xEppWrite.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xEppWriteData.restype = ctypes.c_int
        self.dll.CH34xEppWriteData.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32]

        self.dll.CH34xEppReadData.restype = ctypes.c_int
        self.dll.CH34xEppReadData.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32]

        self.dll.CH34xEppWriteAddr.restype = ctypes.c_int
        self.dll.CH34xEppWriteAddr.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32]

        self.dll.CH34xEppReadAddr.restype = ctypes.c_int
        self.dll.CH34xEppReadAddr.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32]

        self.dll.CH34xEppSetAddr.restype = ctypes.c_int
        self.dll.CH34xEppSetAddr.argtypes = [ctypes.c_uint32, ctypes.c_uint32]

        self.dll.CH34xInitMEM.restype = ctypes.c_bool
        self.dll.CH34xInitMEM.argtypes = [ctypes.c_uint32]

        self.dll.CH34xMEMReadData.restype = ctypes.c_int
        self.dll.CH34xMEMReadData.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xMEMWriteData.restype = ctypes.c_int
        self.dll.CH34xMEMWriteData.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint8), ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xSetStream.restype = ctypes.c_bool
        self.dll.CH34xSetStream.argtypes = [ctypes.c_uint32, ctypes.c_uint8]

        self.dll.CH34xSetDelaymS.restype = ctypes.c_bool
        self.dll.CH34xSetDelaymS.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
        self.dll.CH34xStreamI2C.restype = ctypes.c_bool
        self.dll.CH34xStreamI2C.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_void_p
        ]
        self.dll.CH34xReadEEPROM.restype = ctypes.c_bool
        self.dll.CH34xReadEEPROM.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint8)
        ]

        self.dll.CH34xWriteEEPROM.restype = ctypes.c_bool
        self.dll.CH34xWriteEEPROM.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint8)
        ]

        self.dll.CH34xStreamSPI4.restype = ctypes.c_bool
        self.dll.CH34xStreamSPI4.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_void_p
        ]

        self.dll.CH34xStreamSPI5.restype = ctypes.c_bool
        self.dll.CH34xStreamSPI5.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_void_p,
            ctypes.c_void_p
        ]

    def open_device(self, dev_handle=0):
        return self.dll.CH34xOpenDevice(dev_handle)

    def close_device(self, dev_handle=0):
        return self.dll.CH34xCloseDevice(dev_handle)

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

    def get_input(self, dev_handle=0):
        io_status = ctypes.c_uint32()
        result = self.dll.CH34xGetInput(dev_handle, ctypes.byref(io_status))
        return io_status.value if result else None

    def set_output(self, dev_handle=0, gpio0=0, gpio1=0, gpio2=0):
        return self.dll.CH34xSetOutput(dev_handle, gpio0, gpio1, gpio2)

    def set_d5_d0(self, dev_handle=0, d5=0, d0=0):
        return self.dll.CH34xSet_D5_D0(dev_handle, d5, d0)

#EPP PART
    def set_para_mode(self, dev_handle=0, mode=0):
        return self.dll.CH34xSetParaMode(dev_handle, mode)

    def init_parallel(self, dev_handle=0, mode=0):
        return self.dll.CH34xInitParallel(dev_handle, mode)

    def epp_read(self, dev_handle, length, mode):
        data = ctypes.c_ubyte * length
        result = self.dll.CH34xEppRead(dev_handle, data, length, mode)
        return bytes(data[:result]) if result >= 0 else None

    def epp_write(self, dev_handle, data, mode):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xEppWrite(dev_handle, write_buffer, length, mode)
        return result

    def epp_write_data(self, dev_handle, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xEppWriteData(dev_handle, write_buffer, length)
        return result

    def epp_read_data(self, dev_handle, length):
        data = ctypes.c_ubyte * length
        result = self.dll.CH34xEppReadData(dev_handle, data, length)
        return bytes(data[:result]) if result >= 0 else None

    def epp_write_addr(self, dev_handle, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xEppWriteAddr(dev_handle, write_buffer, length)
        return result
    
    def epp_read_addr(self, dev_handle, length):
        data = ctypes.c_ubyte * length
        result = self.dll.CH34xEppReadAddr(dev_handle, data, length)
        return bytes(data[:result]) if result >= 0 else None
    
    def epp_set_addr(self, dev_handle, addr):
        result = self.dll.CH34xEppSetAddr(dev_handle, addr)
        return result
    
    def init_mem(self, dev_handle=0):
        return self.dll.CH34xInitMEM(dev_handle)
    
    def mem_read_data(self, dev_handle=0, length=0, pipe_mode=0):
        data = ctypes.c_ubyte * length
        result = self.dll.CH34xMEMReadData(dev_handle, data, length, pipe_mode)
        return bytes(data[:result]) if result >= 0 else None

    def mem_write_data(self, dev_handle=0, data: bytes = b"", pipe_mode=0):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xMEMWriteData(dev_handle, write_buffer, length, pipe_mode)
        return result

    def set_stream(self, dev_handle=0, stream_mode=0):
        return self.dll.CH34xSetStream(dev_handle, stream_mode)

    def set_delay_ms(self, dev_handle=0, delay_ms=0):
        return self.dll.CH34xSetDelaymS(dev_handle, delay_ms)
    
    def i2c_stream(self, fd, slave_addr, register_addr, write_data, read_length):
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

        result = self.dll.CH34xStreamI2C(fd, ctypes.c_uint32(write_length+2), data_buffer, ctypes.c_uint32(read_length), read_buffer)        
        if result:          
            if read_length == 0:
                return True
            return bytes(read_buffer[:read_length])
        else:
            return None

    def read_eeprom(self, dev_handle, length):
        data = ctypes.c_ubyte * length
        result = self.dll.CH34xReadEEPROM(dev_handle, data, length)
        return bytes(data[:result]) if result else None
    
    def write_eeprom(self, dev_handle, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xWriteEEPROM(dev_handle, write_buffer, length)
        return result
    
    def spi_write_read(self, dev_handle, chip_select, length, buffer):
        length = len(buffer)
        io_buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        result = self.dll.CH34xStreamSPI4(dev_handle, chip_select, length, io_buffer)
        return bytes(io_buffer[:length]) if result else None
    
    def stream_spi5(self, dev_handle, chip_select, length, buffer):
        io_buffer1 = (ctypes.c_ubyte * length).from_buffer_copy(buffer1)
        io_buffer2 = (ctypes.c_ubyte * length).from_buffer_copy(buffer2)
        result = self.dll.CH34xStreamSPI5(fd, chip_select, length, io_buffer1, io_buffer2)
        if (result):
            return bytes(io_buffer1[:length]) , bytes(io_buffer2[:length])
        else:
            return None

    # another function
    def spi_init(self, *args, **kwargs):
        raise NotImplementedError("ch341:spi_init is not supported on this platform.") 

    def spi_read(self, *args, **kwargs):
        raise NotImplementedError("ch341:spi_read is not supported on this platform.")

    def spi_write(self, *args, **kwargs):
        raise NotImplementedError("ch341:spi_write is not supported on this platform.")

    def i2c_init(self, *args, **kwargs):
        raise NotImplementedError("ch341:i2c_init is not supported on this platform.")

    def gpio_get(self, *args, **kwargs):
        raise NotImplementedError("ch341:gpio_get is not supported on this platform.")

    def gpio_set(self, *args, **kwargs):
        raise NotImplementedError("ch341:gpio_set is not supported on this platform.")

    def jtag_init(self, *args, **kwargs):
        raise NotImplementedError("ch341:jtag_init is not supported on this platform.")
    
    def jtag_tms_change(self, *args, **kwargs):
        raise NotImplementedError("ch341:jtag_tms_change is not supported on this platform.")
    
    def jtag_io_scan_t(self, *args, **kwargs):
        raise NotImplementedError("ch341:jtag_io_scan_t is not supported on this platform.")
    
    def jtag_reset(self, *args, **kwargs):
        raise NotImplementedError("ch341:jtag_reset is not supported on this platform.")
