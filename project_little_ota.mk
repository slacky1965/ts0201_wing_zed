# Add inputs and outputs from these tool invocations to the build variables
OUT_DIR += \
/$(SRC_PATH) \
/$(SRC_PATH)/zigbee/zcl \
/$(SRC_PATH)/zigbee/zdo \
/$(SRC_PATH)/zigbee/bdb
 
OBJS += \
$(OUT_PATH)/$(SRC_PATH)/main.o \
$(OUT_PATH)/$(SRC_PATH)/flash.o \
$(OUT_PATH)/$(SRC_PATH)/app_button.o \
$(OUT_PATH)/$(SRC_PATH)/app_endpoint_cfg.o \
$(OUT_PATH)/$(SRC_PATH)/app_main.o \
$(OUT_PATH)/$(SRC_PATH)/zb_appCb.o \
$(OUT_PATH)/$(SRC_PATH)/zcl_appCb.o \
$(OUT_PATH)/$(SRC_PATH)/app_reporting_stub.o \
$(OUT_PATH)/$(SRC_PATH)/app_nv_stub.o \
$(OUT_PATH)/$(SRC_PATH)/app_adc_stub.o

# Each subdirectory must supply rules for building sources it contributes
$(OUT_PATH)/$(SRC_PATH)/%.o: $(SRC_PATH)/%.c 
	@echo 'Building file: $<'
	@$(CC) $(GCC_FLAGS) $(INCLUDE_PATHS) -c -o"$@" "$<"


