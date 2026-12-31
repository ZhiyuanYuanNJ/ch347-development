//
//  ch347_lib.h
//  ch347_spi_i2c
//
//  Created by WCH on 2024/9/06.
//
//  用于支持CH347F，CH347T，CH339等芯片
//  提供demo示例程序›
//
//
// ----------------------using ch347 lib process------------------------------
// 1. CH34xInit: init lib and driver
// 2. CH34xGetDeviceList: get device list
// 3. CH347OpenDevice: open device
// 4. CH347SetTimeout: set timeout
// 5. Call the function that user wants(read/write)
// 6. CH347CloseDevice: close device

#ifndef ch347_lib_h
#define ch347_lib_h

#include "Constant.h"

/* 错误码 */
#define ERR_INVAL    -1
#define ERR_RANGE    -2
#define ERR_IOCTL    -3

/* spi频率 */
#define CH347_SPI_MAX_FREQ 60e6
#define CH347_SPI_MIN_FREQ 218750

/* 电平变化信号 */
#define IRQ_TYPE_NONE         0
#define IRQ_TYPE_EDGE_RISING  1     // 上升沿
#define IRQ_TYPE_EDGE_FALLING 2     // 下降沿
#define IRQ_TYPE_EDGE_BOTH    (IRQ_TYPE_EDGE_FALLING | IRQ_TYPE_EDGE_RISING) // 双边沿

/* 控制接结构体对齐编译指令，设置1字节对齐，即每个成员紧密排列，没有任何填充字节。*/
#pragma pack(1)

// chip func type
#ifndef ENUM_FUNCTYPE
typedef enum {
    TYPE_TTY = 0,   // uart device
    TYPE_HID,       // HID device
    TYPE_VCP,       // vendor device
} FUNCTYPE;
#define ENUM_FUNCTYPE
#endif

/* SPI setting structure */
typedef struct _SPI_CONFIG {
    uint8_t iMode;                  /* 0-3: SPI Mode0/1/2/3 */
    uint8_t iClock;                 /* 0: 60MHz, 1: 30MHz, 2: 15MHz, 3: 7.5MHz, 4: 3.75MHz, 5:1.875MHz, 6: 937.5KHz，7: 468.75KHz */
    uint8_t iByteOrder;             /* 0: LSB, 1: MSB */
    uint16_t iSpiWriteReadInterval; /* SPI read and write data command interval, unit: us */
    uint8_t iSpiOutDefaultData;     /* SPI output data by default while read */
    uint32_t iChipSelect;           /* SPI chip select, BIT7：CS1 control, BIT15：CS2 control */
    uint8_t CS1Polarity;            /* BIT0：CS1 polar control, 0：low active, 1：high active */
    uint8_t CS2Polarity;            /* BIT0：CS2 polar control, 0：low active, 1：high active */
    uint16_t iIsAutoDeativeCS;      /* automatically undo the CS after operation completed */
    uint16_t iActiveDelay;          /* delay time of read and write operation after setting CS, unit: us */
    uint32_t iDelayDeactive;        /* delay time of read and write operation after canceling CS, unit: us */
} mSpiCfgS, *mPSpiCfgS;


/* SPI Init structure definition */
typedef struct _SPI_InitTypeDef {
    uint16_t SPI_Direction;         /* Specifies the SPI unidirectional or bidirectional data mode. This parameter can be a value of @ref SPI_data_direction */
    uint16_t SPI_Mode;              /* Specifies the SPI operating mode.
                                       This parameter can be a value of @ref SPI_mode */
    uint16_t SPI_DataSize;          /* Specifies the SPI data size.
                                       This parameter can be a value of @ref SPI_data_size */
    uint16_t SPI_CPOL;              /* Specifies the serial clock steady state.
                                       This parameter can be a value of @ref SPI_Clock_Polarity */
    uint16_t SPI_CPHA;              /* Specifies the clock active edge for the bit capture. This parameter can be a value of @ref SPI_Clock_Phase */
    uint16_t SPI_NSS;               /* Specifies whether the NSS signal is managed by
                                       hardware (NSS pin) or by software using the SSI bit.
                                       This parameter can be a value of @ref SPI_Slave_Select_management */
    uint16_t SPI_BaudRatePrescaler; /* Specifies the Baud Rate prescaler value which will be used to configure the transmit and receive SCK clock. This parameter can be a value of @ref SPI_BaudRate_Prescaler. @note The communication clock is derived from the master clock. The slave clock does not need to be set. */
    uint16_t SPI_FirstBit;          /* Specifies whether data transfers start from MSB or LSB bit. This parameter can be a value of @ref SPI_MSB_LSB_transmission */
    uint16_t SPI_CRCPolynomial;     /* Specifies the polynomial used for the CRC calculation. */
} SPI_InitTypeDef;


