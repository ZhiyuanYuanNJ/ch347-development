import platform
import os
import ctypes
from ctypes import wintypes
from abc import ABC, abstractmethod

# 芯片类型枚举
class ChipType:
    CH341 = "CH341"
    CH347 = "CH347"

# 抽象基类，定义统一接口
class BaseAPI(ABC):
    # 事件常量
    CH347_DEVICE_ARRIVAL = 3      # 设备插入事件
    CH347_DEVICE_REMOVE_PEND = 1  # 设备即将拔出
    CH347_DEVICE_REMOVE = 0       # 设备拔出事件

    # 回调类型定义
    NOTIFY_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.c_ulong)
    INT_ROUTINE = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_ubyte))

    """
    用于硬件设备打开
    """
    @abstractmethod
    def open_device(self, *args, **kwargs):
        pass

    """
    用于硬件设备关闭
    """
    @abstractmethod
    def close_device(self, *args, **kwargs):
        pass

    """
    设备超时设置
    """
    @abstractmethod
    def set_device_timeout(self, *args, **kwargs):
        pass

    """
    SPI 初始化
    """
    @abstractmethod
    def spi_init(self, *args, **kwargs):
        pass

    """
    SPI 读取数据
    """
    @abstractmethod
    def spi_read(self, *args, **kwargs):
        pass

    """
    SPI 写入数据
    """
    @abstractmethod
    def spi_write(self, *args, **kwargs):
        pass

    """
    SPI 写入并读取数据
    """
    @abstractmethod
    def spi_write_read(self, *args, **kwargs):
        pass

    """
    I2C 初始化
    """
    @abstractmethod
    def i2c_init(self, *args, **kwargs):
        pass

    """
    I2C 数据流传输，可用于读或写及先写后读
    """
    @abstractmethod
    def i2c_stream(self, *args, **kwargs):
        pass

    """
    GPIO 读取状态
    """
    @abstractmethod
    def gpio_get(self, *args, **kwargs):
        pass

    """
    GPIO 设置状态
    """
    @abstractmethod
    def gpio_set(self, *args, **kwargs):
        pass

    """
    JTAG 初始化
    """
    @abstractmethod
    def jtag_init(self, *args, **kwargs):
        pass

    """
    JTAG 更改TMS值，用于JTAG状态机切换
    """
    @abstractmethod
    def jtag_tms_change(self, *args, **kwargs):
        pass

    """
    JTAG 写读数据
    """
    @abstractmethod
    def jtag_io_scan_t(self, *args, **kwargs):
        pass

    """
    JTAG 复位（执行后JTAG状态机将回到test-logic-rest）
    """
    @abstractmethod
    def jtag_reset(self, *args, **kwargs):
        pass
 

# 工厂方法，根据平台和芯片类型返回合适的API实例
def get_api(chip_type: str) -> BaseAPI:
    system = platform.system()
    if system == "Windows":
        if chip_type == ChipType.CH347:
            from .platform.windows.ch347 import WindowsCH347API
            return WindowsCH347API()
        elif chip_type == ChipType.CH341:
            from .platform.windows.ch341 import WindowsCH341API
            return WindowsCH341API()
    elif system == "Linux":
        if chip_type == ChipType.CH347:
            from .platform.linux.ch347 import LinuxCH347API
            return LinuxCH347API()
        elif chip_type == ChipType.CH341:
            from .platform.linux.ch341 import LinuxCH341API
            return LinuxCH341API()
    elif system == "Darwin":
        if chip_type == ChipType.CH347:
            from .platform.macos.ch347 import MacCH347API
            return MacCH347API()
        elif chip_type == ChipType.CH341:
            from .platform.macos.ch341 import MacCH341API
            return MacCH341API()
    else:
        raise NotImplementedError(f"Unsupported platform: {system}")
