"""Compile the production I2C initializer against a stateful ESP-IDF test double."""

import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

PRELUDE = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <setjmp.h>
#include <string.h>
#define ESP_IDF_VERSION_VAL(a,b,c) ((a)*10000+(b)*100+(c))
#define ESP_IDF_VERSION ESP_IDF_VERSION_VAL(5,5,0)
#define ESP_OK 0
#define ESP_ERR_INVALID_STATE 259
#define MP_EBUSY 16
#define I2C_CLK_SRC_DEFAULT 0
#define I2C_ADDR_BIT_LEN_7 0
typedef struct { void *type; } mp_obj_base_t;
typedef int gpio_num_t;
typedef struct bus { int scl, sda, devices; bool alive; } *i2c_master_bus_handle_t;
typedef struct device { i2c_master_bus_handle_t bus; bool alive; } *i2c_master_dev_handle_t;
typedef struct { int i2c_port, scl_io_num, sda_io_num, clk_source, glitch_ignore_cnt;
    struct { bool enable_internal_pullup; } flags; } i2c_master_bus_config_t;
typedef struct { int dev_addr_length, device_address, scl_speed_hz; } i2c_device_config_t;
static struct bus system_bus, python_bus;
static struct device python_device;
static i2c_master_bus_handle_t ports[2];
static int deletes, creates, removed, error, panic, fail_create, fail_remove;
static jmp_buf exception;
static void mp_raise_OSError(int code) { error=code; longjmp(exception,1); }
static void __attribute__((unused)) check_esp_err(int code) { if(code) mp_raise_OSError(code); }
#define ESP_ERROR_CHECK(code) do { int e=(code); if(e) { panic=e; longjmp(exception,2); } } while(0)
static int i2c_master_get_bus_handle(int port, i2c_master_bus_handle_t *out) {
    if (!ports[port]) return ESP_ERR_INVALID_STATE;
    *out=ports[port]; return ESP_OK;
}
static bool __attribute__((unused)) board_i2c_is_internal(uint8_t port,int scl,int sda) {
    return port==1 && scl==48 && sda==47;
}
static int i2c_master_bus_rm_device(i2c_master_dev_handle_t dev) {
    if(fail_remove) return ESP_ERR_INVALID_STATE;
    assert(dev->alive); dev->alive=false; --dev->bus->devices; ++removed; return ESP_OK;
}
static int i2c_del_master_bus(i2c_master_bus_handle_t bus) {
    ++deletes;
    if(bus->devices) return ESP_ERR_INVALID_STATE;
    assert(bus->alive); bus->alive=false;
    for(int i=0;i<2;++i) if(ports[i]==bus) ports[i]=NULL;
    return ESP_OK;
}
static int i2c_new_master_bus(const i2c_master_bus_config_t *cfg, i2c_master_bus_handle_t *out) {
    ++creates;
    if(fail_create || ports[cfg->i2c_port]) return ESP_ERR_INVALID_STATE;
    python_bus=(struct bus){cfg->scl_io_num,cfg->sda_io_num,0,true};
    *out=&python_bus; ports[cfg->i2c_port]=*out; return ESP_OK;
}
static int i2c_master_bus_add_device(i2c_master_bus_handle_t bus,
    const i2c_device_config_t *cfg, i2c_master_dev_handle_t *out) {
    (void)cfg; assert(bus->alive); ++bus->devices;
    python_device=(struct device){bus,true}; *out=&python_device; return ESP_OK;
}
"""

CASES = r"""
static void reset(void) {
    memset(ports,0,sizeof(ports)); deletes=creates=removed=error=panic=fail_create=fail_remove=0;
    system_bus=(struct bus){48,47,1,true}; ports[1]=&system_bus;
}
int main(int argc,char **argv) {
    (void)argv;
    reset();
    static machine_hw_i2c_obj_t user;
    user=(machine_hw_i2c_obj_t){.port=1,.scl=10,.sda=9,.freq=100000};
    if(setjmp(exception)==0) machine_hw_i2c_init(&user,true);
    if(argc>1) {
        assert(deletes && panic && system_bus.alive && system_bus.scl==48);
        puts("BASELINE REPRODUCED: foreign bus deletion fails, then ESP_ERROR_CHECK aborts");
        return 0;
    }
    assert(error==MP_EBUSY && panic==0 && deletes==0 && creates==0 && !user.bus_handle);
    error=0;
    if(setjmp(exception)==0) machine_hw_i2c_init(&user,false);
    assert(error==MP_EBUSY && deletes==0 && system_bus.alive && system_bus.devices==1);
    puts("PASS: occupied I2C1 survives first and repeated constructors");

    user.scl=48; user.sda=47;
    machine_hw_i2c_init(&user,false);
    assert(user.bus_handle==&system_bus && system_bus.devices==2 && deletes==0);
    machine_hw_i2c_init(&user,false);
    assert(system_bus.alive && system_bus.devices==2 && deletes==0 && removed==1);
    puts("PASS: matching internal pins share the bus and preserve codec ownership");

    reset(); user=(machine_hw_i2c_obj_t){.port=0,.scl=10,.sda=9,.freq=100000};
    machine_hw_i2c_init(&user,true);
    assert(user.bus_handle==ports[0] && python_bus.scl==10 && python_bus.sda==9);
    user.scl=2; user.sda=1;
    machine_hw_i2c_init(&user,false);
    assert(removed==1 && deletes==1 && creates==2 && python_bus.scl==2 && python_bus.sda==1);
    assert(system_bus.alive && system_bus.devices==1);
    puts("PASS: Python-owned I2C0 honors new pins and releases only its own resources");

    fail_remove=1;
    if(setjmp(exception)==0) machine_hw_i2c_init(&user,false);
    assert(error==ESP_ERR_INVALID_STATE && user.dev_handle==&python_device && deletes==1);
    puts("PASS: failed device removal preserves handles and raises a Python exception");

    reset(); fail_create=1; user=(machine_hw_i2c_obj_t){.port=0,.scl=10,.sda=9};
    if(setjmp(exception)==0) machine_hw_i2c_init(&user,true);
    assert(error==ESP_ERR_INVALID_STATE && panic==0 && !user.bus_handle);
    fail_create=0; machine_hw_i2c_init(&user,false);
    assert(user.bus_handle && user.dev_handle);
    puts("PASS: initialization errors are catchable and a retry succeeds");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "m5stack/machine_i2c.c")
    parser.add_argument(
        "--baseline", action="store_true", help="Confirm the original occupied-bus abort"
    )
    args = parser.parse_args()
    text = args.source.read_text(encoding="utf-8")
    obj = text[
        text.index("typedef struct _machine_hw_i2c_obj_t") : text.index(
            "static machine_hw_i2c_obj_t"
        )
    ]
    helper = ""
    if "static void machine_hw_i2c_check_pins(" in text:
        start = text.index("static void machine_hw_i2c_check_pins(")
        helper = text[start : text.index("\n}\n", start) + 3]
    fn = (
        helper
        + text[
            text.index("static void machine_hw_i2c_init(") : text.index(
                "static uint8_t *create_transfer_buffer"
            )
        ]
    )
    with tempfile.TemporaryDirectory(prefix="uiflow-i2c-") as folder:
        source = Path(folder) / "test.c"
        binary = Path(folder) / "test"
        source.write_text(PRELUDE + obj + fn + CASES, encoding="utf-8")
        subprocess.run(
            ["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(binary)],
            check=True,
        )
        subprocess.run([str(binary)] + (["baseline"] if args.baseline else []), check=True)


if __name__ == "__main__":
    main()
