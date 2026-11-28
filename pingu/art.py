"""Pixel art: palette, penguin frames and every little picture it draws."""




KEY = "#ff00fe"     # this exact color becomes see-through


PALETTE = {
    "o": "#6b3a5e",  # outline (soft plum)
    "L": "#d8c6ff",  # lilac body
    "M": "#baa0f0",  # lilac shadow
    "c": "#fff7ec",  # cream belly
    "P": "#ffbe96",  # peach beak + feet
    "b": "#ff8cb4",  # blush
    "r": "#ff78aa",  # pink bow
    "R": "#eb5a91",  # bow knot
    "e": "#3b1f33",  # eyes
    "w": "#ffffff",  # eye shine
    "v": "#ceaaff",  # sleepy z
    "t": "#aae6ff",  # tear
    "a": "#ff6b6b",  # angry red cheeks
}


SPARK_COLORS = ["#ffe278", "#ceaaff", "#ffaacd", "#aae6ff"]


SPRITE_W, GRID_W, GRID_H = 32, 40, 44   # window size in art pixels


OFF_X, OFF_Y, FEET_GAP = 4, 6, 3        # where the penguin sits in it


# Pixel drawings: each letter is a color from the palette above, "." is see-through
FRAMES = {
    "idle": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLwLLLLLLLwLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        ".....oLLLLLcccccPccccLLLLLo.....",
        ".....oLLLLLccccccccccLLLMLo.....",
        "....oLLLLLccccccccccccLMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLMLLLccccccccccccMMMLMo....",
        "....oMooLLccccccccccccMMooMo....",
        ".....o.oLLLccccccccccMMMo.o.....",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "blink": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLLLLLLLLLLLLLLLo......",
        "......oLLLLeeeccccceeeLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        ".....oLLLLLcccccPccccLLLLLo.....",
        ".....oLLLLLccccccccccLLLMLo.....",
        "....oLLLLLccccccccccccLMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLMLLLccccccccccccMMMLMo....",
        "....oMooLLccccccccccccMMooMo....",
        ".....o.oLLLccccccccccMMMo.o.....",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "talk": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLwLLLLLLLwLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        ".....oLLLLLccccPePcccLLLLLo.....",
        ".....oLLLLLcccccPccccLLLMLo.....",
        "....oLLLLLccccccccccccLMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLMLLLccccccccccccMMMLMo....",
        "....oMooLLccccccccccccMMooMo....",
        ".....o.oLLLccccccccccMMMo.o.....",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "walk1": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "..............oo...oo...........",
        ".............orrooorro..........",
        ".............orrrRrrro..........",
        "............oLrrLLLrro..........",
        "..........ooLLLLLLLLLLoo........",
        ".........oLLLLLLLLLLLLLLo.......",
        ".........oLLLLLLLLLLLLLLo.......",
        "........oLLLLLLLLLLLLLLLLo......",
        "........oLLLLwLLLLLLLwLLLo......",
        ".......oLLLLLeLLLLLLLeLLLLo.....",
        ".......oLLLLLeccccccLeLLLLo.....",
        "......oLLLbbLcccPPPccLLbbLLo....",
        ".....oLLLLLLcccccPccccLLLLLMo...",
        "....oLLLLLLLccccccccccLLLMLLMo..",
        "...oLLLLLLLccccccccccccLMMLLMMo.",
        "...oLMMMLLLccccccccccccMMMLLLMo.",
        "....ooooLLLccccccccccccMMMoooo..",
        ".......oLLLccccccccccccMMMo.....",
        ".......oLLLccccccccccccMMMo.....",
        "........oLLccccccccccccMMo......",
        "........oLLLccccccccccMMMo......",
        ".........oLLccccccccccMMo.......",
        ".........oLLLccccccccMMMo.......",
        "..........ooLLccccccMMoo........",
        "..........oPPPPLMMMMMoo.........",
        "..........oPPPPooooPPPPo........",
        "...........oooo...oPPPPo........",
        "...................oooo.........",
        "................................",
    ],
    "walk2": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "............oo...oo.............",
        "...........orrooorro............",
        "...........orrrRrrro............",
        "..........oLrrLLLrro............",
        "........ooLLLLLLLLLLoo..........",
        ".......oLLLLLLLLLLLLLLo.........",
        ".......oLLLLLLLLLLLLLLo.........",
        "......oLLLLLLLLLLLLLLLLo........",
        "......oLLLLwLLLLLLLwLLLo........",
        ".....oLLLLLeLLLLLLLeLLLLo.......",
        ".....oLLLLLeccccccLeLLLLo.......",
        ".....oLLbbLcccPPPccLLbbLo.......",
        "....oLLLLLcccccPccccLLLLLo......",
        "...oLLLLLLccccccccccLLLMLMo.....",
        "...oLLLLLccccccccccccLMMLLo.....",
        "..oLLLLLLccccccccccccMMMLLMo....",
        "..oLLMLLLccccccccccccMMMLLMo....",
        "..oMMoLLLccccccccccccMMMoLMo....",
        "...oooLLLccccccccccccMMMooo.....",
        "......oLLccccccccccccMMo........",
        "......oLLLccccccccccMMMo........",
        ".......oLLccccccccccMMo.........",
        ".......oLLLccccccccMMMo.........",
        "........ooLLccccccMMoo..........",
        ".........ooLLLMMMPPPPo..........",
        "........oPPPPooooPPPPo..........",
        "........oPPPPo...oooo...........",
        ".........oooo...................",
        "................................",
    ],
    "sleep1": [
        "................................",
        "................................",
        "................................",
        "................................",
        "..........................vvvv..",
        "............................v...",
        "...........................v....",
        ".............oo...oo......vvvv..",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLeLeLLLLLeLeLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        ".....oLLLbbLcccPPPccLLbbLLo.....",
        ".....oLLLLLcccccPccccLLLLLo.....",
        "....oLLLLLLccccccccccLLLMLLo....",
        "....oLLLLLccccccccccccLMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLMLLLccccccccccccMMMLMo....",
        ".....oMoLLccccccccccccMMoLo.....",
        "......ooLLLccccccccccMMMoo......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "sleep2": [
        "................................",
        "...........................vvvv.",
        ".............................v..",
        "............................v...",
        "...........................vvvv.",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLeLeLLLLLeLeLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        ".....oLLLbbLcccPPPccLLbbLLo.....",
        ".....oLLLLLcccccPccccLLLLLo.....",
        "....oLLLLLLccccccccccLLLMLLo....",
        "....oLLLLLccccccccccccLMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLMLLLccccccccccccMMMLMo....",
        ".....oMoLLccccccccccccMMoLo.....",
        "......ooLLLccccccccccMMMoo......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "dangle": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "....oo.....oLrrLLLrro.....oo....",
        "...oMLo..ooLLLLLLLLLLoo..oMLo...",
        "...oMLLooLLLLLLLLLLLLLLooMLLo...",
        "...oMLLLoLLLLLLLLLLLLLLoMLLLo...",
        "....oMLLLLLLLLLLLLLLLLLLLLLo....",
        "....oMLLLLLLwwLLLLLLwwLLLLLo....",
        ".....oLLLLLLeeLLLLLLeeLLLLo.....",
        "......oLLLLLeecccccLeeLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        "......oLLLLcccccPccccLLLLo......",
        "......oLLLLccccccccccLLLMo......",
        "......oLLLccccccccccccLMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        ".......oLLccccccccccccMMo.......",
        ".......oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "...........oLLLMMMMMo...........",
        "..........oooooooooooo..........",
        ".........oPPPPo..oPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
    ],
    "happy": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......ooLLLLLLLLLLLLLLLLoo......",
        "....ooLLLLLLeLLLLLLLeLLLLMoo....",
        "...oLLLLLLLeLeccccceLeLLLLMMo...",
        "..oLLLLLLbbLcccPPPccLLbbLLLLMo..",
        ".oMMMMMLLLLcccccPccccLLLLLLLLMo.",
        "..oooooLLLLccccccccccLLLMooooo..",
        "......oLLLccccccccccccLMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        ".......oLLccccccccccccMMo.......",
        ".......oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "wave1": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro.....oo....",
        ".........ooLLLLLLLLLLoo..oMLo...",
        "........oLLLLLLLLLLLLLLooMLLo...",
        "........oLLLLLLLLLLLLLLoMLLLo...",
        ".......oLLLLLLLLLLLLLLLLLLLo....",
        ".......oLLLLLLLLLLLLLLLLLLLo....",
        "......oLLLLLeLLLLLLLeLLLLLo.....",
        "......oLLLLeLeccccceLeLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        ".....oLLLLLccccPePcccLLLLo......",
        ".....oLLLLLcccccPccccLLLMo......",
        "....oLLLLLccccccccccccLMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLMLLLccccccccccccMMMo......",
        "....oMooLLccccccccccccMMo.......",
        ".....o.oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "wave2": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo..ooo...",
        "........oLLLLLLLLLLLLLLoooMMMo..",
        ".......oLLLLLLLLLLLLLLLLMMLLLo..",
        ".......oLLLLLLLLLLLLLLLLLLLLo...",
        "......oLLLLLeLLLLLLLeLLLLLLo....",
        "......oLLLLeLeccccceLeLLLLo.....",
        "......oLLbbLcccPPPccLLbbLo......",
        ".....oLLLLLccccPePcccLLLLo......",
        ".....oLLLLLcccccPccccLLLMo......",
        "....oLLLLLccccccccccccLMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLLLLLccccccccccccMMMo......",
        "....oLMLLLccccccccccccMMMo......",
        "....oMooLLccccccccccccMMo.......",
        ".....o.oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "dizzy": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLeLeLLLLLeLeLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLeLeccccceLeLLLo......",
        "......oLLbbLcccPPPccLLbbLLo.....",
        "......oLLLLccccPePcccLLLLLo.....",
        ".....oLLLLLcccccPccccLLLMLLo....",
        "....oLLLLLccccccccccccLMMLLo....",
        "...oLLLLLLccccccccccccMMMLMo....",
        "...oLLLLLLccccccccccccMMMLMo....",
        "...oLMMLLLccccccccccccMMMLMo....",
        "...oMMoLLLccccccccccccMMMMo.....",
        "....oo.oLLccccccccccccMMoMo.....",
        ".......oLLLccccccccccMMMoo......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "eat": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        ".....oLLLLLeLeccccceLeLLLLo.....",
        "....oLLLLbbLcccPPPccLLbbLLMo....",
        "...oLLLLLLLccccPePcccLLLLLLMo...",
        "..oLLLLLLLLcccccPccccLLLMLLLMo..",
        "..oMMMoLLLccccccccccccLMMoLLMo..",
        "...ooooLLLccccccccccccMMMoooo...",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        "......oLLLccccccccccccMMMo......",
        ".......oLLccccccccccccMMo.......",
        ".......oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "type1": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        "....ooLLLLLcccccPccccLLLLo......",
        "...oLLLLLLLccccccccccLLLMo......",
        "..oLLLLLLLccccccccccccLMMLo.....",
        ".oMMMMMLLLccccccccccccMMMLMo....",
        "..oooooLLLccccccccccccMMMLLMo...",
        "......oLLLccccccccccccMMMLLMo...",
        "......oLLLccccccccccccMMMLLLMo..",
        ".......oLLccccccccccccMMoooLo...",
        ".......oLLLccccccccccMMMo..o....",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "type2": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLLLLLLLLLLLLLLo.......",
        ".......oLLLLLLLLLLLLLLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        "......oLLbbLcccPPPccLLbbLo......",
        "......oLLLLcccccPccccLLLLMoo....",
        "......oLLLLccccccccccLLLMLMMo...",
        ".....oLLLLccccccccccccLMMLLLMo..",
        "....oLLLLLccccccccccccMMMLLLLMo.",
        "...oLLLLLLccccccccccccMMMooooo..",
        "...oLLLLLLccccccccccccMMMo......",
        "..oLLMMLLLccccccccccccMMMo......",
        "...oMoooLLccccccccccccMMo.......",
        "....o..oLLLccccccccccMMMo.......",
        "........oLLccccccccccMMo........",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
    "sad": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        ".............oo...oo............",
        "............orrooorro...........",
        "............orrrRrrro...........",
        "...........oLrrLLLrro...........",
        ".........ooLLLLLLLLLLoo.........",
        "........oLLLLLLLLLLLLLLo........",
        "........oLLLLLLLLLLLLLLo........",
        ".......oLLLeLLLLLLLLLeLLo.......",
        ".......oLLLLwLLLLLLLwLLLo.......",
        "......oLLLLLeLLLLLLLeLLLLo......",
        "......oLLLLLeccccccLeLLLLo......",
        "......oLLbbtcccPPPccLLbbLo......",
        ".....oLLLLLtccccPccccLLLLLo.....",
        ".....oLLLLLccccccccccLLLMLo.....",
        "....oLLLLLccccccccccccLMMLLo....",
        "....oLLLLLccccccccccccMMMLLo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        "....oLLLLLccccccccccccMMMLMo....",
        ".....oLMLLccccccccccccMMLMo.....",
        ".....oMoLLLccccccccccMMMoMo.....",
        "......o.oLLccccccccccMMo.o......",
        "........oLLLccccccccMMMo........",
        ".........ooLLccccccMMoo.........",
        "..........ooLLLMMMMMoo..........",
        ".........oPPPPooooPPPPo.........",
        ".........oPPPPo..oPPPPo.........",
        "..........oooo....oooo..........",
        "................................",
    ],
}