typedef struct _StreamUSBCFG {
    SPI_InitTypeDef SPIInitCfg;
    uint16_t SpiWriteReadInterval; /* SPI read and write interval, unit: us */
    uint8_t SpiOutDefaultData;     /* SPI output data by default while read */
    uint8_t OtherCfg;               /* misc option
                                        BIT7: CS1 polar control, 0：low active, 1：high active
                                        BIT6：CS2 polar control, 0：low active, 1：high active
                                        BIT5：I2C clock stretch control, 0：disable 1: enable
                                        BIT4：generates NACK or not when read the last byte for I2C operation
                                        BIT3-0：reserved
                                   */
    uint8_t Reserved[4];           /* reserved */
} StreamHwCfgS, *PStreamHwCfgS;


typedef struct _DEV_INFOR {
    uint32_t locationID;            /* device file descriptor */
    FUNCTYPE FuncType;              /* 0: TTY uart device(/dev/tty*), 1: HID device(/dev/hidraw*), 2: Vendor device(/dev/ch34xpis*) */
    char DeviceID[64];              /* USB\VID_xxxx&PID_xxxx */
    uint8_t ChipMode;               /* work mode
                                     0: Mode0(UART0/UART1)
                                     1: Mode1(UART1+SPI+I2C)
                                     2: Mode2(HID UART1+SPI+I2C)
                                     3: Mode3(UART1+JTAG+I2C)
                                     */
    uint16_t BulkOutEndpMaxSize;    /* bulk out endpoint sise */
    uint16_t BulkInEndpMaxSize;     /* bulk in endpoint size */
    uint8_t UsbSpeedType;           /* USB speed, 0: FS, 1:HS, 2:SS */
    uint8_t CH347IfNum;             /* USB interface: 0:UART, 1:SPI/I2C/JTAG/GPIO */
    char ProductString[64];         /* USB product string */
    char ManufacturerString[64];    /* USB manufacturer string */
    uint32_t WriteTimeout;          /* USB write timeout */
    uint32_t ReadTimeout;           /* USB read timeout */
    uint8_t FirewareVer;            /* firmware version */
    uint32_t CmdDataMaxSize;        /* command max data size */
    mSpiCfgS dllUserSpiCfg;         /* spi config */
    StreamHwCfgS dllHwCfg;
    
    int CMDPKT_DATA_MAX_BITS;       /* command max data bits size*/
    int MaxBitsPerBulk;
    int MaxBytesPerBulk;
    
} mDeviceInforS, *mPDeviceInforS;


/* 恢复默认对齐 */
#pragma pack()

