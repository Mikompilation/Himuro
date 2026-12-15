#ifndef INGAME_EVENT_WAN_DAT_H
#define INGAME_EVENT_WAN_DAT_H

#include "typedefs.h"

typedef struct {
    u_char destination_id;
    u_char message_id;
    u_short face_id;
    u_short adpcm_id;
} WANDER_SOUL_DAT;

#include "ingame/event/wan_soul.h"

// extern sceVu0FVECTOR soul_des100[];
// extern sceVu0FVECTOR soul_des101[];
// extern sceVu0FVECTOR soul_des102[];
// extern sceVu0FVECTOR soul_des103[];
// extern sceVu0FVECTOR soul_des105[];
// extern sceVu0FVECTOR soul_des110[];
// extern sceVu0FVECTOR soul_des112[];
// extern sceVu0FVECTOR soul_des114[];
// extern sceVu0FVECTOR soul_des119[];
// extern sceVu0FVECTOR soul_des120[];
// extern sceVu0FVECTOR soul_des121[];
// extern sceVu0FVECTOR soul_des123[];
// extern sceVu0FVECTOR soul_des128[];
// extern sceVu0FVECTOR soul_des130[];
// extern sceVu0FVECTOR soul_des131[];
// extern sceVu0FVECTOR soul_des132[];
// extern sceVu0FVECTOR soul_des202[];
// extern sceVu0FVECTOR soul_des203[];
// extern sceVu0FVECTOR soul_des204[];
// extern sceVu0FVECTOR soul_des206[];
// extern sceVu0FVECTOR soul_des211[];
// extern sceVu0FVECTOR soul_des212[];
// extern sceVu0FVECTOR soul_des214[];
// extern sceVu0FVECTOR soul_des215[];
// extern sceVu0FVECTOR soul_des216[];
// extern sceVu0FVECTOR soul_des000[];
// extern sceVu0FVECTOR *soul_des_array[];
// extern WANDER_SOUL_DAT wander_soul_dat[];

void SetWanSoDat2Wrk(int data_id, WANDER_SOUL_WRK *wswrk);

#endif // INGAME_EVENT_WAN_DAT_H