PINK = "#ff8cb4"


STRAWBERRY = ["..gGg..", ".rrrrr.", "rrwrrrr", "rrrrRrr", ".rrRrr.", "..rrr..", "...r..."]


HEART = [".kk.kk.", "kkwkkkk", "kkkkkkk", ".kkkkk.", "..kkk..", "...k..."]


LAPTOP = ["..oooooooooooo..",
          ".oyyyyyyyyyyyyo.",
          ".oyyyhhyhhyyyyo.",
          ".oyyyhhhhhyyyyo.",
          ".oyyyyhhhyyyyyo.",
          ".oyyyyyhyyyyyyo.",
          ".oooooooooooooo.",
          "oMMMMMMMMMMMMMMo",
          ".oooooooooooooo."]


PARTICLE_COLORS = {"g": "#7ed6a5", "G": "#4fa97c", "r": "#ff5a8c", "R": "#e0306e",
                   "w": "#ffffff", "k": PINK, "o": "#6b3a5e", "y": "#ffc8e1",
                   "h": "#ff5a96", "M": "#baa0f0",
                   "f": "#7ec8ff", "F": "#4a9fe0", "Y": "#ffe278", "s": "#e8b27a",
                   "i": "#e6f6ff", "n": "#3d6f9e", "d": "#8a5a3c", "D": "#5b3a29"}


