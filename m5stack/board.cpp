/*
* SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
*
* SPDX-License-Identifier: MIT
*/

#include "M5Unified.hpp"

extern "C" {
    #include "uiflow_utility.h"
    // #include <driver/periph_ctrl.h>
    #include "esp_log.h"

    #define MICROPY_HW_ESP_NEW_I2C_DRIVER 1

    #if MICROPY_HW_ESP_NEW_I2C_DRIVER
    #include "driver/i2c_master.h"
    #else
    #include "driver/i2c.h"
    #include "hal/i2c_ll.h"
    #endif

    // Match the ESP-IDF bus installed by in_i2c_init(), including boards whose
    // internal peripherals and external connector share one controller.
    bool board_i2c_is_internal(uint8_t port, int scl, int sda)
    {
        int in_scl = M5.getPin(m5::pin_name_t::in_i2c_scl);
        int in_sda = M5.getPin(m5::pin_name_t::in_i2c_sda);
        int in_port = 0;
#if SOC_I2C_NUM > 1 && !defined(CONFIG_IDF_TARGET_ESP32C5) && !defined(CONFIG_IDF_TARGET_ESP32C6)
        if (in_scl != M5.getPin(m5::pin_name_t::ex_i2c_scl)
            || in_sda != M5.getPin(m5::pin_name_t::ex_i2c_sda)) {
            in_port = 1;
        }
#endif
        return in_scl >= 0 && in_sda >= 0 && port == in_port
            && scl == in_scl && sda == in_sda;
    }

    static void in_i2c_init(void)
    {
        gpio_num_t in_scl = (gpio_num_t)M5.getPin(m5::pin_name_t::in_i2c_scl);
        gpio_num_t in_sda = (gpio_num_t)M5.getPin(m5::pin_name_t::in_i2c_sda);
        gpio_num_t ex_scl = (gpio_num_t)M5.getPin(m5::pin_name_t::ex_i2c_scl);
        gpio_num_t ex_sda = (gpio_num_t)M5.getPin(m5::pin_name_t::ex_i2c_sda);
        i2c_port_t ex_port = I2C_NUM_0;
#if SOC_I2C_NUM == 1 || defined(CONFIG_IDF_TARGET_ESP32C5) || defined(CONFIG_IDF_TARGET_ESP32C6)
        i2c_port_t in_port = I2C_NUM_0;
#else
        i2c_port_t in_port = I2C_NUM_1;
        if (in_scl == ex_scl && in_sda == ex_sda) {
            in_port = ex_port;
        }
#endif

        if (in_scl != GPIO_NUM_NC || in_sda != GPIO_NUM_NC) {
            ESP_LOGI("BOARD", "Internal I2C(%d) init", in_port);
#if MICROPY_HW_ESP_NEW_I2C_DRIVER
        i2c_master_bus_handle_t bus_handle;
        if (i2c_master_get_bus_handle(in_port, &bus_handle) != ESP_OK) {
            i2c_master_bus_config_t i2c_bus_config;
            memset(&i2c_bus_config, 0, sizeof(i2c_bus_config));
            i2c_bus_config.clk_source = I2C_CLK_SRC_DEFAULT;
            i2c_bus_config.i2c_port = in_port;
            i2c_bus_config.scl_io_num = in_scl;
            i2c_bus_config.sda_io_num = in_sda;
            i2c_bus_config.glitch_ignore_cnt = 7;
            i2c_bus_config.flags.enable_internal_pullup = true;
            i2c_new_master_bus(&i2c_bus_config, &bus_handle);
        }
#else
            i2c_config_t conf;
            memset(&conf, 0, sizeof(i2c_config_t));
            conf.mode = I2C_MODE_MASTER;
            conf.sda_io_num = in_sda;
            conf.sda_pullup_en = GPIO_PULLUP_ENABLE;
            conf.scl_io_num = in_scl;
            conf.scl_pullup_en = GPIO_PULLUP_ENABLE;
            conf.master.clk_speed = 100000;
            // .clk_flags = 0,          /*!< Optional, you can use I2C_SCLK_SRC_FLAG_* flags to choose i2c source clock here. */
            i2c_param_config(in_port, &conf);
            i2c_driver_install(in_port, I2C_MODE_MASTER, 0, 0, 0);
#endif
        }
    }

#if defined(CONFIG_IDF_TARGET_ESP32C5)
    // ToughC5's internal LP-I2C bus is shared by the touch controller and Port A.
    // Keep machine.I2C on the same M5Unified transaction path so it cannot tear down
    // the bus or race the touch driver with a second controller implementation.
    bool toughc5_i2c_is_shared(void)
    {
        return M5.getBoard() == m5::board_t::board_M5ToughC5;
    }

    bool toughc5_i2c_start(uint8_t address, bool read, uint32_t freq)
    {
        return M5.In_I2C.start(address, read, freq);
    }

    bool toughc5_i2c_restart(uint8_t address, bool read, uint32_t freq)
    {
        return M5.In_I2C.restart(address, read, freq);
    }

    bool toughc5_i2c_stop(void)
    {
        return M5.In_I2C.stop();
    }

    bool toughc5_i2c_write(const uint8_t *data, size_t length)
    {
        return M5.In_I2C.write(data, length);
    }

    bool toughc5_i2c_read(uint8_t *data, size_t length, bool last_nack)
    {
        return M5.In_I2C.read(data, length, last_nack);
    }
#endif

    void board_init()
    {
        auto cfg = M5.config();
        cfg.output_power = false;
        // Refresh display
#if defined(BOARD_ID) && (BOARD_ID == 28 || BOARD_ID == 29)
        cfg.clear_display = false;
#endif
        M5.begin(cfg);
        if (M5.getBoard() != m5::board_t::board_M5ToughC5) {
            M5.In_I2C.release();
            in_i2c_init();
        }
    }

    void power_init()
    {
        m5::board_t board_id = M5.getBoard();
        if (
            ! (board_id == m5::board_t::board_M5StackCore2
            || board_id == m5::board_t::board_M5StackCoreS3
            || board_id == m5::board_t::board_M5StackCoreS3SE
            || board_id == m5::board_t::board_M5Paper
            || board_id == m5::board_t::board_M5Station
            || board_id == m5::board_t::board_M5StickC
            || board_id == m5::board_t::board_M5StickCPlus
            || board_id == m5::board_t::board_M5Tough
            || board_id == m5::board_t::board_M5ToughC5)
        ) {
            ESP_LOGW("BOARD", "Power init skipped");
            return;
        }
        char power_mode[32] = {0};
        size_t len;
        bool usb_output = false;
        bool bus_output = false;

        bool ret = nvs_read_str_helper((char *)"uiflow", (char *)"power_mode", power_mode, &len);
        if (ret == false) {
            // 当 nvs 没有 "power_mode" 时，设置默认值
            usb_output = false;
            bus_output = true;
            goto set_power;
        }

        if (strncmp(power_mode, "usb_in_bus_in", strlen("usb_in_bus_in")) == 0) {
            usb_output = false;
            bus_output = false;
        } else if (strncmp(power_mode, "usb_in_bus_out", strlen("usb_in_bus_out")) == 0) {
            usb_output = false;
            bus_output = true;
        } else if (strncmp(power_mode, "usb_out_bus_in", strlen("usb_out_bus_in")) == 0) {
            usb_output = true;
            bus_output = false;
        } else if (strncmp(power_mode, "usb_out_bus_out", strlen("usb_out_bus_out")) == 0) {
            usb_output = true;
            bus_output = true;
        }

set_power:
        M5.Power.setUsbOutput(usb_output);
        M5.Power.setExtOutput(bus_output);
    }
}
