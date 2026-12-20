#ifndef __WEBREPL_H__
#define __WEBREPL_H__

#include <stdbool.h>
#include <stddef.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#ifdef __cplusplus
extern "C" {
#endif

extern TaskHandle_t webrepl_task_handle;

// Returns true when NVS uiflow.webrepl_en (u8) == 1 and uiflow.server is valid.
// Checked once at boot in MICROPY_ESP_IDF_ENTRY(), so changes require a reboot.
bool webrepl_should_start(void);
void webrepl_task(void *pvParameter);

#ifdef __cplusplus
}
#endif
#endif
