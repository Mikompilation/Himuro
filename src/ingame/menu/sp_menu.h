#ifndef INGAME_MENU_SP_MENU_H
#define INGAME_MENU_SP_MENU_H

#include "typedefs.h"

typedef struct {
    u_char mode;
    u_char sub_mode;
    u_char csr[5];
} SAVE_POINT_MENU_WRK;

typedef struct {
    u_short dmy_tmr;
    u_char step;
    u_char sv_ctrl;
    u_char slot;
    u_char file;
} SAVE_CONTE;

typedef struct {
    short int siz_w;
    short int siz_h;
    short int pos_x;
    short int pos_y;
    u_char ttl;
    u_char alp;
    u_char rgb;
} BOOK;

typedef struct {
    int load_id;
    u_char step;
    u_char type[2];
    u_char load_side;
    u_char in_album;
} ALBM_MODE;


typedef struct {
    signed char slct_mode;
    u_char str_no;
    u_char top_alp;
    u_char bak_alp;
    u_char msg_alp;
    u_char ans_alp;
    u_char btn_tmr;
    u_char atype_buf[2];
    u_char load_side;
    u_char in_album;
} DSP_SVP;

typedef struct {
    float slot1_alp;
    float slot2_alp;
    float slot3_alp;
} MIRACLE_LENZ;

typedef struct {
    u_short msk_alp;
    u_short msg_alp;
    u_short fdt_alp;
    u_short svp_alp;
    u_short alt_alp;
    u_short yno_alp;
    u_char bck;
    u_char msk;
    u_char msg;
    u_char fdt;
    u_char svp;
    u_char alt;
    u_char alt_bak_alp;
} SV_DSP_SW;

extern SAVE_POINT_MENU_WRK spmenu_wrk;

void SavePointMenuInit();
void SavePointMenuOpen();
void SavePointMenuOpenInit(u_char msn);
#if defined(BUILD_US_VERSION) || defined(BUILD_EU_VERSION)
void BtlModSaveInit();
#endif
char SavePointMenuMain(u_char msn);
void SavePointMenuModeSlct(u_char msn, u_char mode);
void SavePointMenuModeSlctDisp(u_char msn, u_char csr3, u_char csr4, u_char alp_max, u_char mode);
void SavePointMenuAlbum();
void SavePointMenuSave();
void DspMemSavePoint(u_char msk, u_char msg, u_char fdt, u_char svp, u_char alt, u_char csr0, u_char csr1, u_char csr2, u_char yes_no, u_char alp_max, u_char type);
char SaveCamChk();
char AlbmSlct(u_char csr3, u_char step, u_char alp_max, u_char ini);
void AlbumModeInGameOverInit();
char AlbumModeInGameOver();
int SavePointLightJudge();

#endif // INGAME_MENU_SP_MENU_H
