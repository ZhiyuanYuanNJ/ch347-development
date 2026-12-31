from ...ch347 import BaseAPI
from enum import Enum
import ctypes
from ctypes import wintypes
import platform
import os
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
INT_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_ulong))
NOTIFY_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.c_ulong)
class WindowsCH341API(BaseAPI):
    def __init__(self):
        dll_name = "CH341DLLA64.DLL" if platform.architecture()[0] == "64bit" else "CH341DLL.DLL"
        self.dll = ctypes.WinDLL(dll_name)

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

        self.dll.CH341OpenDevice.restype = wintypes.HANDLE
        self.dll.CH341OpenDevice.argtypes = [ctypes.c_ulong]

        self.dll.CH341CloseDevice.restype = wintypes.BOOL
        self.dll.CH341CloseDevice.argtypes = [ctypes.c_ulong]

        self.dll.CH341GetVersion.restype = ctypes.c_ulong
        self.dll.CH341GetVersion.args = None

        self.dll.CH341GetDrvVersion.restype = ctypes.c_ulong
        self.dll.CH341GetDrvVersion.args = None

        self.dll.CH341ResetDevice.restype = wintypes.BOOL
        self.dll.CH341ResetDevice.args = [ctypes.c_ulong]

        self.dll.CH341GetConfigDescr.restype = wintypes.BOOL
        self.dll.CH341GetConfigDescr.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341GetDeviceDescr.restype = wintypes.BOOL
        self.dll.CH341GetDeviceDescr.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341SetIntRoutine.restype = wintypes.BOOL
        self.dll.CH341SetIntRoutine.args = [ctypes.c_ulong, INT_ROUTINE]

        self.dll.CH341ReadInter.restype = wintypes.BOOL
        self.dll.CH341ReadInter.args = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341AbortInter.restype = wintypes.BOOL
        self.dll.CH341AbortInter.args = [ctypes.c_ulong]

        self.dll.CH341SetParaMode.restype = wintypes.BOOL
        self.dll.CH341SetParaMode.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341InitParallel.restype = wintypes.BOOL
        self.dll.CH341InitParallel.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341ReadData0.restype = wintypes.BOOL
        self.dll.CH341ReadData0.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341ReadData1.restype = wintypes.BOOL
        self.dll.CH341ReadData1.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341AbortRead.restype = wintypes.BOOL
        self.dll.CH341AbortRead.args = [ctypes.c_ulong]

        self.dll.CH341WriteData0.restype = wintypes.BOOL
        self.dll.CH341WriteData0.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341WriteData1.restype = wintypes.BOOL
        self.dll.CH341WriteData1.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341AbortWrite.restype = wintypes.BOOL
        self.dll.CH341AbortWrite.args = [ctypes.c_ulong]

        self.dll.CH341GetStatus.restype = wintypes.BOOL
        self.dll.CH341GetStatus.args = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341ReadI2C.restype = wintypes.BOOL
        self.dll.CH341ReadI2C.args = [ctypes.c_ulong, ctypes.c_ubyte, ctypes.c_ubyte, ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH341WriteI2C.restype = wintypes.BOOL
        self.dll.CH341WriteI2C.args = [ctypes.c_ulong, ctypes.c_ubyte, ctypes.c_ubyte, ctypes.c_ubyte]

        self.dll.CH341EppReadData.restype = wintypes.BOOL
        self.dll.CH341EppReadData.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341EppWriteData.restype = wintypes.BOOL
        self.dll.CH341EppWriteData.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341MemReadAddr0.restype = wintypes.BOOL
        self.dll.CH341MemReadAddr0.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341MemReadAddr1.restype = wintypes.BOOL
        self.dll.CH341MemReadAddr1.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341MemWriteAddr0.restype = wintypes.BOOL
        self.dll.CH341MemWriteAddr0.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341MemWriteAddr1.restype = wintypes.BOOL
        self.dll.CH341MemWriteAddr1.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341SetExclusive.restype = wintypes.BOOL
        self.dll.CH341SetExclusive.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341SetTimeout.restype = wintypes.BOOL
        self.dll.CH341SetTimeout.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341ReadData.restype = wintypes.BOOL
        self.dll.CH341ReadData.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341WriteData.restype = wintypes.BOOL
        self.dll.CH341WriteData.args = [ctypes.c_ulong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
        
        self.dll.CH341GetDeviceName.restype = ctypes.c_void_p
        self.dll.CH341GetDeviceName.args = [ctypes.c_ulong]

        self.dll.CH341GetVerIC.restype = ctypes.c_ulong
        self.dll.CH341GetVerIC.args = [ctypes.c_ulong]

        self.dll.CH341FlushBuffer.restype = wintypes.BOOL
        self.dll.CH341FlushBuffer.args = [ctypes.c_ulong]

        self.dll.CH341WriteRead.restype = wintypes.BOOL
        self.dll.CH341WriteRead.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong), ctypes.c_void_p]

        self.dll.CH341SetStream.restype = wintypes.BOOL
        self.dll.CH341SetStream.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341SetDelaymS.restype = wintypes.BOOL
        self.dll.CH341SetDelaymS.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341StreamI2C.restype = wintypes.BOOL
        self.dll.CH341StreamI2C.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p]

        self.dll.CH341ReadEEPROM.restype = wintypes.BOOL
        self.dll.CH341ReadEEPROM.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH341WriteEEPROM.restype = wintypes.BOOL
        self.dll.CH341WriteEEPROM.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ubyte)]

        self.dll.CH341GetInput.restype = wintypes.BOOL
        self.dll.CH341GetInput.args = [ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong)]

        self.dll.CH341SetOutput.restype = wintypes.BOOL
        self.dll.CH341SetOutput.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341Set_D5_D0.restype = wintypes.BOOL
        self.dll.CH341Set_D5_D0.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341StreamSPI4.restype = wintypes.BOOL
        self.dll.CH341StreamSPI4.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]

        self.dll.CH341BitStreamSPI.restype = wintypes.BOOL
        self.dll.CH341BitStreamSPI.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]

        self.dll.CH341SetBufUpload.restype = wintypes.BOOL
        self.dll.CH341SetBufUpload.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341QueryBufUpload.restype = ctypes.c_long
        self.dll.CH341QueryBufUpload.args = [ctypes.c_ulong]

        self.dll.CH341SetBufDownload.restype = wintypes.BOOL
        self.dll.CH341SetBufDownload.args = [ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341QueryBufDownload.restype = ctypes.c_long
        self.dll.CH341QueryBufDownload.args = [ctypes.c_ulong]

        self.dll.CH341ResetInter.restype = wintypes.BOOL
        self.dll.CH341ResetInter.args = [ctypes.c_ulong]

        self.dll.CH341ResetRead.restype = wintypes.BOOL
        self.dll.CH341ResetRead.args = [ctypes.c_ulong]

        self.dll.CH341ResetWrite.restype = wintypes.BOOL
        self.dll.CH341ResetWrite.args = [ctypes.c_ulong]

        self.dll.CH341SetDeviceNotify.restype = wintypes.BOOL
        self.dll.CH341SetDeviceNotify.args = [ctypes.c_ulong, ctypes.c_void_p, NOTIFY_ROUTINE]

        self.dll.CH341SetupSerial.restype = wintypes.BOOL
        self.dll.CH341SetupSerial.args = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]

        self.dll.CH341OpenDeviceEx.restype = wintypes.HANDLE
        self.dll.CH341OpenDeviceEx.args = [ctypes.c_ulong]

        self.dll.CH341CloseDeviceEx.restype = None
        self.dll.CH341CloseDeviceEx.args = [ctypes.c_ulong]

        self.dll.CH341GetDeviceNameEx.restype = ctypes.POINTER(ctypes.c_char)
        self.dll.CH341GetDeviceNameEx.args = [ctypes.c_ulong]

        self.dll.CH341SetDeviceNotifyEx.restype = wintypes.BOOL
        self.dll.CH341SetDeviceNotifyEx.args = [ctypes.c_ulong, ctypes.c_void_p, NOTIFY_ROUTINE]

    def open_device(self, dev_index=0):
        handle = self.dll.CH341OpenDevice(dev_index)
        if handle == INVALID_HANDLE_VALUE:
            return False
        else:
            return True

    def close_device(self, dev_index=0):
        return self.dll.CH341CloseDevice(dev_index)

