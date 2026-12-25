/********************************************************************************************************
 * @file    app_reporting_stub.c
 *
 * @brief   Minimal stubs replacing the removed zcl_reporting module.
 *
 *          These functions are referenced by zcl.c only. Reporting is not
 *          supported in this build, so every lookup fails (returns NULL) and
 *          configuration updates are discarded.
 *
 * @author  wing
 *
 *******************************************************************************************************/

/**********************************************************************
 * INCLUDES
 */
#include "zcl_include.h"

/*********************************************************************
 * @fn      zcl_reportCfgInfoEntryFind
 *
 * @brief   Stub. Reporting table is disabled, entry never found.
 *
 * @param   endpoint
 * @param   clusterId
 * @param   attrID
 *
 * @return  NULL
 */
_CODE_ZCL_ reportCfgInfo_t *zcl_reportCfgInfoEntryFind(u8 endpoint, u16 clusterId, u16 attrID)
{
    return NULL;
}

/*********************************************************************
 * @fn      zcl_reportCfgInfoEntryFreeGet
 *
 * @brief   Stub. Reporting table is disabled, no free entry available.
 *
 * @param   None
 *
 * @return  NULL
 */
_CODE_ZCL_ reportCfgInfo_t *zcl_reportCfgInfoEntryFreeGet(void)
{
    return NULL;
}

/*********************************************************************
 * @fn      zcl_reportCfgInfoEntryRst
 *
 * @brief   Stub. Nothing to reset.
 *
 * @param   pEntry
 *
 * @return  None
 */
_CODE_ZCL_ void zcl_reportCfgInfoEntryRst(reportCfgInfo_t *pEntry)
{
}

/*********************************************************************
 * @fn      zcl_reportCfgInfoEntryUpdate
 *
 * @brief   Stub. Reporting configuration is discarded.
 *
 * @param   pEntry
 * @param   endPoint
 * @param   profileId
 * @param   clusterId
 * @param   pCfgReportRec
 *
 * @return  None
 */
_CODE_ZCL_ void zcl_reportCfgInfoEntryUpdate(reportCfgInfo_t *pEntry, u8 endPoint, u16 profileId, u16 clusterId, zclCfgReportRec_t *pCfgReportRec)
{
}