#ifdef __cplusplus
extern "C" {
#endif


/* function */
#pragma mark- common function

/**
 *  CH34xInit - use to init driver, just need to call once. if it has already been called, there is no need to call it again.
 *  @param  plugInCallback usb device plugin callback,  or NULL.
 *  @param  plugOutCallback usb device remove callback, or NULL.
 *  @return succ return 0, else -1. if it has already been called, return 1.
 */
extern int CH34xInit(devicePlugIOCallback_t plugInCallback,devicePlugIOCallback_t plugOutCallback);


/**
 * CH34xGetDeviceList - get all device in system. After calling this function, the information of all devices is stored in the list, and then
 *        the list is traversed to find the device you want to operate.
 * @param list device list
 * @return succ return 0, else -1.
 */
extern int CH34xGetDeviceList(DEV_LIST *list);


/**
 *  CH347GetLibInfo - get ch347 library information
 */
extern const char *CH347GetLibInfo(void);


/**
 *  CH347OpenDevice - open device
 *  @param dev_handle dev_handle by CH34xUSBGetDeviceList
 *  @return succ return 0, else negative.
 */
extern int CH347OpenDevice(uint32_t dev_handle);


/**
 *  CH347CloseDevice - close device
 *  @param dev_handle device handle
 */
extern void CH347CloseDevice(uint32_t dev_handle);


/**
 *  CH34x_GetDriverVersion - get vendor driver version
 * @param dev_handle device handle
 *  @param Drv_version pointer to version string
 *  @return succ return true, else false.
 */
extern bool CH34x_GetDriverVersion(uint32_t dev_handle, unsigned char *Drv_version);


/**
 *  CH34x_GetChipVersion - get chip version
 *  @param dev_handle device handle
 *  @param version pointer to version
 *  @return succ return true, else false.
 */
extern bool CH34x_GetChipVersion(uint32_t dev_handle,unsigned char *version);


/**
 *  CH34x_GetChipType - get chip type
 * @param dev_handle device handle
 *  @param chiptype chip type
 *  @return succ return true, else false.
 */
extern bool CH34x_GetChipType(uint32_t dev_handle, CHIP_TYPE *chiptype);


/**
 *  CH34x_GetDeviceID - get device vid and pid
 * @param dev_handle device handle
 *  @param id pointer to store id which contains vid and pid, low 16 bit is VID, high 16 bit is PID.
 *  @return succ return true, else false.
 */
extern bool CH34x_GetDeviceID(uint32_t dev_handle,uint32_t *id);


/**
 *  CH34xSetTimeout - set USB data read and write timeout
 *  @param dev_handle device handle
 *  @param iWriteTimeout data write timeout in milliseconds, suggested value: 2000
 *  @param iReadTimeout data read timeout in milliseconds, suggested value: 2000
 *  @return succ return true, else false
 */
extern bool CH34xSetTimeout(uint32_t dev_handle, uint32_t iWriteTimeout, uint32_t iReadTimeout);


/**
 *  CH347_OE_Enable -ch347f chip OE switch
 * @param dev_handle device handle
 *  @return succ return true, else false.
 */
extern bool CH347_OE_Enable(uint32_t dev_handle);


#pragma mark - spi
/**
 *  CH347SPI_GetHwStreamCfg - get spi setting from hardware
 * @param dev_handle device handle
 *  @param  streamCfg pointer to spi stream configuration
 *  @return succ return true, else false
 */
extern bool CH347SPI_GetHwStreamCfg(uint32_t dev_handle, StreamHwCfgS *streamCfg);


/**
 * CH347SPI_SetFrequency - SPI frequency setting
 * @param dev_handle device handle
 * @param iSpiSpeedHz SPI frequency value, 60e6/30e6/15e6/75e5/375e4/1875e3/9375e2/46875e1
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_SetFrequency(uint32_t dev_handle, uint32_t iSpiSpeedHz);


/**
 * CH347SPI_SetAutoCS - SPI auto chipselect setting for CH347SPI_WriteRead
 * @param dev_handle device handle
 * @param disable SPI auto chipselect setting switch, true on disable CS automatic control
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_SetAutoCS(uint32_t dev_handle, bool disable);


/**
 * CH347SPI_SetDataBits - SPI data bits setting
 * @param dev_handle device handle
 * @param iDataBits 0: 8bit, 1: 16bit
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_SetDataBits(uint32_t dev_handle, uint8_t iDataBits);


/**
 * CH347SPI_Init - SPI interface initialization
 * @param dev_handle device handle
 * @param SpiCfg pointer to SPI configuration, SPI frequency could be set by SpiCfg->iClock or CH347SPI_SetFrequency API,
 *          the latter is preferred
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_Init(uint32_t dev_handle, mSpiCfgS *SpiCfg);


/**
 * CH347SPI_GetCfg - get SPI configuration
 * @param dev_handle device handle
 * @param SpiCfg pointer to SPI configuration
 *
 * @return  The function return true if successful, false if fail.
 */
extern bool CH347SPI_GetCfg(uint32_t dev_handle, mSpiCfgS *SpiCfg);


/**
 * CH347SPI_ChangeCS - SPI CS setting, must call CH347SPI_Init first
 * @param dev_handle device handle
 * @param iStatus 1: set CS, 0: cancle CS
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_ChangeCS(uint32_t dev_handle, uint8_t iStatus);


/**
 * CH347SPI_SetChipSelect - SPI chip selection initialization
 * @param dev_handle device handle
 * @param iEnableSelect low 8 bits: CS1, high 8 bits: CS2, byte value -> 1: set CS, 0: ignore CS setting
 * @param iChipSelect low 8 bits: CS1, high 8 bits: CS2, CS output, byte value -> 1: set CS, 0: ignore CS setting
 * @param iIsAutoDeativeCS low 16 bits: CS1, high 16 bits: CS2, automatically undo the CS after operation completed
 * @param iActiveDelay low 16 bits: CS1, high 16 bits: CS2, delay time of read and write operation after setting CS, unit: us
 * @param iDelayDeactive low 16 bits: CS1, high 16 bits: CS2,, delay time of read and write operation after canceling CS, unit: us
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347SPI_SetChipSelect(uint32_t dev_handle, uint16_t iEnableSelect, uint16_t iChipSelect, int iIsAutoDeativeCS,
                            int iActiveDelay, int iDelayDeactive);


/**
 *  CH347SPI_Write write spi data
 *  @param dev_handle device handle
 *  @param ignoreCS ignore SPI chip select while true, else auto set CS;
 *  @param iChipSelect spi chip select, ignore while bit7 is 0, valid while bit7 is 1; value is 0x80.
 *  @param iLength length to write
 *  @param iWriteStep per write length
 *  @param ioBuffer pointer to write buffer
 *  @return succ return true, else false.
 */
extern bool CH347SPI_Write(uint32_t dev_handle, bool ignoreCS, int iChipSelect, int iLength, int iWriteStep, void*ioBuffer);


/**
 *  CH7SPI_Read - read spi data
 *  @param dev_handle device handle
 *  @param ignoreCS ignore spi chip select while true, else auto set CS
 *  @param iChipSelect spi chip select, ignore while bit7 is 0, valid while bit7 is 1.
 *  @param  oLength length to write
 *  @param iLength pointer to read length
 *  @param  ioBuffer pointer to buffer, store data to be written from MOSI, and return data to be read from MISO.
 *
 *@return succ return true, else false.
 */
extern bool CH347SPI_Read(uint32_t dev_handle, bool ignoreCS, int iChipSelect, int oLength, uint32_t *iLength, void * ioBuffer);


/**
 *  CH347SPI_WriteRead - write then read spi data
 *  @param dev_handle device handle
 *  @param ignoreCS ignore spi chip select while true, else auto set CS
 *  @param iChipSelect spi chip selec, ignore while bit7 is 0, valid while bit7 is 1
 *  @param iLength data length to xfer
 *  @param ioBuffer pointer to buffer, store data to be written from MOSI, and return data to be rad from MISO.
 *  @return succ return true, else false
 */
extern bool CH347SPI_WriteRead(uint32_t dev_handle,bool ignoreCS, int iChipSelect, int iLength, void* ioBuffer);


#pragma mark - gpio

/**
 *  CH347GPIO_Get - get gpio status
 *  @param dev_handle device handle
 *  @param iDir gpio direction bits, bits0-7 on gpio0-7 1 on output, 0 on input
 *  @param iData gpio level bits, bits0-7 on gpio0-7 , 1 on high , 0 on low
 *  @return succ return true, else false
 */
extern bool CH347GPIO_Get(uint32_t dev_handle, uint8_t *iDir, uint8_t *iData);


/**
 *  CH347GPIO_Set - gpio setting
 *  @param dev_handle device handle
 *  @param iEnable gpio function enable bits, bits0-7 on gpio0-7, 1 on enable
 *  @param iSetDirOut gpio direction bits, bits0-7 on gpio0-7, 1 on output, 0 on input
 *  @param iSetDataOut gpio output bits, bits0-7 on gpio0-7, if gpio direction is output, 1 on high, 0 on low.
 *  @return succ return true, else false
 */
extern bool CH347GPIO_Set(uint32_t dev_handle, uint8_t iEnable, uint8_t iSetDirOut, uint8_t iSetDataOut);


/**
 *  CH347GPIO_IRQ_Set - gpio irq function setting.
 *  @param dev_handle device handle
 *  @param gpioindex gpio index number, 0 and 2-7 valid
 *  @param enable 0 :disable 1: enable
 *  @param irqtype IRQ_TYPE_EDGE_FALLING, IRQ_TYPE_EDGE_RISING, IRQ_TYPE_EDGE_BOTH
 *  @param  isr_handler handler to call when interrupt occurs, if isr disable, the routine will be ignored.
 *  @return succ return true, else false
 */
extern bool CH347GPIO_IRQ_Set(uint32_t dev_handle, uint8_t gpioindex, bool enable, uint8_t irqtype, interruptInCallBack_t isr_handler);

#pragma mark - i2c
/**
 * CH347I2C_Set - configure i2c interface in stream mode
 * @param dev_handle device handle
 * @param iMode stream mode
 * ->bit0~2: set I2C SCL rate
 *                --> 000 : low rate 20KHz,
 *                --> 001 : standard rate 100KHz,
 *                --> 010 : fast rate 400KHz,
 *                --> 011 : high rate 750KHz,
 *                --> 100 : rate 50KHz,
 *                --> 101 : standard rate 200KHz,
 *                --> 110 : fast rate 1MHz,
 * other bits must keep 0
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347I2C_Set(uint32_t dev_handle, int iMode);


/**
 *  CH347I2C_SetStretch - i2c clock stretch function control
 *  @param dev_handle device handle
 *  @param enable i2c clock stretch enable, 1: enable, 0: disable
 *
 *  @return succ return true, else false
 */
extern bool CH347I2C_SetStretch(uint32_t dev_handle, bool enable);


/**
 * CH347I2C_SetDriveMode - I2C signal drive mode control
 * @param dev_handle device handle
 * @param mode  0: open-drain, 1: push-pull
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347I2C_SetDriveMode(uint32_t dev_handle, uint8_t mode);


/**
 *  CH347I2C_SetDelaymS - delay operation
 *  @param dev_handle device handle
 *  @param iDelay delay time in millseconds, 0-500 valid
 *  @return succ return true, false if fail
 */
extern bool CH347I2C_SetDelaymS(uint32_t dev_handle, int iDelay);


/**
 *  CH347I2C_SetAckClk_DelayuS - setting delay time between the 8th and 9th i2c clock
 *  @param dev_handle device handle
 *  @param iDelay delay time in microseconds, max: 0x3ff
 *
 *  @return succ return true, else false
 */
extern bool CH347I2C_SetAckClk_DelayuS(uint32_t dev_handle, int iDelay);


/**
 *  CH347StreamI2C - write/read i2c in stream mode
 *  @param dev_handle device handle
 *  @param iWriteLength         write length
 *  @param iWriteBuffer         pointer to write buffer. The first byte is usually the i2c device address and read/write direction bits.
 *                         If the address length exceeds 7, this byte can still be written, and so on
 *  @param iReadLength           read length
 *  @param oReadBuffer           pointer to read buffer
 *
 *  @return succ return true, else false
 */
extern bool CH347StreamI2C(uint32_t dev_handle, int iWriteLength, void*iWriteBuffer, int iReadLength, void*oReadBuffer);


/**
 *  CH347StreamI2C_RetAck - write/read i2c in stream mode, and return the number of  ACKs generated by read and write operations.
 *  @param dev_handle device handle
 *  @param iWriteLength        write length
 *  @param iWriteBuffer         point to write buffer. The first byte is usually the i2c device address and read/write direction bits.
 *                     If the address length exceeds 7, this byte can still be written, and so on
 *  @param iReadLength       read length
 *  @param oReadBuffer       pointer to read buffer
 *  @param retAck                 pointer  to available ack count
 *
 *  @return succ return true, else false
 */
extern bool CH347StreamI2C_RetAck(uint32_t dev_handle, int iWriteLength, void *iWriteBuffer, int iReadLength, void *oReadBuffer,int *retAck);


/**
 * CH347ReadEEPROM - read data from eeprom
 * @param dev_handle device handle
 * @param iEepromID eeprom type
 * @param iAddr address of eeprom
 * @param iLength read length
 * @param iBuffer pointer to read buffer
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347ReadEEPROM(uint32_t dev_handle, EEPROM_TYPE iEepromID, int iAddr, int iLength, uint8_t *iBuffer);


/**
 * CH347WriteEEPROM - write data to eeprom
 * @param dev_handle device handle
 * @param iEepromID eeprom type
 * @param iAddr address of eeprom
 * @param iLength write length
 * @param iBuffer pointer to write buffer
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347WriteEEPROM(uint32_t dev_handle, EEPROM_TYPE iEepromID, int iAddr, int iLength, uint8_t *iBuffer);


#pragma mark- UART
/**
 * CH347Uart_Open - open device, only CH347T HID mode can use.
 * @param dev_handle device handle
 * @return succ return 0, else negative.
 */
extern int CH347Uart_Open(uint32_t dev_handle);


/**
 * CH347Uart_Close - close device. only CH347T HID mode can use.
 * @param dev_handle device handle
 */
extern void CH347Uart_Close(uint32_t dev_handle);


/**
 * CH347Uart_GetCfg - read uart setting
 * @param dev_handle device handle
 * @param BaudRate pointer to uart baudrate
 * @param ByteSize pointer to data bits
 *                  --> 0 : 5 bits
 *                  --> 1 : 6 bits
 *                  --> 2 : 7 bits
 *                  --> 3 : 8 bits
 *                  --> 4 : 16 bits
 * @param Parity  pointer parity
 *                  --> 0 : none
 *                  --> 1 : odd
 *                  --> 2 : even
 *                  --> 3 : mark
 *                  --> 4 : space
 * @param StopBits  pointer to stop bits
 *                  --> 0 : 1 bit
 *                  --> 1 : 1.5 bits
 *                  --> 2 : 2 bits
 * @param ByteTimeout pointer to receive timeout value, unit: 100us
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347Uart_GetCfg(uint32_t dev_handle, uint32_t *BaudRate, uint8_t *ByteSize, uint8_t *Parity, uint8_t *StopBits,
                      uint8_t *ByteTimeout);


/**
 * CH347Uart_Init - uart setting
 * @param dev_handle device handle
 * @param BaudRate  uart baudrate
 * @param ByteSize  data bits setting
 *                  --> 5: 5 bits
 *                  --> 6 : 6 bits
 *                  --> 7 : 7 bits
 *                  --> 8 : 8 bits
 *                  --> 16 : 16 bits
 * @param Parity parity setting
 *                  --> 0 : none
 *                  --> 1 : odd
 *                  --> 2 : even
 *                  --> 3 : mark
 *                  --> 4 : space
 * @param StopBits  stop bits setting
 *                  --> 0 : 1 bit
 *                  --> 1 : 1.5 bits
 *                  --> 2 : 2 bits
 * @param ByteTimeout receive timeout value, unit: 100us
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347Uart_Init(uint32_t dev_handle, int BaudRate, uint8_t ByteSize, uint8_t Parity, uint8_t StopBits, uint8_t ByteTimeout);


/**
 * CH347Uart_Read - read for uart operation
 * @param dev_handle device handle
 * @param oBuffer pointer to read buffer
 * @param ioLength pointer to read length
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347Uart_Read(uint32_t dev_handle, void *oBuffer, uint32_t *ioLength);


/**
 * CH347Uart_Write - write data for uart operation
 * @param dev_handle device handle
 * @param iBuffer pointer to write buffer
 * @param ioLength pointer to write length, and return actual write length
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH347Uart_Write(uint32_t dev_handle, void *iBuffer, uint32_t *ioLength);



#ifdef __cplusplus
}
#endif

#endif /* ch347_lib_h */
