
# Auto generated simulator
# Source : c432.v

def c432_sim(in_val):

    # Inputs
    N1 = (in_val >> 35) & 1
    N4 = (in_val >> 34) & 1
    N8 = (in_val >> 33) & 1
    N11 = (in_val >> 32) & 1
    N14 = (in_val >> 31) & 1
    N17 = (in_val >> 30) & 1
    N21 = (in_val >> 29) & 1
    N24 = (in_val >> 28) & 1
    N27 = (in_val >> 27) & 1
    N30 = (in_val >> 26) & 1
    N34 = (in_val >> 25) & 1
    N37 = (in_val >> 24) & 1
    N40 = (in_val >> 23) & 1
    N43 = (in_val >> 22) & 1
    N47 = (in_val >> 21) & 1
    N50 = (in_val >> 20) & 1
    N53 = (in_val >> 19) & 1
    N56 = (in_val >> 18) & 1
    N60 = (in_val >> 17) & 1
    N63 = (in_val >> 16) & 1
    N66 = (in_val >> 15) & 1
    N69 = (in_val >> 14) & 1
    N73 = (in_val >> 13) & 1
    N76 = (in_val >> 12) & 1
    N79 = (in_val >> 11) & 1
    N82 = (in_val >> 10) & 1
    N86 = (in_val >> 9) & 1
    N89 = (in_val >> 8) & 1
    N92 = (in_val >> 7) & 1
    N95 = (in_val >> 6) & 1
    N99 = (in_val >> 5) & 1
    N102 = (in_val >> 4) & 1
    N105 = (in_val >> 3) & 1
    N108 = (in_val >> 2) & 1
    N112 = (in_val >> 1) & 1
    N115 = (in_val >> 0) & 1

    # Internal nodes
    N118 = int(not(N1))
    N119 = int(not(N4))
    N122 = int(not(N11))
    N123 = int(not(N17))
    N126 = int(not(N24))
    N127 = int(not(N30))
    N130 = int(not(N37))
    N131 = int(not(N43))
    N134 = int(not(N50))
    N135 = int(not(N56))
    N138 = int(not(N63))
    N139 = int(not(N69))
    N142 = int(not(N76))
    N143 = int(not(N82))
    N146 = int(not(N89))
    N147 = int(not(N95))
    N150 = int(not(N102))
    N151 = int(not(N108))
    N154 = int(not(N118 & N4))
    N157 = int(not(N8 | N119))
    N158 = int(not(N14 | N119))
    N159 = int(not(N122 & N17))
    N162 = int(not(N126 & N30))
    N165 = int(not(N130 & N43))
    N168 = int(not(N134 & N56))
    N171 = int(not(N138 & N69))
    N174 = int(not(N142 & N82))
    N177 = int(not(N146 & N95))
    N180 = int(not(N150 & N108))
    N183 = int(not(N21 | N123))
    N184 = int(not(N27 | N123))
    N185 = int(not(N34 | N127))
    N186 = int(not(N40 | N127))
    N187 = int(not(N47 | N131))
    N188 = int(not(N53 | N131))
    N189 = int(not(N60 | N135))
    N190 = int(not(N66 | N135))
    N191 = int(not(N73 | N139))
    N192 = int(not(N79 | N139))
    N193 = int(not(N86 | N143))
    N194 = int(not(N92 | N143))
    N195 = int(not(N99 | N147))
    N196 = int(not(N105 | N147))
    N197 = int(not(N112 | N151))
    N198 = int(not(N115 | N151))
    N199 = N154 & N159 & N162 & N165 & N168 & N171 & N174 & N177 & N180
    N203 = int(not(N199))
    N213 = int(not(N199))
    N223 = int(not(N199))
    N224 = N203 ^ N154
    N227 = N203 ^ N159
    N230 = N203 ^ N162
    N233 = N203 ^ N165
    N236 = N203 ^ N168
    N239 = N203 ^ N171
    N242 = int(not(N1 & N213))
    N243 = N203 ^ N174
    N246 = int(not(N213 & N11))
    N247 = N203 ^ N177
    N250 = int(not(N213 & N24))
    N251 = N203 ^ N180
    N254 = int(not(N213 & N37))
    N255 = int(not(N213 & N50))
    N256 = int(not(N213 & N63))
    N257 = int(not(N213 & N76))
    N258 = int(not(N213 & N89))
    N259 = int(not(N213 & N102))
    N260 = int(not(N224 & N157))
    N263 = int(not(N224 & N158))
    N264 = int(not(N227 & N183))
    N267 = int(not(N230 & N185))
    N270 = int(not(N233 & N187))
    N273 = int(not(N236 & N189))
    N276 = int(not(N239 & N191))
    N279 = int(not(N243 & N193))
    N282 = int(not(N247 & N195))
    N285 = int(not(N251 & N197))
    N288 = int(not(N227 & N184))
    N289 = int(not(N230 & N186))
    N290 = int(not(N233 & N188))
    N291 = int(not(N236 & N190))
    N292 = int(not(N239 & N192))
    N293 = int(not(N243 & N194))
    N294 = int(not(N247 & N196))
    N295 = int(not(N251 & N198))
    N296 = N260 & N264 & N267 & N270 & N273 & N276 & N279 & N282 & N285
    N300 = int(not(N263))
    N301 = int(not(N288))
    N302 = int(not(N289))
    N303 = int(not(N290))
    N304 = int(not(N291))
    N305 = int(not(N292))
    N306 = int(not(N293))
    N307 = int(not(N294))
    N308 = int(not(N295))
    N309 = int(not(N296))
    N319 = int(not(N296))
    N329 = int(not(N296))
    N330 = N309 ^ N260
    N331 = N309 ^ N264
    N332 = N309 ^ N267
    N333 = N309 ^ N270
    N334 = int(not(N8 & N319))
    N335 = N309 ^ N273
    N336 = int(not(N319 & N21))
    N337 = N309 ^ N276
    N338 = int(not(N319 & N34))
    N339 = N309 ^ N279
    N340 = int(not(N319 & N47))
    N341 = N309 ^ N282
    N342 = int(not(N319 & N60))
    N343 = N309 ^ N285
    N344 = int(not(N319 & N73))
    N345 = int(not(N319 & N86))
    N346 = int(not(N319 & N99))
    N347 = int(not(N319 & N112))
    N348 = int(not(N330 & N300))
    N349 = int(not(N331 & N301))
    N350 = int(not(N332 & N302))
    N351 = int(not(N333 & N303))
    N352 = int(not(N335 & N304))
    N353 = int(not(N337 & N305))
    N354 = int(not(N339 & N306))
    N355 = int(not(N341 & N307))
    N356 = int(not(N343 & N308))
    N357 = N348 & N349 & N350 & N351 & N352 & N353 & N354 & N355 & N356
    N360 = int(not(N357))
    N370 = int(not(N357))
    N371 = int(not(N14 & N360))
    N372 = int(not(N360 & N27))
    N373 = int(not(N360 & N40))
    N374 = int(not(N360 & N53))
    N375 = int(not(N360 & N66))
    N376 = int(not(N360 & N79))
    N377 = int(not(N360 & N92))
    N378 = int(not(N360 & N105))
    N379 = int(not(N360 & N115))
    N380 = int(not(N4 & N242 & N334 & N371))
    N381 = int(not(N246 & N336 & N372 & N17))
    N386 = int(not(N250 & N338 & N373 & N30))
    N393 = int(not(N254 & N340 & N374 & N43))
    N399 = int(not(N255 & N342 & N375 & N56))
    N404 = int(not(N256 & N344 & N376 & N69))
    N407 = int(not(N257 & N345 & N377 & N82))
    N411 = int(not(N258 & N346 & N378 & N95))
    N414 = int(not(N259 & N347 & N379 & N108))
    N415 = int(not(N380))
    N416 = N381 & N386 & N393 & N399 & N404 & N407 & N411 & N414
    N417 = int(not(N393))
    N418 = int(not(N404))
    N419 = int(not(N407))
    N420 = int(not(N411))
    N421 = int(not(N415 | N416))
    N422 = int(not(N386 & N417))
    N425 = int(not(N386 & N393 & N418 & N399))
    N428 = int(not(N399 & N393 & N419))
    N429 = int(not(N386 & N393 & N407 & N420))
    N430 = int(not(N381 & N386 & N422 & N399))
    N431 = int(not(N381 & N386 & N425 & N428))
    N432 = int(not(N381 & N422 & N425 & N429))

    output = (
        (N223 << 6) |
        (N329 << 5) |
        (N370 << 4) |
        (N421 << 3) |
        (N430 << 2) |
        (N431 << 1) |
        (N432 << 0) |

        0
    )


    nodes = {

        "N118": N118,
        "N119": N119,
        "N122": N122,
        "N123": N123,
        "N126": N126,
        "N127": N127,
        "N130": N130,
        "N131": N131,
        "N134": N134,
        "N135": N135,
        "N138": N138,
        "N139": N139,
        "N142": N142,
        "N143": N143,
        "N146": N146,
        "N147": N147,
        "N150": N150,
        "N151": N151,
        "N154": N154,
        "N157": N157,
        "N158": N158,
        "N159": N159,
        "N162": N162,
        "N165": N165,
        "N168": N168,
        "N171": N171,
        "N174": N174,
        "N177": N177,
        "N180": N180,
        "N183": N183,
        "N184": N184,
        "N185": N185,
        "N186": N186,
        "N187": N187,
        "N188": N188,
        "N189": N189,
        "N190": N190,
        "N191": N191,
        "N192": N192,
        "N193": N193,
        "N194": N194,
        "N195": N195,
        "N196": N196,
        "N197": N197,
        "N198": N198,
        "N199": N199,
        "N203": N203,
        "N213": N213,
        "N223": N223,
        "N224": N224,
        "N227": N227,
        "N230": N230,
        "N233": N233,
        "N236": N236,
        "N239": N239,
        "N242": N242,
        "N243": N243,
        "N246": N246,
        "N247": N247,
        "N250": N250,
        "N251": N251,
        "N254": N254,
        "N255": N255,
        "N256": N256,
        "N257": N257,
        "N258": N258,
        "N259": N259,
        "N260": N260,
        "N263": N263,
        "N264": N264,
        "N267": N267,
        "N270": N270,
        "N273": N273,
        "N276": N276,
        "N279": N279,
        "N282": N282,
        "N285": N285,
        "N288": N288,
        "N289": N289,
        "N290": N290,
        "N291": N291,
        "N292": N292,
        "N293": N293,
        "N294": N294,
        "N295": N295,
        "N296": N296,
        "N300": N300,
        "N301": N301,
        "N302": N302,
        "N303": N303,
        "N304": N304,
        "N305": N305,
        "N306": N306,
        "N307": N307,
        "N308": N308,
        "N309": N309,
        "N319": N319,
        "N329": N329,
        "N330": N330,
        "N331": N331,
        "N332": N332,
        "N333": N333,
        "N334": N334,
        "N335": N335,
        "N336": N336,
        "N337": N337,
        "N338": N338,
        "N339": N339,
        "N340": N340,
        "N341": N341,
        "N342": N342,
        "N343": N343,
        "N344": N344,
        "N345": N345,
        "N346": N346,
        "N347": N347,
        "N348": N348,
        "N349": N349,
        "N350": N350,
        "N351": N351,
        "N352": N352,
        "N353": N353,
        "N354": N354,
        "N355": N355,
        "N356": N356,
        "N357": N357,
        "N360": N360,
        "N370": N370,
        "N371": N371,
        "N372": N372,
        "N373": N373,
        "N374": N374,
        "N375": N375,
        "N376": N376,
        "N377": N377,
        "N378": N378,
        "N379": N379,
        "N380": N380,
        "N381": N381,
        "N386": N386,
        "N393": N393,
        "N399": N399,
        "N404": N404,
        "N407": N407,
        "N411": N411,
        "N414": N414,
        "N415": N415,
        "N416": N416,
        "N417": N417,
        "N418": N418,
        "N419": N419,
        "N420": N420,
        "N421": N421,
        "N422": N422,
        "N425": N425,
        "N428": N428,
        "N429": N429,
        "N430": N430,
        "N431": N431,
        "N432": N432,

    }

    return output, nodes

