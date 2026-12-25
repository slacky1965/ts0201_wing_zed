#include "tl_common.h"
#include "drivers/drv_adc.h"
#include "adc.h"

bool drv_adc_init(void)
{
	return TRUE;
}

void drv_adc_mode_pin_set(drv_adc_mode_e mode, GPIO_PinTypeDef pin)
{
}

void drv_adc_enable(bool enable)
{
}

void adc_init(void)
{
}

void adc_set_ain_channel_differential_mode(ADC_ChTypeDef ch_n, ADC_InputPchTypeDef InPCH, ADC_InputNchTypeDef InNCH)
{
}

void adc_set_ain_pre_scaler(ADC_PreScalingTypeDef v_scl)
{
}

void adc_set_ref_voltage(ADC_ChTypeDef ch_n, ADC_RefVolTypeDef v_ref)
{
}

void adc_set_resolution(ADC_ChTypeDef ch_n, ADC_ResTypeDef v_res)
{
}

void adc_set_tsample_cycle(ADC_ChTypeDef ch_n, ADC_SampCycTypeDef adcST)
{
}

void adc_set_gpio_calib_vref(unsigned short data)
{
}

void adc_set_gpio_two_point_calib_offset(signed char offset)
{
}

_attribute_ram_code_ unsigned int adc_get_result_with_fluct(unsigned int *v)
{
	if(v){
		*v = 0;
	}
	return 0xffffffff;
}