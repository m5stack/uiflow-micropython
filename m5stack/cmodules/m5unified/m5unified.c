/*
* SPDX-FileCopyrightText: 2024 M5Stack Technology CO LTD
*
* SPDX-License-Identifier: MIT
*/

#include "m5unified.h"

// board type
static const mp_rom_map_elem_t m5_board_member_table[] = {
    /* *FORMAT-OFF* */
    // with display boards
    { MP_ROM_QSTR(MP_QSTR_unknown),         MP_ROM_INT(0) },
    { MP_ROM_QSTR(MP_QSTR_M5Stack),         MP_ROM_INT(1) },
    { MP_ROM_QSTR(MP_QSTR_M5StackCore2),    MP_ROM_INT(2) },
    { MP_ROM_QSTR(MP_QSTR_M5StickC),        MP_ROM_INT(3) },
    { MP_ROM_QSTR(MP_QSTR_M5StickCPlus),    MP_ROM_INT(4) },
    { MP_ROM_QSTR(MP_QSTR_M5StickCPlus2),   MP_ROM_INT(5) },
    { MP_ROM_QSTR(MP_QSTR_M5StackCoreInk),  MP_ROM_INT(6) },
    { MP_ROM_QSTR(MP_QSTR_M5Paper),         MP_ROM_INT(7) },
    { MP_ROM_QSTR(MP_QSTR_M5Tough),         MP_ROM_INT(8) },
    { MP_ROM_QSTR(MP_QSTR_M5Station),       MP_ROM_INT(9) },
    { MP_ROM_QSTR(MP_QSTR_M5StackCoreS3),   MP_ROM_INT(10) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomS3),        MP_ROM_INT(11) },
    { MP_ROM_QSTR(MP_QSTR_M5Dial),          MP_ROM_INT(12) },
    { MP_ROM_QSTR(MP_QSTR_M5DinMeter),      MP_ROM_INT(13) },
    { MP_ROM_QSTR(MP_QSTR_M5Cardputer),     MP_ROM_INT(14) },
    { MP_ROM_QSTR(MP_QSTR_M5AirQ),          MP_ROM_INT(15) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomS3R),       MP_ROM_INT(18) },
    { MP_ROM_QSTR(MP_QSTR_M5PaperS3),       MP_ROM_INT(19) },
    { MP_ROM_QSTR(MP_QSTR_M5StamPLC),       MP_ROM_INT(21) },
    { MP_ROM_QSTR(MP_QSTR_M5Tab5),          MP_ROM_INT(22) },
    { MP_ROM_QSTR(MP_QSTR_M5Tab5X),         MP_ROM_INT(35) },
    { MP_ROM_QSTR(MP_QSTR_ArduinoNessoN1),  MP_ROM_INT(23) },
    { MP_ROM_QSTR(MP_QSTR_M5CardputerADV),  MP_ROM_INT(24) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitC6L),       MP_ROM_INT(25) },
    { MP_ROM_QSTR(MP_QSTR_M5StickS3),       MP_ROM_INT(26) },
    { MP_ROM_QSTR(MP_QSTR_M5StackChan),     MP_ROM_INT(27) },
    { MP_ROM_QSTR(MP_QSTR_M5PaperColor),    MP_ROM_INT(28) },
    { MP_ROM_QSTR(MP_QSTR_M5PaperMono),     MP_ROM_INT(29) },
    { MP_ROM_QSTR(MP_QSTR_M5StopWatch),     MP_ROM_INT(30) },
    { MP_ROM_QSTR(MP_QSTR_M5CoreP4X),       MP_ROM_INT(31) },
    { MP_ROM_QSTR(MP_QSTR_M5ToughC5),       MP_ROM_INT(33) },
    { MP_ROM_QSTR(MP_QSTR_M5PaperDIY),      MP_ROM_INT(34) },
    { MP_ROM_QSTR(MP_QSTR_M5ChainCaptain),  MP_ROM_INT(32) },
    // non display boards
    { MP_ROM_QSTR(MP_QSTR_M5Atom),          MP_ROM_INT(128) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomPsram),     MP_ROM_INT(129) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomU),         MP_ROM_INT(130) },
    { MP_ROM_QSTR(MP_QSTR_M5Camera),        MP_ROM_INT(131) },
    { MP_ROM_QSTR(MP_QSTR_M5TimerCam),      MP_ROM_INT(132) },
    { MP_ROM_QSTR(MP_QSTR_M5StampPico),     MP_ROM_INT(133) },
    { MP_ROM_QSTR(MP_QSTR_M5StampC3),       MP_ROM_INT(134) },
    { MP_ROM_QSTR(MP_QSTR_M5StampC3U),      MP_ROM_INT(135) },
    { MP_ROM_QSTR(MP_QSTR_M5StampS3),       MP_ROM_INT(136) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomS3Lite),    MP_ROM_INT(137) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomS3U),       MP_ROM_INT(138) },
    { MP_ROM_QSTR(MP_QSTR_M5Capsule),       MP_ROM_INT(139) },
    { MP_ROM_QSTR(MP_QSTR_M5NanoC6),        MP_ROM_INT(140) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomMatrix),    MP_ROM_INT(141) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomEcho),      MP_ROM_INT(142) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomS3R_CAM),   MP_ROM_INT(144) },
    { MP_ROM_QSTR(MP_QSTR_M5AtomEchoS3R),   MP_ROM_INT(145) },
    { MP_ROM_QSTR(MP_QSTR_M5PowerHub),      MP_ROM_INT(146) },
    { MP_ROM_QSTR(MP_QSTR_M5DualKey),       MP_ROM_INT(147) },
    { MP_ROM_QSTR(MP_QSTR_M5Unit_PoEP4),    MP_ROM_INT(148) },
    { MP_ROM_QSTR(MP_QSTR_M5StampS3Bat),    MP_ROM_INT(149) },
    { MP_ROM_QSTR(MP_QSTR_M5StampP4),       MP_ROM_INT(150) },
    { MP_ROM_QSTR(MP_QSTR_M5CoreMatrix),    MP_ROM_INT(152) },
    { MP_ROM_QSTR(MP_QSTR_M5StampC5),       MP_ROM_INT(153) },
    { MP_ROM_QSTR(MP_QSTR_M5StampC6),       MP_ROM_INT(154) },
    { MP_ROM_QSTR(MP_QSTR_M5StampS3Mini),   MP_ROM_INT(155) },
    { MP_ROM_QSTR(MP_QSTR_M5StampP4X),      MP_ROM_INT(156) },
    { MP_ROM_QSTR(MP_QSTR_M5StamP4XHub),    MP_ROM_INT(157) },
    { MP_ROM_QSTR(MP_QSTR_M5Unit_PoEP4X),   MP_ROM_INT(158) },
    // external displays
    { MP_ROM_QSTR(MP_QSTR_M5ATOMDisplay),   MP_ROM_INT(192) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitLCD),       MP_ROM_INT(193) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitOLED),      MP_ROM_INT(194) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitMiniOLED),  MP_ROM_INT(195) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitGLASS),     MP_ROM_INT(196) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitGLASS2),    MP_ROM_INT(197) },
    { MP_ROM_QSTR(MP_QSTR_M5UnitRCA),       MP_ROM_INT(198) },
    { MP_ROM_QSTR(MP_QSTR_M5ModuleDisplay), MP_ROM_INT(199) },
    { MP_ROM_QSTR(MP_QSTR_M5ModuleRCA),     MP_ROM_INT(200) },
    /* *FORMAT-ON* */
};
static MP_DEFINE_CONST_DICT(m5_board_member, m5_board_member_table);

