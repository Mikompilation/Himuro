#ifndef MC_MC_CODE_H
#define MC_MC_CODE_H

#if defined(BUILD_JP_VERSION)
#define PRODUCT_CODE "SLPS-25074"
#define KEYCODE "BI"
#elif defined(BUILD_US_VERSION)
#define KEYCODE "BA"
#define PRODUCT_CODE "SLUS-20388"
#elif defined(BUILD_EU_VERSION)
#define KEYCODE "BE"
#define PRODUCT_CODE "SLES-50821"
#endif

#endif // MC_MC_CODE_H
