#include "hal.h"
#include "simpleserial.h"
static uint8_t HT_SEQ = 0;
uint8_t c17_eval(uint8_t in)
{

    uint8_t N1, N2, N3, N6, N7;      // Primary inputs
    uint8_t N10, N11, N16, N19;      // Internal wires
    uint8_t N22, N23;                // Outputs 
    
    N1 = (in >> 4) & 1;
    N2 = (in >> 3) & 1;
    N3 = (in >> 2) & 1;
    N6 = (in >> 1) & 1;
    N7 = (in >> 0) & 1;

    N10 = !(N1 & N3);
    N11 = !(N3 & N6);
    N16 = !(N2 & N11);
    N19 = !(N11 & N7);
    N22 = !(N10 & N16);
    N23 = !(N16 & N19);

/* ---------- HT07 : Sequential Trojan ---------- */


if (N22 && N19)
{
    if (HT_SEQ)
    {
        N16 = 1;
    }

    HT_SEQ = 1;
}
else
{
    HT_SEQ = 0;
}
/* ---------------------------------------------- */
    
    return (N22 << 1) | N23;
}

#if SS_VER == SS_VER_2_1

uint8_t c17_cmd(uint8_t cmd,
                uint8_t scmd,
                uint8_t len,
                uint8_t *buf)
{
    uint8_t out;

    if (len != 1)
        return SS_ERR_LEN;

    trigger_high();

    out = c17_eval(buf[0]);

    for(volatile uint16_t i=0;i<1000;i++);

    trigger_low();

    simpleserial_put('r', 1, &out);

    return 0x00;
}

#endif

int main(void)
{
    platform_init();
    init_uart();
    trigger_setup();

    simpleserial_init();

#if SS_VER == SS_VER_2_1
    simpleserial_addcmd(0x01, 1, c17_cmd);
#endif

    while(1)
        simpleserial_get();
}