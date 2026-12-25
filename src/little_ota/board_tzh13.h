#ifndef SRC_INCLUDE_BOARD_TZH13_H_
#define SRC_INCLUDE_BOARD_TZH13_H_

/**********************************************************************
 * Product Information
 */
#define ZCL_BASIC_MFG_NAME  {10,'S','l','a','c','k','y','-','D','I','Y'}
#define ZCL_BASIC_MODEL_ID  {14,'T','S','0','2','0','1','-','z','2','C','-','0','0','0'}


#define VOLTAGE_DETECT_PIN  GPIO_PC5

/**************************** Configure UART ***************************************/
#if UART_PRINTF_MODE
#define DEBUG_INFO_TX_PIN   GPIO_PB1
#define PB1_DATA_OUT        ON
#define DEBUG_BAUDRATE      115200
#endif /* UART_PRINTF_MODE */

/************************* Configure KEY GPIO ***************************************/
#define MAX_BUTTON_NUM      1

#define BUTTON1             GPIO_PB4
#define PB4_FUNC            AS_GPIO
#define PB4_OUTPUT_ENABLE   OFF
#define PB4_INPUT_ENABLE    ON
#define PULL_WAKEUP_SRC_PB4 PM_PIN_PULLUP_1M

enum {
    VK_SW1 = 0x01,
};

#define KB_MAP_NORMAL   {\
        {VK_SW1,}}

#define KB_MAP_NUM          KB_MAP_NORMAL
#define KB_MAP_FN           KB_MAP_NORMAL

#define KB_DRIVE_PINS      {NULL }
#define KB_SCAN_PINS       {BUTTON1}


#endif /* SRC_INCLUDE_BOARD_TZH13_H_ */