#ifdef MP_OBJ_TYPE_GET_SLOT
MP_DEFINE_CONST_OBJ_TYPE(
    m5_board_type,
    MP_QSTR_BOARD,
    MP_TYPE_FLAG_NONE,
    locals_dict, (mp_obj_dict_t *)&m5_board_member
    );
#else
const mp_obj_type_t m5_board_type = {
    .base = { &mp_type_type },
    .name = MP_QSTR_BOARD,
    .locals_dict = (mp_obj_dict_t *)&m5_board_member,
};
#endif

// -------- M5 wrapper
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(m5_begin_obj, 0, 1, m5_begin);
static MP_DEFINE_CONST_FUN_OBJ_3(m5_add_display_obj, m5_add_display);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_create_speaker_obj, m5_create_speaker);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_create_mic_obj, m5_create_mic);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_update_obj, m5_update);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_end_obj, m5_end);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_getBoard_obj, m5_getBoard);
static MP_DEFINE_CONST_FUN_OBJ_0(m5_getDisplayCount_obj, m5_getDisplayCount);
MAKE_METHOD_0(m5, Displays);
MAKE_METHOD_0(m5, getDisplay);
MAKE_METHOD_0(m5, getDisplayIndex);
MAKE_METHOD_0(m5, setPrimaryDisplay);

