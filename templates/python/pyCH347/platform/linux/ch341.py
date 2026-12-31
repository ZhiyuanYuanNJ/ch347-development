from ...ch347 import BaseAPI
import ctypes
from enum import Enum
from ctypes import c_int, c_char_p, c_bool, c_uint8, c_uint16, c_uint32, POINTER, Structure, byref
import os


class LinuxCH341API(BaseAPI):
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

        self.dll.CH34xOpenDevice.argtypes = [c_char_p]
        self.dll.CH34xOpenDevice.restype = c_int

        self.dll.CH34xCloseDevice.argtypes = [c_int]
        self.dll.CH34xCloseDevice.restype = c_bool

        self.dll.CH34x_GetDriverVersion.argtypes = [c_int, c_char_p]
        self.dll.CH34x_GetDriverVersion.restype = c_bool

        self.dll.CH34x_GetChipType.argtypes = [c_int, ctypes.POINTER(ctypes.c_ulong)]
        self.dll.CH34x_GetChipType.restype = c_bool

        self.dll.CH34X_GetDeviceID.argtypes = [c_int, ctypes.POINTER(ctypes.c_ulong)]
        self.dll.CH34X_GetDeviceID.restype = c_bool

        self.dll.CH34xSetParaMode.argtypes = [c_int, c_uint8]
        self.dll.CH34xSetParaMode.restype = c_bool

        self.dll.CH34xInitParallel.argtypes = [c_int, c_uint8]
        self.dll.CH34xInitParallel.restype = c_bool

        self.dll.CH34xEppRead.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32, c_uint8]
        self.dll.CH34xEppRead.restype = c_int

        self.dll.CH34xEppWrite.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32, c_uint8]
        self.dll.CH34xEppWrite.restype = c_int
    
        self.dll.CH34xEppWriteData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32]
        self.dll.CH34xEppWriteData.restype = c_int
        
        self.dll.CH34xEppReadData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32]
        self.dll.CH34xEppReadData.restype = c_int
        
        self.dll.CH34xEppWriteAddr.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32]
        self.dll.CH34xEppWriteAddr.restype = c_int
        
        self.dll.CH34xEppReadAddr.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32]
        self.dll.CH34xEppReadAddr.restype = c_int
        
        self.dll.CH34xEppSetAddr.argtypes = [c_int, c_uint32]
        self.dll.CH34xEppSetAddr.restype = c_int
        
        self.dll.CH34xSetTimeout.argtypes = [c_int, c_uint32, c_uint32]
        self.dll.CH34xSetTimeout.restype = c_bool
        
        self.dll.CH34xInitMEM.argtypes = [c_int]
        self.dll.CH34xInitMEM.restype = c_bool
        
        self.dll.CH34xMEMReadData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32, c_uint8]
        self.dll.CH34xMEMReadData.restype = c_int
        
        self.dll.CH34xMEMWriteData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), c_uint32, c_uint32]
        self.dll.CH34xMEMWriteData.restype = c_int

        self.dll.CH34xSetStream.argtypes = [c_int, c_uint8]
        self.dll.CH34xSetStream.restype = c_bool

        self.dll.CH34xSetDelaymS.argtypes = [c_int, c_uint32]
        self.dll.CH34xSetDelaymS.restype = c_bool

        self.dll.CH34xReadData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(ctypes.c_uint32)]
        self.dll.CH34xReadData.restype = c_bool

        self.dll.CH34xWriteData.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(ctypes.c_uint32)]
        self.dll.CH34xWriteData.restype = c_bool

        self.dll.CH34xGetInput.argtypes = [c_int, ctypes.POINTER(ctypes.c_uint32)]
        self.dll.CH34xGetInput.restype = c_bool

        self.dll.CH34xSetOutput.argtypes = [c_int, c_uint32, c_uint32, c_uint32]
        self.dll.CH34xSetOutput.restype = c_bool

        self.dll.CH34xSet_D5_D0.argtypes = [c_int, c_uint8, c_uint8]
        self.dll.CH34xSet_D5_D0.restype = c_bool

        self.dll.CH34xStreamI2C.argtypes = [c_int, c_uint32, ctypes.POINTER(ctypes.c_uint8), c_uint32, ctypes.POINTER(ctypes.c_uint8)]
        self.dll.CH34xStreamI2C.restype = c_bool

        self.dll.CH34xReadEEPROM.argtypes = [c_int, c_uint32, c_uint32, c_uint32, ctypes.POINTER(ctypes.c_uint8)]
        self.dll.CH34xReadEEPROM.restype = c_bool
        
        self.dll.CH34xWriteEEPROM.argtypes = [c_int, c_uint32, c_uint32, c_uint32, ctypes.POINTER(ctypes.c_uint8)]
        self.dll.CH34xWriteEEPROM.restype = c_bool
        
        self.dll.CH34xStreamSPI4.argtypes = [c_int, c_uint32, c_uint32, ctypes.c_void_p]
        self.dll.CH34xStreamSPI4.restype = c_bool
        
        self.dll.CH34xStreamSPI5.argtypes = [c_int, c_uint32, c_uint32, ctypes.c_void_p, ctypes.c_void_p]
        self.dll.CH34xStreamSPI5.restype = c_bool


    def open_device(self, device_path):
        return self.dll.CH34xOpenDevice(device_path.encode('utf-8'))

    def close_device(self, fd=0):
        return self.dll.CH34xCloseDevice(fd)

    def get_driver_version(self, fd=0):
        version = ctypes.c_ubyte()
        result = self.dll.CH34x_GetDriverVersion(fd, ctypes.byref(version))
        return str(version.value) if result else None

    def get_chip_type(self, fd=0):
        chip_type = ctypes.c_ulong()
        result = self.dll.CH34x_GetChipType(fd, ctypes.byref(chip_type))
        return str(chip_type.value) if result else None

    def get_device_id(self, fd=0):
        device_id = ctypes.c_ulong()
        result = self.dll.CH34X_GetDeviceID(fd, ctypes.byref(device_id))
        return str(device_id.value) if result else None

    def set_para_mode(self, fd=0, para_mode=0):
        return self.dll.CH34xSetParaMode(fd, para_mode)

    def init_parallel(self, fd=0, parallel_mode=0):
        return self.dll.CH34xInitParallel(fd, parallel_mode)

    def epp_read(self, fd=0, length=0, pipe_mode=0):
        buffer = (ctypes.c_ubyte * len(length))()
        result = self.dll.CH34xEppRead(fd, buffer, length, pipe_mode)
        return bytes(buffer[:length]) if result == 0 else None

    def epp_write(self, fd=0, buffer=None, pipe_mode=0):
        if buffer is not None:
            length = len(buffer)
            buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        else:
            return False
        result = self.dll.CH34xEppWrite(fd, buffer, length, pipe_mode)
        return result

    def epp_write_data(self, fd=0, buffer=None):
        if buffer is not None:
            length = len(buffer)
            buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        else:
            return False
        result = self.dll.CH34xEppWriteData(fd, buffer, length)
        return result

    def epp_read_data(self, fd=0, length=0):
        buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH34xEppReadData(fd, buffer, length)
        return bytes(buffer[:length]) if result == 0 else None

    def epp_write_addr(self, fd=0, buffer=None):
        if (buffer is not None):
            length = len(buffer)
        else:
            return False
        buf = ctypes.c_ubyte * length
        result = self.dll.CH34xEppWriteAddr(fd, buf, length)
        return result

    def epp_read_addr(self, fd=0, length=0):
        buffer = ctypes.c_ubyte * length
        result = self.dll.CH34xEppReadAddr(fd, buffer, length)
        return bytes(buffer[:length]) if result == 0 else None

    def epp_set_addr(self, fd=0, addr=0):
        result = self.dll.CH34xEppSetAddr(fd, addr)
        return result

    def set_device_timeout(self, fd=0, write_timeout=1000, read_timeout=1000):
        return self.dll.CH34xSetTimeout(fd, write_timeout, read_timeout)

    def init_mem(self, fd=0):
        return self.dll.CH34xInitMEM(fd)

    def mem_read_data(self, fd=0, length=0, pipe_mode=0):
        buffer = (ctypes.c_uint8 * length)()
        result = self.dll.CH34xMEMReadData(fd, buffer, length, pipe_mode)
        return bytes(buffer[:length]) if result == 0 else None

    def mem_write_data(self, fd=0, buffer=None, length=0, offset=0):
        if buffer is None:
            return False
        buffer = (ctypes.c_uint8 * length).from_buffer_copy(buffer)
        result = self.dll.CH34xMEMWriteData(fd, buffer, length, offset)
        return result

    def set_stream(self, fd=0, stream_mode=0):
        return self.dll.CH34xSetStream(fd, stream_mode)

    def set_delay_ms(self, fd=0, delay_ms=0):
        return self.dll.CH34xSetDelaymS(fd, delay_ms)

    def read_data(self, fd=0, length=0):
        buffer = (ctypes.c_uint8 * length)()
        data_len = ctypes.c_uint32(length)
        result = self.dll.CH34xReadData(fd, buffer, ctypes.byref(data_len))
        return bytes(buffer[:data_len.value]) if result == 0 else None

    def write_data(self, fd=0, buffer=None, length=0):
        if buffer is None:
            return False
        buf = (ctypes.c_uint8 * length).from_buffer_copy(buffer)
        data_len = ctypes.c_uint32(length)
        result = self.dll.CH34xWriteData(fd, buf, ctypes.byref(data_len))
        return result

    def get_input(self, fd=0):
        data_len = ctypes.c_uint32(0)
        result = self.dll.CH34xGetInput(fd, ctypes.byref(data_len))
        return data_len.value if result == 0 else None

    def set_output(self, fd=0, data1=0, data2=0, data3=0):
        result = self.dll.CH34xSetOutput(fd, data1, data2, data3)
        return result

    def set_d5_d0(self, fd=0, d5=0, d0=0):
        result = self.dll.CH34xSet_D5_D0(fd, d5, d0)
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

        if (read_length != 0):
            read_buffer = (ctypes.c_ubyte * read_length)(0)
        else:
            read_buffer = None
        
        # 将 data 转换为 ctypes 数组
        data_buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)

        result = self.dll.CH34xStreamI2C(fd, ctypes.c_uint32(write_length+2), data_buffer, ctypes.c_uint32(read_length), read_buffer)        
        if result:          
            if read_length == 0:
                return True
            return bytes(read_buffer[:read_length])
        else:
            return None

    def eeprom_read(self, fd, eeprom_type, start_addr, length):
        read_buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH34xReadEEPROM(fd, eeprom_type, start_addr, length, read_buffer)
        if result:
            return bytes(read_buffer[:length])
        else:
            return None
        
    def eeprom_write(self, fd, eeprom_type, start_addr, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH34xWriteEEPROM(fd, eeprom_type, start_addr, length, write_buffer)
        return result 

    def spi_write_read(self, fd, chip_select, length, buffer):
        length = len(buffer)
        io_buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        result = self.dll.CH34xStreamSPI4(fd, chip_select, length, io_buffer)
        return bytes(io_buffer[:length]) if result else None

    def stream_spi5(self, fd, chip_select, length, buffer1, buffer2):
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