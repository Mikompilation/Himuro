#include "common.h"
#include "typedefs.h"
#include "addresses.h"
#include "enums.h"
#include "test_2d.h"

#include "os/fileload.h"
#include "main/glob.h"
#include "outgame/outgame.h"
#include "graphics/graph2d/sprt.h"
#include "graphics/graph2d/number.h"
// #include "graphics/graph2d/tim2.h"

#include "data/test_tex0.h" // extern SPRT_DAT test_tex0[];
#include "data/test_tex1.h" // extern SPRT_DAT test_tex1[];

void LayoutTestInit()
{
    FileLoadB(TEST2D_PK2, LOAD_ADDRESS_52);
}

void LayoutTestMain()
{
    SetSprFile(LOAD_ADDRESS_52);

    LayoutTestDisp();

    if (PAD_BTN_HELD(PAD_CROSS))
    {
        OutGameModeChange(OUTGAME_MODE_TITLE);
    }
}

void LayoutTestDisp()
{
    DISP_SPRT ds;

    CopySprDToSpr(&ds, test_tex0);
    DispSprD(&ds);

    CopySprDToSpr(&ds, &test_tex0[1]);
    DispSprD(&ds);

    CopySprDToSpr(&ds, &test_tex0[2]);

    ds.att |= 1;

    DispSprD(&ds);

    CopySprDToSpr(&ds, &test_tex0[3]);

    ds.att |= 2;

    DispSprD(&ds);

    CopySprDToSpr(&ds, &test_tex0[4]);

    ds.att |= 3;

    DispSprD(&ds);

    CopySprDToSpr(&ds, test_tex1);
    DispSprD(&ds);

    CopySprDToSpr(&ds, &test_tex1[1]);
    DispSprD(&ds);

    NumberDisp(235, 320, 100, 0, 0xff, 0xff, 0xff, 0x80, 0, 5, 0);
    NumberDisp(235, 320, 150, 0, 0xff, 0xff, 0xff, 0x80, 0, 5, 1);
    NumberDisp(235, 320, 200, 0, 0xff, 0xff, 0xff, 0x80, 0, 5, 2);
}
