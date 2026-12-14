#ifndef MC_MC_DISP_H
#define MC_MC_DISP_H

#include "typedefs.h"

void mcDispMessage();
void mcSetMessage(int msg_no);
#if defined(BUILD_JP_VERSION)
void mcDispHeader();
#endif
char mcCheckMsgType(int msg_no);
#if defined(BUILD_US_VERSION) || defined(BUILD_EU_VERSION)
char mcCheckDrawButton(int msg_no);
#endif

#endif // MC_MC_DISP_H