FISH = ["....ffff....",
        "..ffffffff.F",
        ".fwoffffffFF",
        "ffffffffffF.",
        ".ffffffff.FF",
        "..ffffff...F",
        "....ff......"]


CAKE = ["...Y...",
        "...k...",
        "wwwwwww",
        "kkkkkkk",
        "sssssss",
        "sssssss"]


EXCLAIM = [".oo.", "oYYo", "oYYo", "oYYo", ".oo.", "....", ".oo.", "oYYo", ".oo."]


# gifts it brings once you're pals: (name, picture, friendship level index needed, how common)
GIFTS = [
    ("flower", [".k.k.", "kkYkk", ".kkk.", "..G..", ".GG.."], 2, 10),
    ("shell", ["..y..", ".yhy.", "yhyhy", "yyyyy"], 2, 10),
    ("shiny pebble", [".ww.", "wfff", "ffFF", ".FF."], 2, 8),
    ("feather", ["...M", "..MM", ".MM.", "MM..", "o..."], 3, 6),
    ("star", ["..Y..", "YYYYY", ".YYY.", "Y...Y"], 4, 4),
    ("snowflake", ["f.f.f", ".fwf.", "fwwwf", ".fwf.", "f.f.f"], 5, 3),
    ("heart gem", [".r.r.", "rrwrr", ".rrr.", "..r.."], 6, 2),
    ("golden fish", ["..YY.Y", ".YoYYY", "YYYY.Y"], 8, 1),
]


