/********************************************************************************************************
 * @file    app_nv_stub.c
 *
 * @brief   Minimal stubs replacing the drv_nv module.
 *
 *          NV is disabled in this build (no sleep, no persistent storage).
 *          Reads report "item not found", writes report success without
 *          touching flash, so the stack (incl. OTA client) keeps working
 *          and simply never resumes an interrupted download.
 *
 * @author  wing
 *
 *******************************************************************************************************/

/**********************************************************************
 * INCLUDES
 */
#include "tl_common.h"

/*********************************************************************
 * GLOBALS
 */
#if FLASH_CAP_SIZE_1M
u32 g_u32MacFlashAddr = FLASH_ADDR_OF_MAC_ADDR_1M;
u32 g_u32CfgFlashAddr = FLASH_ADDR_OF_F_CFG_INFO_1M;
#elif FLASH_CAP_SIZE_2M
u32 g_u32MacFlashAddr = FLASH_ADDR_OF_MAC_ADDR_2M;
u32 g_u32CfgFlashAddr = FLASH_ADDR_OF_F_CFG_INFO_2M;
#elif FLASH_CAP_SIZE_4M
u32 g_u32MacFlashAddr = FLASH_ADDR_OF_MAC_ADDR_4M;
u32 g_u32CfgFlashAddr = FLASH_ADDR_OF_F_CFG_INFO_4M;
#else
u32 g_u32MacFlashAddr = FLASH_ADDR_OF_MAC_ADDR_512K;
u32 g_u32CfgFlashAddr = FLASH_ADDR_OF_F_CFG_INFO_512K;
#endif

/*********************************************************************
 * API stubs
 */
nv_sts_t nv_flashWriteNew(u8 single, u16 id, u8 itemId, u16 len, u8 *buf)
{
    (void)single;
    (void)id;
    (void)itemId;
    (void)len;
    (void)buf;
    return NV_SUCC;
}

nv_sts_t nv_flashReadNew(u8 single, u8 id, u8 itemId, u16 len, u8 *buf)
{
    (void)single;
    (void)id;
    (void)itemId;
    (void)len;
    (void)buf;
    return NV_ITEM_NOT_FOUND;
}

nv_sts_t nv_flashReadByIndex(u8 id, u8 itemId, u8 opSect, u16 opIdx, u16 len, u8 *buf)
{
    (void)id;
    (void)itemId;
    (void)opSect;
    (void)opIdx;
    (void)len;
    (void)buf;
    return NV_ITEM_NOT_FOUND;
}

nv_sts_t nv_flashSingleItemRemove(u8 id, u8 itemId, u16 len)
{
    (void)id;
    (void)itemId;
    (void)len;
    return NV_SUCC;
}

nv_sts_t nv_flashSingleItemSizeGet(u8 id, u8 itemId, u16 *len)
{
    (void)id;
    (void)itemId;
    if (len) {
        *len = 0;
    }
    return NV_ITEM_NOT_FOUND;
}

nv_sts_t nv_itemDeleteByIndex(u8 id, u8 itemId, u8 opSect, u16 opIdx)
{
    (void)id;
    (void)itemId;
    (void)opSect;
    (void)opIdx;
    return NV_SUCC;
}

void nv_itemLengthCheckAdd(u8 itemId, u16 len)
{
    (void)itemId;
    (void)len;
}

nv_sts_t nv_nwkFrameCountSaveToFlash(u32 frameCount)
{
    (void)frameCount;
    return NV_SUCC;
}

nv_sts_t nv_nwkFrameCountFromFlash(u32 *frameCount)
{
    (void)frameCount;
    return NV_ITEM_NOT_FOUND;
}

nv_sts_t nv_resetModule(u8 modules)
{
    (void)modules;
    return NV_SUCC;
}

nv_sts_t nv_resetToFactoryNew(void)
{
    return NV_SUCC;
}

bool nv_facrotyNewRstFlagCheck(void)
{
    return FALSE;
}

void nv_facrotyNewRstFlagSet(void)
{
}

void nv_facrotyNewRstFlagClear(void)
{
}