# BASIC PART
    def get_version(self):
        result = self.dll.CH341GetVersion()
        return result

    def get_driver_version(self):
        result = self.dll.CH341GetDrvVersion()
        return result

    def reset_device(self):
        result = self.dll.CH341ResetDevice()
        return result

    def get_device_descr(self, dev_index=0):
        buffer_len = ctypes.c_ulong(1024)
        buffer = (ctypes.c_ubyte * buffer_len)()
        result = self.dll.CH341GetDeviceDescr(dev_index, buffer, ctypes.byref(buffer_len))
        if result:
            return bytes(buffer[:buffer_len.value])
        else:
            return False
    
    def set_interrupt_routing(self, dev_index=0, callback=None):
        self.interrupt_c_callback = INT_ROUTINE(callback) if callback else None
        result = self.dll.CH341SetIntRoutine(dev_index, self.interrupt_c_callback)
        return result
    
    def read_interrupt(self, dev_index=0, data=None):
        if data is None:
            data_len = ctypes.c_ulong(0)
        else:
            data_len = ctypes.c_ulong(len(data))
        result = self.dll.CH341ReadInter(dev_index, data, ctypes.byref(data_len))
        return result

    def abort_interrupt(self, dev_index=0):
        result = self.dll.CH341AbortInter(dev_index)
        return result

    def set_para_mode(self, dev_index=0, mode=0):
        result = self.dll.CH341SetParaMode(dev_index, mode)
        return result

    def init_parallel(self, dev_index=0, mode=0):
        result = self.dll.CH341InitParallel(dev_index, mode)
        return result
    
    def read_data0(self, dev_index=0, data=None):
        if data is None:
            data_len = ctypes.c_ulong(0)
        else:
            data_len = ctypes.c_ulong(len(data))
        buffer = (ctypes.c_ubyte * data_len)
        result = self.dll.CH341ReadData0(dev_index, buffer, ctypes.byref(data_len))
        return bytes(buffer[:data_len.value]) if result else None

    def read_data1(self, dev_index=0, data=None):
        if data is None:
            data_len = ctypes.c_ulong(0)
        else:
            data_len = ctypes.c_ulong(len(data))
        buffer = (ctypes.c_ubyte * data_len)
        result = self.dll.CH341ReadData1(dev_index, buffer, ctypes.byref(data_len))
        return bytes(buffer[:data_len.value]) if result else None

    def abort_read(self, dev_index=0):
        result = self.dll.CH341AbortRead(dev_index)
        return result

    def write_data0(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341WriteData0(dev_index, buffer, ctypes.byref(io_length))
        return result

    def write_data1(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341WriteData1(dev_index, buffer, ctypes.byref(io_length))
        return result

    def abort_write(self, dev_index=0):
        result = self.dll.CH341AbortWrite(dev_index)
        return result

    def get_status(self, dev_index=0):
        status = ctypes.c_ulong(0)
        result = self.dll.CH341GetStatus(dev_index, ctypes.byref(status))
        if result:
            return status.value
        else:
            return None

#I2C PART
    def read_i2c(self, dev_index, device, addr):
        byte_value = ctypes.c_ubyte(0)
        result = self.dll.CH341ReadI2C(dev_index, device, addr, ctypes.byref(byte_value))
        if result:
            return byte_value.value
        else:
            return None

    def write_i2c(self, dev_index, device, addr, byte_value):
        result = self.dll.CH341WriteI2C(dev_index, device, addr, byte_value)
        return result

    def epp_read_data(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341EppReadData(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None

    def epp_read_addr(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341EppReadAddr(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None

    def epp_write_data(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341EppWriteData(dev_index, buffer, ctypes.byref(io_length))

    def epp_write_addr(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341EppWriteAddr(dev_index, buffer, ctypes.byref(io_length))

    def epp_set_addr(self, dev_index, addr):
        result = self.dll.CH341EppSetAddr(dev_index, addr)
        return result
        
    def mem_read_addr0(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341MemReadAddr0(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None

    def mem_read_addr1(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341MemReadAddr1(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None
    
    def mem_write_addr0(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341MemWriteAddr0(dev_index, buffer, ctypes.byref(io_length))
        return result
    
    def mem_write_addr1(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341MemWriteAddr1(dev_index, buffer, ctypes.byref(io_length))
        return result
    def set_exclusive(self, dev_index, exclusive):
        result = self.dll.CH341SetExclusive(dev_index, exclusive)
        return result
    
    def set_device_timeout(self, dev_index, write_timeout, read_timeout):
        result = self.dll.CH341SetTimeout(dev_index, write_timeout, read_timeout)
        return result

    def read_data(self, dev_index, length):
        buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341ReadData(dev_index, buffer, ctypes.byref(io_length))
        return bytes(buffer[:io_length.value]) if result else None

    def write_data(self, dev_index, data: bytes):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341WriteData(dev_index, buffer, ctypes.byref(io_length))

    def get_device_name(self, dev_index):
        buffer_len = ctypes.c_ulong(1024)
        buffer = (ctypes.c_ubyte * buffer_len)()
        result = self.dll.CH341GetDeviceName(dev_index, buffer, ctypes.byref(buffer_len))
        if result:
            return bytes(buffer[:buffer_len.value])
        else:
            return False

    def get_version_ic(self, dev_index):
        buffer_len = ctypes.c_ulong(1024)
        buffer = (ctypes.c_ubyte * buffer_len)()
        result = self.dll.CH341GetVersionIC(dev_index, buffer, ctypes.byref(buffer_len))
        if result:
            return bytes(buffer[:buffer_len.value])
        else:
            return False

    def flush_buffer(self, dev_index):
        result = self.dll.CH341FlushBuffer(dev_index)
        return result

    def write_read(self, dev_index, data: bytes, read_step, read_times):
        length = len(data)
        buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        io_buffer = (ctypes.c_ubyte * length)()
        io_length = ctypes.c_ulong(length)
        result = self.dll.CH341WriteRead(dev_index, length, buffer, read_step, read_times, ctypes.byref(io_length), io_buffer)
        return bytes(io_buffer[:io_length.value]) if result else None
    
    def set_stream(self, dev_index, mode):
        result = self.dll.CH341SetStream(dev_index, mode)
        return result
    
    def set_delay_ms(self, dev_index, delay_ms):
        result = self.dll.CH341SetDelayMs(dev_index, delay_ms)
        return result
    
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
        
        # 将 data 转换为 ctypes 数组
        data_buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)

        result = self.dll.CH341StreamI2C(dev_index, ctypes.c_ulong(write_length+2), data_buffer, ctypes.c_ulong(read_length), read_buffer)
        
        if result:          
            if read_length == 0:
                return True
            return bytes(read_buffer[:read_length])
        else:
            return None

    def eeprom_read(self, dev_index, eeprom_type, start_addr, length):
        read_buffer = (ctypes.c_ubyte * length)()
        result = self.dll.CH341ReadEEPROM(dev_index, eeprom_type, start_addr, length, read_buffer)
        if result:
            return bytes(read_buffer[:length])
        else:
            return None

    def eeprom_write(self, dev_index, eeprom_type, start_addr, data: bytes):
        length = len(data)
        write_buffer = (ctypes.c_ubyte * length).from_buffer_copy(data)
        result = self.dll.CH341WriteEEPROM(dev_index, eeprom_type, start_addr, length, write_buffer)
        return result  

    def get_input(self, dev_index):
        status = ctypes.c_ulong(0)
        result = self.dll.CH341GetInput(dev_index, ctypes.byref(status))
        return status.value if result else None

    def set_output(self, dev_index, enable, dirout, dataout):
        result = self.dll.CH341SetOutput(dev_index, enable, dirout, dataout)
        return result

    def set_d5_d0(self, dev_index, dirout, dataout):
        result = self.dll.CH341SetD5D0(dev_index, dirout, dataout)
        return result
    
    def spi_write_read(self, dev_index, chip_select, length, buffer):
        length = len(buffer)
        io_buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        result = self.dll.CH341StreamSPI4(dev_index, chip_select, length, io_buffer)
        return bytes(io_buffer[:length]) if result else None

    def stream_spi5(self, dev_index, chip_select, length, buffer1, buffer2):
        length = len(buffer1)
        io_buffer1 = (ctypes.c_ubyte * length).from_buffer_copy(buffer1)
        io_buffer2 = (ctypes.c_ubyte * length).from_buffer_copy(buffer2)
        result = self.dll.CH341StreamSPI5(dev_index, chip_select, length, io_buffer1, io_buffer2)
        if (result):
            return bytes(io_buffer1[:length]) , bytes(io_buffer2[:length])
        else:
            return None

    def bitstream_spi(self, dev_index, length, buffer):
        length = len(buffer)
        io_buffer = (ctypes.c_ubyte * length).from_buffer_copy(buffer)
        result = self.dll.CH341BitStreamSPI(dev_index, length, io_buffer)
        return bytes(io_buffer[:length]) if result else None

    def set_buf_upload(self, dev_index, enable_or_clear):
        result = self.dll.CH341SetBufUpload(dev_index, enable_or_clear)
        return result

    def query_buf_upload(self, dev_index):
        result = self.dll.CH341QueryBufUpload(dev_index)
        return result
    
    def set_buf_download(self, dev_index, enable_or_clear):
        result = self.dll.CH341SetBufDownload(dev_index, enable_or_clear)
        return result
    
    def query_buf_download(self, dev_index):
        result = self.dll.CH341QueryBufDownload(dev_index)
        return result

    def reset_inter(self, dev_index):
        result = self.dll.CH341ResetInter(dev_index)
        return result
    
    def reset_write(self, dev_index):
        result = self.dll.CH341ResetWrite(dev_index)
        return result

    def set_dev_notify(self, dev_index, device_id, callback=None):
        self.notify_c_callback = DEV_NOTIFY(callback) if callback else None
        result = self.dll.CH341SetDevNotify(dev_index, device_id, self.notify_c_callback)
        return result

    def setup_serial(self, dev_index, parity, baudrate):
        result = self.dll.CH341SetupSerial(dev_index, parity, baudrate)
        return result
    
    def open_device_ex(self, dev_index):
        result =self.dll.CH341OpenDeviceEx(dev_index)
        if result == INVALID_HANDLE_VALUE:
            return False
        else:
            return True

    def close_device_ex(self, dev_index):
        result = self.dll.CH341CloseDeviceEx(dev_index)
        return result
    
    def set_dev_notify_ex(self, dev_index, device_id, callback=None):
        self.notify_c_callback = DEV_NOTIFY_EX(callback) if callback else None
        result = self.dll.CH341SetDevNotifyEx(dev_index, device_id, self.notify_c_callback)
        return result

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