static const mp_rom_map_elem_t mp_module_m5_globals_table[] = {
    /* *FORMAT-OFF* */
    { MP_ROM_QSTR(MP_QSTR___name__),          MP_ROM_QSTR(MP_QSTR_M5) },
    { MP_ROM_QSTR(MP_QSTR_BOARD),             MP_ROM_PTR(&m5_board_type) },
    { MP_ROM_QSTR(MP_QSTR_BtnA),              MP_OBJ_FROM_PTR(&m5_btnA) },
    { MP_ROM_QSTR(MP_QSTR_BtnB),              MP_OBJ_FROM_PTR(&m5_btnB) },
    { MP_ROM_QSTR(MP_QSTR_BtnC),              MP_OBJ_FROM_PTR(&m5_btnC) },
    { MP_ROM_QSTR(MP_QSTR_BtnPWR),            MP_OBJ_FROM_PTR(&m5_btnPWR) },
    { MP_ROM_QSTR(MP_QSTR_BtnEXT),            MP_OBJ_FROM_PTR(&m5_btnEXT) },
    { MP_ROM_QSTR(MP_QSTR_Lcd),               MP_OBJ_FROM_PTR(&m5_display) },
    { MP_ROM_QSTR(MP_QSTR_Display),           MP_OBJ_FROM_PTR(&m5_display) },
    { MP_ROM_QSTR(MP_QSTR_UserDisplay),       MP_OBJ_FROM_PTR(&m5_user_display) },
    { MP_ROM_QSTR(MP_QSTR_Touch),             MP_OBJ_FROM_PTR(&m5_touch) },
    { MP_ROM_QSTR(MP_QSTR_Speaker),           MP_OBJ_FROM_PTR(&m5_speaker) },
    { MP_ROM_QSTR(MP_QSTR_Power),             MP_OBJ_FROM_PTR(&m5_power) },
    { MP_ROM_QSTR(MP_QSTR_Imu),               MP_OBJ_FROM_PTR(&m5_imu) },
    { MP_ROM_QSTR(MP_QSTR_Led),               MP_OBJ_FROM_PTR(&m5_led) },
    { MP_ROM_QSTR(MP_QSTR_Als),               MP_OBJ_FROM_PTR(&m5_als) },
    { MP_ROM_QSTR(MP_QSTR_Mic),               MP_OBJ_FROM_PTR(&m5_mic) },
    { MP_ROM_QSTR(MP_QSTR_Widgets),           MP_OBJ_FROM_PTR(&m5_widgets) },

    { MP_ROM_QSTR(MP_QSTR_begin),             MP_ROM_PTR(&m5_begin_obj) },
    { MP_ROM_QSTR(MP_QSTR_addDisplay),        MP_ROM_PTR(&m5_add_display_obj) },
    { MP_ROM_QSTR(MP_QSTR_createSpeaker),     MP_ROM_PTR(&m5_create_speaker_obj) },
    { MP_ROM_QSTR(MP_QSTR_createMic),         MP_ROM_PTR(&m5_create_mic_obj) },
    { MP_ROM_QSTR(MP_QSTR_update),            MP_ROM_PTR(&m5_update_obj) },
    { MP_ROM_QSTR(MP_QSTR_end),               MP_ROM_PTR(&m5_end_obj) },
    { MP_ROM_QSTR(MP_QSTR_getBoard),          MP_ROM_PTR(&m5_getBoard_obj) },
    { MP_ROM_QSTR(MP_QSTR_Displays),          MP_ROM_PTR(&m5_Displays_obj) },
    { MP_ROM_QSTR(MP_QSTR_getDisplay),        MP_ROM_PTR(&m5_getDisplay_obj) },
    { MP_ROM_QSTR(MP_QSTR_getDisplayIndex),   MP_ROM_PTR(&m5_getDisplayIndex_obj) },
    { MP_ROM_QSTR(MP_QSTR_getDisplayCount),   MP_ROM_PTR(&m5_getDisplayCount_obj) },
    { MP_ROM_QSTR(MP_QSTR_setPrimaryDisplay), MP_ROM_PTR(&m5_setPrimaryDisplay_obj) },
    /* *FORMAT-ON* */
};
static MP_DEFINE_CONST_DICT(mp_module_m5_globals, mp_module_m5_globals_table);

// Define module object.
const mp_obj_module_t mp_module_m5 = {
    .base = { &mp_type_module },
    .globals = (mp_obj_dict_t *)&mp_module_m5_globals,
};

MP_REGISTER_MODULE(MP_QSTR_M5, mp_module_m5);
