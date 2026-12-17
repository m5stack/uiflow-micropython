// SPDX-FileCopyrightText: 2026 M5Stack Technology CO LTD
// SPDX-License-Identifier: MIT

#pragma once

#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <sys/types.h>

typedef void *i2c_master_bus_handle_t;
typedef int esp_err_t;
enum { ESP_OK, ESP_ERR_NO_MEM, ESP_ERR_NOT_FOUND, ESP_ERR_TIMEOUT };
enum { ESP_VIDEO_INIT_FLAGS_MIPI_CSI = 1, ESP_VIDEO_INIT_FLAGS_ISP = 8 };
#define ESP_VIDEO_MIPI_CSI_DEVICE_NAME "/dev/video0"
#define VIDIOC_S_DQBUF_TIMEOUT 0x713
#define ESP_LOGE(...) ((void)0)
#define pdMS_TO_TICKS(ms) (ms)
#define vTaskDelay(ticks) ((void)(ticks))

typedef struct {
    struct { bool init_sccb; i2c_master_bus_handle_t i2c_handle; int freq; } sccb_config;
    int reset_pin, pwdn_pin;
} esp_video_init_csi_config_t;
typedef struct { const esp_video_init_csi_config_t *csi; } esp_video_init_config_t;

int esp_video_init_with_flags(const esp_video_init_config_t *config, unsigned flags);
int esp_video_deinit_with_flags(unsigned flags);
int64_t esp_timer_get_time(void);
int fixture_open(const char *path, int flags);
int fixture_close(int fd);
void *fixture_map(void *addr, size_t size, int prot, int flags, int fd, off_t offset);
int fixture_unmap(void *addr, size_t size);
int fixture_ioctl(int fd, unsigned long command, void *arg);

enum { MALLOC_CAP_SPIRAM = 1, MALLOC_CAP_8BIT = 2, MALLOC_CAP_CACHE_ALIGNED = 4 };
void *heap_caps_malloc(size_t size, unsigned caps);
typedef void *ppa_client_handle_t;
enum { PPA_OPERATION_SRM = 1, PPA_SRM_COLOR_MODE_RGB565 = 2,
    PPA_SRM_ROTATION_ANGLE_90 = 1, PPA_SRM_ROTATION_ANGLE_270 = 3, PPA_TRANS_MODE_BLOCKING = 0 };
typedef struct { int oper_type, max_pending_trans_num; } ppa_client_config_t;
typedef struct {
    struct { const void *buffer; unsigned pic_w, pic_h, block_w, block_h, block_offset_x, srm_cm; } in;
    struct { void *buffer; unsigned buffer_size, pic_w, pic_h, block_offset_y, srm_cm; } out;
    unsigned rotation_angle, mode;
    bool mirror_x, mirror_y, rgb_swap, byte_swap;
    float scale_x, scale_y;
} ppa_srm_oper_config_t;
esp_err_t ppa_register_client(const ppa_client_config_t *config, ppa_client_handle_t *client);
esp_err_t ppa_do_scale_rotate_mirror(ppa_client_handle_t client, const ppa_srm_oper_config_t *op);
esp_err_t ppa_unregister_client(ppa_client_handle_t client);