HAT = ["...Y...",
       "..oko..",
       "..kYk..",
       ".okkko.",
       ".kkYkk.",
       "okYkkYo",
       "ooooooo"]


BLANKET = [".oooooooooooooooooooooo.",
           "oyyyyyyyyyyyyyyyyyyyyyyo",
           "okkkkkkkkkkkkkkkkkkkkkko",
           "okkwkkkkkwkkkkkwkkkkkwko",
           "okkkkkkkkkkkkkkkkkkkkkko",
           "okkkkkwkkkkkwkkkkkwkkkko",
           "okkkkkkkkkkkkkkkkkkkkkko",
           ".oooooooooooooooooooooo."]


NOTE = ["...h.", "...hh", "...h.", ".hhh.", ".hh.."]


# corner-mode props (things it plays with when you ask it to stay in a corner)
ICE_HOLE = [".oooooo.",
            "oinnnnio",
            ".oooooo."]

IGLOO = ["..oooo..",          # built from the bottom row up
         ".oiiiio.",
         "oiifiiio",
         "oiinniio",
         "ofinnifo",
         "oiinniio"]

BOOK = [".ooooooooo.",
        "owwwwowwwwo",
        "owhhwowhhwo",
        "owwwwowwwwo",
        "owhhwowhhwo",
        "owwwwowwwwo",
        ".ooooooooo."]

