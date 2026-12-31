//   
//   Constant.h
//   CH347Lib
//   
//   Created  by WCH on 2024/12/9 
//   Copyright (C) 2024 Nanjing Qinheng Microelectronics Co., Ltd.
//   Author: lcl@wch.cn
   

#ifndef Constant_h
#define Constant_h

#include <IOKit/hid/IOHIDLib.h>

#define CH347_MAX_NUMBER        16     // ch347t
#define MAX_BUFFER_LENGTH       0x1000
#define DEV_MAX_NUM             (CH347_MAX_NUMBER*2)

/* vendor and product id */
#define WCH_VENDOR_ID            0x1a86
#define WCH_PRODUCT_CH341        0x5512
#define WCH_PRODUCT_CH347T_MODE0 0x55da     /* double uart */
#define WCH_PRODUCT_CH347T_MODE1 0x55db     /* vcp spi+i2c+uart interface:2 */
#define WCH_PPODUCT_CH347T_MODE2 0x55dc     /* hid uart + i2c + spi */
#define WCH_PRODUCT_CH347T_MODE3 0x55dd     /* jtag+uart interface:2 */
#define WCH_PRODUCT_CH347F       0x55de     /* interface: 4 */
#define WCH_PRODUCT_CH339W       0x55e7     /* interface: 2 */
#define WCH_PRODUCT_CH346D       0x55eb     /* interface: 2*/

/* CH347T HID mode interface number */
#define CH347T_HID_INTERFACE_UART   0
#define CH347T_HID_INTERFACE_SPII2C 1

/* eeprom type */
#ifndef ENUM_EEPROM_TYPE
typedef enum _EEPROM_TYPE {
    ID_24C01 = 0,
    ID_24C02,
    ID_24C04,
    ID_24C08,
    ID_24C16,
    ID_24C32,
    ID_24C64,
    ID_24C128,
    ID_24C256,
    ID_24C512,
    ID_24C1024,
    ID_24C2048,
    ID_24C4096
} EEPROM_TYPE;
#define ENUM_EEPROM_TYPE
#endif


/**
 *    device function
 *    CH347T mode2: interface 0 is uart, interface 1 is spi_i2c.
 */
#ifndef ENUM_DEVICE_FUNC
typedef enum _DEVICE_FUNC {
    func_HID_uart = 0,      // hid uart
    func_HID_spii2c = 1,    // hid spi i2c
    func_VD_uart,           // vendor driver
    func_VD_spii2c,         // vendor driver
}DEVICE_FUNC;
#define ENUM_DEVICE_FUNC
#endif

/* chip type */
#ifndef ENUM_CHIP_TYPE
typedef enum _CHIP_TYPE{
    CHIP_CH341 = 0,
    CHIP_CH347T = 1,
    CHIP_CH347F = 2,
    CHIP_CH339W = 3,
    CHIP_CH346C = 4,
}CHIP_TYPE;
#define ENUM_CHIP_TYPE
#endif

/* CH347T four mode */
#ifndef ENUM_CH347T_MODE
typedef enum _CH347T_MODE{
    mode0_DoubUart = 0,
    mode1_vcp,
    mode2_hid,
    mode3_uart_jtag,
}CH347T_mode_t;
#define ENUM_CH347T_MODE
#endif


/*
 * device object
 */
typedef struct DEV_OBJ {
    uint32_t dev_handle;    /* device handle */
    
    uint32_t locationid;
    char dev_name[200];
    DEVICE_FUNC dev_func;
    uint32_t interface_num;
    
    CHIP_TYPE chip_type;
    CH347T_mode_t ch347t_mode;
    
    uint32_t venID;         /* vendor id */
    uint32_t productID;     /* product id */
}DEV_OBJ;

/* device list */
typedef struct DEV_LIST {
    DEV_OBJ objs[DEV_MAX_NUM];
    uint8_t dev_num;        /* device number */
}DEV_LIST;



/**
 *  devicePlugIOCallback_t - PlugInOut callback
 *  @param locationID - locationID.
 *  @param chip_type chip type
 *  @param ch347t_mode CH347T device has four mode.
 */
typedef void(*devicePlugIOCallback_t)(uint32_t locationID,CHIP_TYPE chip_type,CH347T_mode_t ch347t_mode);


/**
 *  The interrupt input event callback function, GPIOS, requires the user to pass in a function pointer.
 *  @param locationID - locationID.
 *  @param data data，data[3] -> gpio0 ，data[4] -> gpio1，and so on。
 *  @param dataLen  data length.
 */
typedef void(*interruptInCallBack_t)(uint32_t locationID,unsigned char* data, uint32_t dataLen);



#endif /* Constant_h */
