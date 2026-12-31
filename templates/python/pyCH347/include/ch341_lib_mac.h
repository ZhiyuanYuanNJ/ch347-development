//
//  ch341_lib.h
//  ch347_spi_i2c
//
//  Created by WCH on 2024/8/23.
//
//  README:
//  To use this library, you need to first call CH34xInit function.
//  if it has already been called, there is no need to call it again.
//  仅支持CH341芯片
//
// ----------------------using ch341 lib process------------------------------
// 1. CH34xInit: init lib and driver
// 2. CH34xGetDeviceList: get device list
// 3. CH34xOpenDevice: open device
// 4. CH34xSetTimeout: set timeout
// 5. Call the function that user wants(read/write)
// 6. CH34xCloseDevice: close device


#ifndef ch341_lib_h
#define ch341_lib_h

#include "Constant.h"


#ifdef __cplusplus // 确保c++编译器以C方式处理函数
extern "C" {
#endif


#pragma mark - common func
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
 * CH34XOpenDevice - open device
 * @param dev_handle device handle
 * @return succ return 0, else -1.
 */
extern int CH34xOpenDevice(const uint32_t dev_handle);


/**
 * CH34xCloseDevice - close device.
 * @param dev_handle device handle
 */
extern void CH34xCloseDevice(const uint32_t dev_handle);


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
 *  @param id pointer to store id which contains vid and pid
 *  @return succ return true, else false.
 */
extern bool CH34x_GetDeviceID(uint32_t dev_handle,uint32_t *id);


/**
 *  CH34xSetTimeout - set USB data read and write timeout
 * @param dev_handle device handle
 *  @param iWriteTimeout data write timeout in milliseconds, suggested value: 2000
 *  @param iReadTimeout data read timeout in milliseconds, suggested value: 2000
 *  @return succ return true, else false
 */
extern bool CH34xSetTimeout(uint32_t dev_handle, uint32_t iWriteTimeout, uint32_t iReadTimeout);


#pragma mark - gpio
/**
 *  CH34xGetInput - get io status of CH341
 *  @param dev_handle device handle
 *  @param iStatus pointer to io status
 *  Note:
 *  bit7~bit0<==>D7-D0, bit8<==>ERR#, bit9<==>PEMP, bit10<==>INI#
 *  bit11<==>SLCT, bit13<==>WAIT#, bit14<==>DATAS#/READ#,bit15<==>ADDRS#/ADDR/ALE, bit23<==>SDA
 *
 *  @return succ return true, else false
 */
extern bool CH34xGetInput(uint32_t dev_handle, uint32_t  *iStatus);


/**
 *  CH34xSetOutput - set direction and output data of ch341
 * @param dev_handle device handle
 * @param iEnable set direction and data enable
 *               Bit16 High :    effect on Bit15-8 of iSetDataOut
 *               Bit17 High :    effect on Bit15-8 of iSetDirOut
 *               Bit18 High :    effect on Bit7-0 of iSetDataOut
 *               Bit19 High :    effect on Bit7-0 of iSetDirOut
 *               Bit20 High :    effect on Bit23-16 of iSetDataOut
 * @param iSetDirOut set io direction
 *              -- > Bit High : Output
 *              -- > Bit Low : Input
 * @param iSetDataout set io data
 *              Output:
 *              -- > Bit High : High level
 *              -- > Bit Low : Low level
 * Note:
 * Bit7~Bit0<==>D7-D0, Bit8<==>ERR#, Bit9<==>PEMP, Bit10<==>INT#
 * Bit11<==>SLCT, Bit13<==>WAIT#, Bit14<==>DATAS#/READ#, Bit15<==>ADDRS#/ADDR/ALE
 *
 * The pins below can only be used in output mode:
 * Bit16<==>RESET#, Bit17<==>WRITE#, Bit18<==>SCL, Bit29<==>SDA
 *
 *@return succ return true, else false
 */
extern bool CH34xSetOutput(uint32_t dev_handle, uint32_t iEnable, uint32_t iSetDirOut, uint32_t iSetDataout);


/**
 * CH34xSet_D5_D0 - set direction and output data of D5-D0 on CH341
 * @param dev_handle device handle
 * @param iSetDirOut set io direction
 *              -- > Bit High : Output
 *              -- > Bit Low : Input
 * @param iSetDataOut set io data
 *              Output:
 *              -- > Bit High : High level
 *              -- > Bit Low : Low level
 *  @return succ return true, else false
 */
extern bool CH34xSet_D5_D0(uint32_t dev_handle, uint8_t iSetDirOut, uint8_t iSetDataOut);






#pragma mark - EPP
/**
 *  CH34xSetParaMode - set chip parallel work mode
 *  @param dev_handle device handle
 *  @param Mode work mode, 0/1 -> EPP mode, 2 -> MEM mode
 *  @return succ return true, else false.
 */
extern bool CH34xSetParaMode(uint32_t dev_handle, uint8_t Mode);


/**
 *  CH34xInitParallel - initial chip parallel work mode
 *  @param dev_handle device handle
 *  @param mode work mode, 0/1 -> EPP mode, 2 -> MEM mode
 *  @return succ return true, else false.
 *
 */
extern bool CH34xInitParallel(uint32_t dev_handle,uint8_t mode);


/**
 *  CH34xEppRead - read data or addr in parallel EPP mode
 *  @param dev_handle device handle
 *  @param oBuffer pointer to read buffer
 *  @param ioLength read length
 *  @param PipeMode 0->read pipe0 data, 1->read pipe1 addr.
 *  @return succ return actlen, else -1.
 */
extern int CH34xEppRead(uint32_t dev_handle,uint8_t *oBuffer,uint32_t ioLength,uint8_t PipeMode);


/**
 *  Ch34xEppWrite - write data or addr in parallel EPP mode
 *  @param dev_handle device handle
 *  @param iBuffer pointer to write buffer
 *  @param ioLength write length
 *  @param PipeMode 0->write pipe0 data, 1->write pipe1 addr.
 *  @return succ return  kIOReturnSuccess, else error.
 */
extern IOReturn CH34xEppWrite(uint32_t dev_handle,uint8_t *iBuffer, uint32_t ioLength,uint8_t PipeMode);


/**
 *  CH34xEppWriteData - write data in parallel EPP mode
 *  @param dev_handle device handle
 *  @param iBuffer pointer to write buffer
 *  @param ioLength write length
 *  @return succ return 0, else error.
 */
extern int CH34xEppWriteData(uint32_t dev_handle,uint8_t *iBuffer,uint32_t ioLength);


/**
 *  CH34xEppReadData - read data in parallel EPP mode
 *  @param dev_handle device handle
 *  @param oBuffer pointer to read buffer
 *  @param ioLength read length
 *  @return succ return actlen, else -1.
 */
extern int CH34xEppReadData(uint32_t dev_handle,uint8_t *oBuffer,uint32_t ioLength);


/**
 *  CH34xEppWriteAddr - write addr in parallel EPP mode
 *  @param dev_handle device handle
 *  @param iBuffer pointer to write buffer
 *  @param ioLength write length
 *  @return succ return 0, else error.
 */
extern int CH34xEppWriteAddr(uint32_t dev_handle,uint8_t *iBuffer,uint32_t ioLength);


/**
 *  CH34xEppReadAddr - read data in parallel EPP mode
 *  @param dev_handle device handle
 *  @param oBuffer pointer to read buffer
 *  @param ioLength read length
 *  @return succ return actlen, else -1.
 */
extern int CH34xEppReadAddr(uint32_t dev_handle,uint8_t *oBuffer,uint32_t ioLength);


/**
 *  CH34xEppSetAddr - set addr in parallel EPP mode
 *  @param dev_handle device handle
 *  @param iAddr addr data
 *  @return succ return 0, else error.
 */
extern int CH34xEppSetAddr(uint32_t dev_handle,  uint32_t iAddr);

#pragma  mark - MEM
/**
 *  CH34xInitMEM - init chip in parallel MEM mode
 *  @param dev_handle device handle
 *  @return succ reture true, else false
 */
extern bool CH34xInitMEM(uint32_t dev_handle);


/**
 *  CH34xMEMReadData - read data in parallel MEM mode
 *  @param dev_handle device handle
 *  @param oBuffer pointer to read buffer
 *  @param ioLength read length
 *  @param PipeMode 0->read pipe0, 1->read pipe1
 *  @return succ return 0, others if fail
 */
extern int CH34xMEMReadData(uint32_t dev_handle, uint8_t *oBuffer,uint32_t ioLength, uint8_t PipeMode);


/**
 *  CH34xMEMWriteData - write data in parallel MEM mode
 *  @param dev_handle device handle
 *  @param iBuffer pointer to write buffer
 *  @param ioLength write length
 *  @param PipeMode 0->write pipe0, 1->write pipe1
 *  @return succ return 0, others if fail
 */
extern int CH34xMEMWriteData(uint32_t dev_handle, uint8_t *iBuffer,uint32_t ioLength, uint8_t PipeMode);

#pragma mark - SPI/I2C
/**
 *  CH34xSetStream - configure spi/i2c interface in stream mode
 *  @param dev_handle device handle
 *  @param Mode stream mode
 *  ->bit0~1:  set i2c SCL rate
 *              --> 00 : low rate 20khz
 *              --> 01 : standard rate 100khz
 *              --> 10 : fast rate 400khz
 *              --> 11 : high rate 750khz
 *  ->bit2: set spi mode
 *              --> 0 : one in one out(D3: clk, D5: out, D7: in)
 *              --> 1 : two in two out(D3: clk, D4/D5: out, D6/D7: in)
 *  ->bit7: set spi data mode
 *              --> 0 : low bit first
 *              --> 1 : high bit first
 *  other bits must keep 0
 *
 *  @return succ return true, else fail.
 *
 **/
extern bool CH34xSetStream(uint32_t dev_handle, uint8_t Mode);


/**
 *  CH34xSetDelaymS - delay operation
 *  @param dev_handle device handle
 *  @param iDelay delay time in millseconds
 *
 *  @return succ return true, else false
 */
extern bool CH34xSetDelaymS(uint32_t dev_handle, uint32_t iDelay);


/**
 *  CH34xStreamI2C -  write/read i2c in stream mode
 *  @param dev_handle device handle
 *  @param iWriteLength write length
 *  @param iWriteBuffer pointer to write buffer
 *  @param iReadLength read length
 *  @param oReadBuffer pointer to read buffer
 *
 *  @return succ return true, else false.
 */
extern bool CH34xStreamI2C(uint32_t  dev_handle, uint32_t iWriteLength, void *iWriteBuffer, uint32_t iReadLength, void *oReadBuffer);


/**
 *  CH34xReadEEPROM - read data form eeprom
 *  @param dev_handle device handle
 *  @param iEepromID eeprom type
 *  @param iAddr address of eeprom
 *  @param iLength read length
 *  @param oBuffer pointer to read buffer
 *  @return succ return true, else false
 */
extern bool CH34xReadEEPROM(uint32_t dev_handle, EEPROM_TYPE iEepromID, uint32_t iAddr, uint32_t iLength, uint8_t *oBuffer);


/**
 *  CH34xWriteEEPROM - write data to eeprom
 *  @param dev_handle device handle
 *  @param iEepromID eeprom type
 *  @param iAddr address of eeprom
 *  @param iLength write length
 *  @param iBuffer pointer to write buffer
 *  @return succ return true, else false.
 */
extern bool CH34xWriteEEPROM(uint32_t dev_handle, EEPROM_TYPE iEepromID, uint32_t iAddr, uint32_t iLength, uint8_t *iBuffer);


/**
 * CH34xStreamSPI4 - write/read spi in 4-line stream mode
 * @param dev_handle device handle
 * @param iChipSelect cs enable
 * @param iLength the length of data
 * @param ioBuffer one in one out buffer
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH34xStreamSPI4(uint32_t dev_handle, uint32_t iChipSelect, uint32_t iLength, void *ioBuffer);


/**
 * CH34xStreamSPI5 - write/read spi in 5-line stream mode
 * @param dev_handle device handle
 * @param iChipSelect  cs enable, bit7: 0->ignore cs, 1->cs valid, bit[1:0]: 00/01/10 select D0/D1/D2 as active chip select
 * @param iLength the length of data
 * @param ioBuffer first buffer of two in two out buffer, write from DOUT, read from DIN
 * @param ioBuffer2 second buffer of two in two out buffer, write from DOUT2, read from DIN2
 *
 * @return The function return true if successful, false if fail.
 */
extern bool CH34xStreamSPI5(uint32_t dev_handle, uint32_t iChipSelect, uint32_t iLength, void *ioBuffer, void *ioBuffer2);



#ifdef __cplusplus // 确保c++编译器以C方式处理函数
}
#endif

#endif /* ch341_lib_h */