MUG = ["oooooo..",
       "oDDDDo..",
       "okkkkooo",
       "okwkko.o",
       "okkkkooo",
       ".oooo..."]

SNOWBALL = [".oo.", "owwo", "owfo", ".oo."]


# yawn = talking beak with closed eyes
FRAMES["yawn"] = FRAMES["talk"][:14] + FRAMES["blink"][14:18] + FRAMES["talk"][18:]


EYE_FRAMES = ("idle", "talk", "sad")     # frames whose eyes can look around


def shift_eyes(rows, dx, dy):
    """Same frame with the pupils moved dx/dy art pixels (to look at your mouse)."""
    grid = [list(r) for r in rows]
    cols = [c for c in range(len(grid[15]))
            if grid[15][c] == "w" and grid[16][c] == "e" and grid[17][c] == "e"]
    for c in cols:
        for r in (15, 16, 17):
            grid[r][c] = "L"
    for c in cols:
        grid[15 + dy][c + dx], grid[16 + dy][c + dx], grid[17 + dy][c + dx] = "w", "e", "e"
    return ["".join(r) for r in grid]


def bow_center(rows):
    cols = [c for r in range(6, 11) for c, ch in enumerate(rows[r]) if ch in "rR"]
    return (min(cols) + max(cols)) // 2 if cols else None


def _angry(rows):
    """Angry face: slanted brows, solid eyes, big red cheeks, pouty beak."""
    g = [list(r) for r in rows]
    for x, y in ((10, 13), (11, 13), (12, 14), (22, 13), (21, 13), (20, 14)):
        g[y][x] = "e"                                  # \ /  brows
    for x in (12, 20):
        g[15][x] = "e"                                 # no sparkle in angry eyes
    for y, xs in ((17, (8, 9, 10, 22, 23, 24)), (18, (8, 9, 10, 22, 23, 24)), (19, (9, 10, 22, 23))):
        for x in xs:
            if g[y][x] in "Lb":
                g[y][x] = "a"                          # puffed-up red cheeks
    g[18][15], g[18][16], g[18][17] = "c", "P", "c"    # beak flipped into a pout
    g[19][15], g[19][16], g[19][17] = "P", "P", "P"
    return ["".join(r) for r in g]


def _back(rows):
    """Turned away from you (sulking): no face or tummy, just lilac back, bow and feet."""
    out = []
    for y, row in enumerate(rows):
        out.append("".join("L" if (ch in "cewb" or (ch == "P" and y < 30)) else ch for ch in row))
    return out


FRAMES["angry"] = _angry(FRAMES["idle"])
FRAMES["back"] = _back(FRAMES["idle"])
ANGER_MARK = ["RR.RR",
              "R...R",
              ".....",
              "R...R",
              "RR.RR"]
STEAM = "#ece4f4"

BOW_CENTER = {n: bow_center(r) for n, r in FRAMES.items() if bow_center(r) is not None}


# food: (picture, what it says, how it reacts after eating)
FOODS = {"strawberry": (STRAWBERRY, "eat", "happy"),       # happy hop
         "fish": (FISH, "eat_fish", "pet"),                  # burst of hearts
         "cake": (CAKE, "eat_cake", "celebrate")}            # confetti party


CONFETTI = ["#ff8cb4", "#ceaaff", "#ffe278", "#aae6ff", "#a8f0c8", "#ffffff"]
