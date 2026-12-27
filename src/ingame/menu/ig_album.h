#ifndef INGAME_MENU_IG_ALBUM_H
#define INGAME_MENU_IG_ALBUM_H

#include "typedefs.h"
#include "ingame/menu/ig_types.h"

typedef struct {
    float lrg_io_alf;
    u_short lrg_io_cnt;
    u_short mmenu_tmr;
    u_short smenu_tmr;
    u_char menu_csr_bak;
    u_char dsp_pct_bak;
} ALBM_WRK;

void NewgameMenuAlbumInit();
void LoadgameMenuAlbumInit();
void StartAlbumModeInit();
#if defined(BUILD_JP_VERSION)
void IngameMenuAlbum();
#elif defined(BUILD_US_VERSION) || defined(BUILD_EU_VERSION)
void IngameMenuAlbum(char is_outgame);
#endif
void IngameAlbumAllPad(u_char *csr, u_char *csr_top, u_char *mode);
void IngameAlbumLstPad(u_char *csr, u_char *csr_top, u_char *mode);
void IngameAlbumBigPad(u_char *csr, u_char *csr_top, u_char *mode);
void IngameAlbumDispPhotoLarge(u_char csr);
#if defined(BUILD_JP_VERSION)
void IngameAlbumDisp(u_char csr, u_char csr_top, u_char mode);
#elif defined(BUILD_US_VERSION) || defined(BUILD_EU_VERSION)
void IngameAlbumDisp(u_char csr, u_char csr_top, u_char mode, char is_outgame);
#endif
u_char* GetSubjectNameAddr(u_short kind, u_short no, u_short show);
u_char TimeIsMoney(u_char hexhex);
u_char MoneyIsTime(u_char time);
#ifndef MATCHING_DECOMP
// `memory_album.c` needs it to be implicitly declared
void PutDate(PICTURE_WRK *pic_inf, short int pos_x, short int pos_y, short int alpha, int pri);
#endif
#if defined(BUILD_US_VERSION) || defined(BUILD_EU_VERSION)
void OutGameInitPhoto();
int isPhotoEnd();
float GetPhtDispAlpha();
#endif

#endif // INGAME_MENU_IG_ALBUM_H
