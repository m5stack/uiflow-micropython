/*
* SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
*
* SPDX-License-Identifier: MIT
*/

// #include <utility/Power_Class.hpp>
#include <M5Unified.h>
#include <utility/M5IOE1_Class.hpp>

extern "C"
{
#include <py/obj.h>
#include "mpy_m5power.h"
#include "uiflow_utility.h"


namespace m5
{
    static inline Power_Class *getPower(const mp_obj_t& self) {
        return (Power_Class *)(((pwr_obj_t *)MP_OBJ_TO_PTR(self))->btn);
    }

    #if defined(CONFIG_IDF_TARGET_ESP32S3) || defined(CONFIG_IDF_TARGET_ESP32P4)
    static inline INA226_Class *getIna226(const mp_obj_t& self) {
        return (INA226_Class *)(((pwr_obj_t *)MP_OBJ_TO_PTR(self))->btn);
    }
    #endif

    mp_obj_t power_setExtOutput(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_enable, ARG_port_mask};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_enable,    MP_ARG_BOOL | MP_ARG_REQUIRED, {.u_bool = true} },
            { MP_QSTR_port_mask, MP_ARG_INT,                    {.u_int = 0xFF}  },
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        bool usb_power = getPower(pos_args[0])->getUsbOutput();
        if (usb_power && args[ARG_enable].u_bool) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_out_bus_out");
        } else if (usb_power && !args[ARG_enable].u_bool) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_out_bus_in");
        } else if (!usb_power && args[ARG_enable].u_bool) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_in_bus_out");
        } else if (!usb_power && !args[ARG_enable].u_bool) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_in_bus_in");
        }

        getPower(pos_args[0])->setExtOutput(args[ARG_enable].u_bool, (ext_port_mask_t)args[ARG_port_mask].u_int);

        return mp_const_none;
    }

    mp_obj_t power_getExtOutput(mp_obj_t self) {
        return mp_obj_new_bool(getPower(self)->getExtOutput());
    }

    mp_obj_t power_setIRPower(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_enable};
        const mp_arg_t allowed_args[] = {
            { MP_QSTR_enable, MP_ARG_BOOL | MP_ARG_REQUIRED, {.u_bool = true} },
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        mp_arg_parse_all(
            n_args - 1,
            pos_args + 1,
            kw_args,
            MP_ARRAY_SIZE(allowed_args),
            allowed_args,
            args
            );

        #if defined(CONFIG_IDF_TARGET_ESP32S3)
        if (M5.getBoard() == board_t::board_M5ChainCaptain) {
            auto& ioe = M5.getIOExpander(0);
            ioe.setHighImpedance(M5IOE1_Class::gpio2, false);
            ioe.setDirection(M5IOE1_Class::gpio2, true);
            ioe.digitalWrite(M5IOE1_Class::gpio2, args[ARG_enable].u_bool);
            return mp_const_none;
        }
        #endif
        mp_raise_NotImplementedError(
            MP_ERROR_TEXT("IR power control is not supported on this board")
            );
    }

    mp_obj_t power_setExtPortBusConfig(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_direction, ARG_output_enable, ARG_voltage, ARG_current_limit};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_direction,     MP_ARG_INT | MP_ARG_REQUIRED , {.u_int = 0} },
            { MP_QSTR_output_enable, MP_ARG_INT , {.u_int = 1} },
            { MP_QSTR_voltage,       MP_ARG_INT , {.u_int = 3000} },
            { MP_QSTR_current_limit, MP_ARG_INT , {.u_int = 232} },
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        ext_port_bus_t cfg;
        cfg.voltage = args[ARG_voltage].u_int;
        cfg.currentLimit = args[ARG_current_limit].u_int;
        cfg.enable = args[ARG_output_enable].u_int;
        cfg.direction = args[ARG_direction].u_int;

        auto power = getPower(pos_args[0]);
        const auto bus_port = ext_port_mask_t::ext_PWRCAN;
        const bool bus_output_enable = cfg.direction && cfg.enable;

        if (bus_output_enable) {
            power->setExtOutput(true, bus_port);
        }
        power->setExtPortBusConfig(cfg);
        if (!bus_output_enable) {
            power->setExtOutput(false, bus_port);
        }

        return mp_const_none;
    }

    mp_obj_t power_getExtVoltage(mp_obj_t self, mp_obj_t ext_port) {
        return mp_obj_new_float(getPower(self)->getExtVoltage((ext_port_mask_t)mp_obj_get_float(ext_port)));
    }

    mp_obj_t power_getExtCurrent(mp_obj_t self, mp_obj_t ext_port) {
        return mp_obj_new_float(getPower(self)->getExtCurrent((ext_port_mask_t)mp_obj_get_float(ext_port)));
    }

    mp_obj_t power_setUsbOutput(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_enable};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_enable, MP_ARG_INT | MP_ARG_REQUIRED, {.u_bool = true} }
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        bool bus_power = getPower(pos_args[0])->getExtOutput();
        if (args[ARG_enable].u_bool && bus_power) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_out_bus_out");
        } else if (args[ARG_enable].u_bool && !bus_power) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_out_bus_in");
        } else if (!args[ARG_enable].u_bool && bus_power) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_in_bus_out");
        } else if (!args[ARG_enable].u_bool && !bus_power) {
            nvs_write_str_helper((char *)"uiflow", (char *)"power_mode", (char *)"usb_in_bus_in");
        }

        getPower(pos_args[0])->setUsbOutput(args[ARG_enable].u_bool);

        return mp_const_none;
    }

    mp_obj_t power_getUsbOutput(mp_obj_t self) {
        return mp_obj_new_bool(getPower(self)->getUsbOutput());
    }

    mp_obj_t power_setLed(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_br};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_br, MP_ARG_INT | MP_ARG_REQUIRED, {.u_int = 0} },
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        getPower(pos_args[0])->setLed(args[ARG_br].u_int);
        return mp_const_none;
    }

    mp_obj_t power_powerOff(mp_obj_t self) {
        getPower(self)->powerOff();
        return mp_const_none;
    }

    mp_obj_t power_timerSleep(size_t n_args, const mp_obj_t *args) {
        if (n_args == 2) {
            getPower(args[0])->timerSleep(mp_obj_get_int(args[1]));
        } else if (n_args == 3) {
            rtc_time_t time;
            time.minutes = mp_obj_get_int(args[1]);
            time.hours = mp_obj_get_int(args[2]);
            getPower(args[0])->timerSleep(time);
        } else if (n_args == 5) {
            rtc_time_t time;
            rtc_date_t date;
            time.minutes = mp_obj_get_int(args[1]);
            time.hours = mp_obj_get_int(args[2]);
            date.date = mp_obj_get_int(args[3]);
            date.weekDay = mp_obj_get_int(args[4]);
            getPower(args[0])->timerSleep(date, time);
        }
        return mp_const_none;
    }

    mp_obj_t power_deepSleep(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum { ARG_micro_seconds, ARG_touch_wakeup };
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_micro_seconds, MP_ARG_INT,  {.u_int = 0}     },
            { MP_QSTR_touch_wakeup,  MP_ARG_BOOL, {.u_bool = true} },
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        getPower(pos_args[0])->deepSleep(args[ARG_micro_seconds].u_int, args[ARG_touch_wakeup].u_bool);
        return mp_const_none;
    }

    mp_obj_t power_lightSleep(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum { ARG_micro_seconds, ARG_touch_wakeup };
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_micro_seconds, MP_ARG_INT,  {.u_int = 0}     },
            { MP_QSTR_touch_wakeup,  MP_ARG_BOOL, {.u_bool = true} },
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        getPower(pos_args[0])->lightSleep(args[ARG_micro_seconds].u_int, args[ARG_touch_wakeup].u_bool);
        return mp_const_none;
    }

    mp_obj_t power_getBatteryLevel(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getBatteryLevel());
    }

    mp_obj_t power_setBatteryCharge(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_enable};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_enable, MP_ARG_INT | MP_ARG_REQUIRED, {.u_bool = true} }
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        getPower(pos_args[0])->setBatteryCharge(args[ARG_enable].u_bool);
        return mp_const_none;
    }

    mp_obj_t power_setChargeCurrent(size_t n_args, const mp_obj_t *pos_args, mp_map_t *kw_args) {
        enum {ARG_ma};
        const mp_arg_t allowed_args[] = {
            /* *FORMAT-OFF* */
            { MP_QSTR_ma, MP_ARG_INT | MP_ARG_REQUIRED, {.u_int = true} }
            /* *FORMAT-ON* */
        };
        mp_arg_val_t args[MP_ARRAY_SIZE(allowed_args)];
        // The first parameter is the Power object, parse from second parameter.
        mp_arg_parse_all(n_args - 1, pos_args + 1, kw_args, MP_ARRAY_SIZE(allowed_args), allowed_args, args);

        getPower(pos_args[0])->setChargeCurrent(args[ARG_ma].u_int);
        return mp_const_none;
    }

    mp_obj_t power_setChargeVoltage(mp_obj_t self, mp_obj_t max_mv) {
        getPower(self)->setChargeVoltage(mp_obj_get_int(max_mv));
        return mp_const_none;
    }

    mp_obj_t power_isCharging(mp_obj_t self) {
        return mp_obj_new_bool(getPower(self)->isCharging());
    }

    mp_obj_t power_getBatteryVoltage(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getBatteryVoltage());
    }

    mp_obj_t power_getBatteryCurrent(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getBatteryCurrent());
    }

    mp_obj_t power_getVBUSVoltage(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getVBUSVoltage());
    }

    mp_obj_t power_getKeyState(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getKeyState());
    }

    mp_obj_t power_setVibration(mp_obj_t self, mp_obj_t level) {
        getPower(self)->setVibration(mp_obj_get_int(level));
        return mp_const_none;
    }

    mp_obj_t power_getType(mp_obj_t self) {
        return mp_obj_new_int(getPower(self)->getType());
    }

    mp_obj_t power_getPortVbus(mp_obj_t self, mp_obj_t port) {
        #if defined(CONFIG_IDF_TARGET_ESP32)
        return mp_obj_new_float(getPower(self)->Ina3221[(uint8_t)mp_obj_get_int(port) / 3].getBusVoltage((uint8_t)mp_obj_get_int(port) % 3));
        #else
        return mp_const_none;
        #endif
    }

    mp_obj_t power_getPortCurrent(mp_obj_t self, mp_obj_t port) {
        #if defined(CONFIG_IDF_TARGET_ESP32)
        return mp_obj_new_float(getPower(self)->Ina3221[(uint8_t)mp_obj_get_int(port) / 3].getCurrent((uint8_t)mp_obj_get_int(port) % 3));
        #else
        return mp_const_none;
        #endif
    }

    static uint8_t grove_channel(mp_obj_t channel) {
        mp_int_t value = mp_obj_get_int(channel);
        if (value < 0 || value > 15) {
            mp_raise_ValueError(MP_ERROR_TEXT("Grove channel must be 0-15"));
        }
        return (uint8_t)value;
    }

    mp_obj_t power_setGroveOutput(mp_obj_t self, mp_obj_t channel, mp_obj_t enable) {
        uint8_t index = grove_channel(channel);
        return mp_obj_new_bool(getPower(self)->setGroveOutput(index, mp_obj_is_true(enable)));
    }

    mp_obj_t power_getGroveOutput(mp_obj_t self, mp_obj_t channel) {
        return mp_obj_new_bool(getPower(self)->getGroveOutput(grove_channel(channel)));
    }

    #if defined(CONFIG_IDF_TARGET_ESP32S3) || defined(CONFIG_IDF_TARGET_ESP32P4)
    mp_obj_t ina226_isEnabled(mp_obj_t self) {
        return mp_obj_new_bool(getIna226(self)->isEnabled());
    }

    mp_obj_t ina226_getBusVoltage(mp_obj_t self) {
        return mp_obj_new_float(getIna226(self)->getBusVoltage());
    }

    mp_obj_t ina226_getShuntVoltage(mp_obj_t self) {
        return mp_obj_new_float(getIna226(self)->getShuntVoltage());
    }

    mp_obj_t ina226_getShuntCurrent(mp_obj_t self) {
        return mp_obj_new_float(getIna226(self)->getShuntCurrent());
    }

    mp_obj_t ina226_getPower(mp_obj_t self) {
        return mp_obj_new_float(getIna226(self)->getPower());
    }

    mp_obj_t ina226_readShuntCurrent(mp_obj_t self) {
        float ampere = 0.0f;
        if (!getIna226(self)->readShuntCurrent(&ampere)) {
            return mp_const_none;
        }
        return mp_obj_new_float(ampere);
    }
    #endif
}
}
