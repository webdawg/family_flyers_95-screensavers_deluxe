"""Original low-resolution sprite art used by Family Flyers ’95."""

from dataclasses import dataclass

GRID_LIMIT = 16
TRANSPARENT = "."

# Deliberately small, high-contrast colors for a chunky 1990s pixel-art look.
PALETTE = {
    "c": "#211b27",  # outline
    "o": "#ed8a3a",  # orange
    "w": "#fff0c4",  # cream / white
    "p": "#f18ab7",  # pink
    "b": "#327ac4",  # blue
    "y": "#ffd64f",  # yellow
    "g": "#55c987",  # green
    "r": "#e85858",  # red
    "s": "#f2bd91",  # skin
    "h": "#5b382d",  # hair
    "n": "#263c7a",  # navy
    "v": "#9b6ce5",  # violet
    "k": "#17151a",  # eyes/details
    "l": "#8ce8f2",  # light blue
    "q": "#aab3c2",  # metal/gray
    "d": "#81502f",  # brown
    "t": "#c58a54",  # tan
    "m": "#f6aac5",  # light pink
    "u": "#38b8aa",  # teal
}


@dataclass(frozen=True)
class SpriteArt:
    name: str
    rows: tuple[str, ...]

    @property
    def width(self) -> int:
        return max(map(len, self.rows))

    @property
    def height(self) -> int:
        return len(self.rows)

    def padded_rows(self) -> tuple[str, ...]:
        return tuple(row.ljust(self.width, TRANSPARENT) for row in self.rows)


ARTS = (
    SpriteArt(
        "cat",
        (
            "....c......c....",
            "...coc....coc...",
            "..cococccococ..",
            ".cocoooooooooc.",
            ".cooooooooooooc.",
            ".coocccocccoooc.",
            ".cooooooooooooc.",
            ".cowkwowowkwoc.",
            "..coowppwoooc...",
            "...coooooooc....",
            "...ccocccocc....",
            "..cooc....cooc..",
            "..cooc....cooc..",
            "...cc......cc...",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "dog",
        (
            "....c......c....",
            "...dcd....dcd...",
            "..dddt....tddc..",
            ".dtttd....dtttd.",
            ".ddddddddddddc..",
            ".dddcccdddcccd..",
            ".dddwkdwkdwddc..",
            "..ddddtppptddc..",
            "...cdddddddcc...",
            "....cdddddc.....",
            "....cccccc......",
            "...cddc..cddc...",
            "...cddc..cddc...",
            "....cc....cc....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "spaceship",
        (
            ".......y........",
            "......yyy.......",
            ".....ybby.......",
            "....ybbbbby.....",
            "...ybbbbbbby....",
            "..ybbblllbbby...",
            ".ybbbbbbbbbbby..",
            "ybbbbbbbbbbbbby.",
            "..qqqqqqqqqqq...",
            "...qrrrrrrrq....",
            "....qrrrrrq.....",
            ".....qrrrq......",
            "......qgq.......",
            ".......g........",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "mother",
        (
            "....hhhhhhhh....",
            "...hhsssssshh...",
            "..hhsskskssshh..",
            "..hhsssssssshh..",
            "...hhssppsshh...",
            "....hhhhhhhh....",
            "....rrrrrrrr....",
            "...rrrrrrrrrr...",
            "..rrrrrrrrrrrr..",
            "..rrrwwrrwwrrr..",
            "...rrwwrrwwrr...",
            "....rrr..rrr....",
            "....rrr..rrr....",
            "....cc....cc....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "father",
        (
            "....hhhhhhhh....",
            "...hhsssssshh...",
            "..hhsskskssshh..",
            "...hsssssssh...",
            "....hsssssshh...",
            "....hhhhhhhh....",
            "....bbbbbbbb....",
            "...bbbbbbbbbb...",
            "..bbbbbbbbbbbb..",
            "..bbbwwbbwwbbb..",
            "...bbwwbbwwbb...",
            "....bbb..bbb....",
            "....bbb..bbb....",
            "....nn....nn....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "cow",
        (
            "....y......y....",
            "...yww....wwy...",
            "..wccccccccw..",
            ".wccwwccwwccw.",
            ".wccccccccccw.",
            "..wckwccwkcw..",
            "..wccccccccw..",
            "...wccmmccw...",
            "...wwwwwwww...",
            "..wccwwwwccw..",
            "..wccccccccw..",
            "...cww..wwc...",
            "...cww..wwc...",
            "...cc....cc...",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "pig",
        (
            "...p......p...",
            "..ppp....ppp..",
            "..pppppppppp..",
            ".pppppppppppp.",
            ".pppkppppkppp.",
            ".pppppppppppp.",
            "..pppmmmmppp..",
            "..ppmpmmmpmp..",
            "...pppppppp...",
            "....pppppp....",
            "...pppppppp...",
            "...ppp..ppp...",
            "...ppp..ppp...",
            "....cc..cc....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "sheep",
        (
            "....wwww......",
            "..wwwwwwww....",
            ".wwwdwwwwww...",
            ".wwwwwwwwwww..",
            "wwwwddwwwwwwww",
            "wwwwwwwwwwwwww",
            "wwwwdwwwwdwwww",
            ".wwwwwwwwwwww.",
            "..wwwwwwwwww..",
            "...wwwwwwww...",
            "...dddddddd...",
            "...dkkddkkd...",
            "....dddddd....",
            "...dd....dd...",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "chicken",
        (
            "......rr.......",
            ".....rrr.......",
            "....ywyw.......",
            "...yyyyyyy.....",
            "..yyyyyyyyy....",
            ".yyyyyyyyyyy...",
            ".yykwwkwwyyy...",
            ".yyyyoyyyyyy....",
            "..yyyyyyyyy.....",
            "...yyyyyyy......",
            "....yyyyy.......",
            "...yy...yy......",
            "..yy.....yy.....",
            "..dd.....dd.....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "dinosaur",
        (
            ".......y........",
            "......ygy.......",
            ".....ggggg......",
            "....ggggggg.....",
            "...gggkkgggg....",
            "..ggggggggggg...",
            ".gggggwwgggggg..",
            "ggggggwwggggggg.",
            ".gggggggggggggg.",
            "..gggggggggggg..",
            "...gggggggggg...",
            "..ggg....ggg....",
            "..ggg....ggg....",
            "...cc....cc.....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "frog",
        (
            "..ggg....ggg...",
            ".gglgg..gglgg..",
            ".ggkkg..ggkkg..",
            "..gggggggggg...",
            ".gggggggggggg..",
            "ggggggggggggggg",
            "gggggwwwwgggggg",
            ".ggggwwwwggggg.",
            "..ggggggggggg..",
            "...ggggggggg...",
            "....gg..gg......",
            "....gg..gg......",
            "...cc....cc.....",
            "................",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "butterfly",
        (
            "..vvv......vvv..",
            ".vvppv....vppvv.",
            "vvppppv..vppppvv",
            "vvpppppv.vppppvv",
            ".vvppppvvvppppv.",
            "..vvvbbvvvbbvv..",
            "....vbbbbbbv....",
            ".....vbbbbv.....",
            "......vbbv......",
            "......vbbv......",
            ".....vbbbbv.....",
            "....vbbbbbbv....",
            "...vbbv..vbbv...",
            "..vvv......vvv..",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "rocket",
        (
            ".......w........",
            "......www.......",
            ".....wwwww......",
            "....wwrrrrw.....",
            "...wwrrbbrrw....",
            "..wwrrbllbrrw...",
            "..wwrrbbbbrrw...",
            "..wwrrbbbbrrw...",
            "...wrrbbbbrrw...",
            "....wrrrrrrw....",
            ".....rrrrrr.....",
            "....rrr..rrr....",
            "...yyy....yyy...",
            "....oo....oo....",
            ".....y....y.....",
            "................",
        ),
    ),
    SpriteArt(
        "planet",
        (
            "......vvv.......",
            "....vvbbbvv.....",
            "..yvvbbbbbvv....",
            ".yyvbbbbbbbbv...",
            "...bbbbbbbbbvyy.",
            "...bbbbbbbbbb.yy",
            "....bbbbbbbbby..",
            "....bbbbbbbby..",
            ".....bbbbby.....",
            "......vvv.......",
            ".....vv.vv......",
            "....vv...vv.....",
            "................",
            "................",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "rainbow",
        (
            ".....rrrrrr.....",
            "...rrroooorrr...",
            "..roooyyyyooor..",
            ".rooyggggggyooor",
            ".oyggbbbbbbggyo.",
            "..ygbbbbbbbbg..",
            "...bbbbbbbb...",
            "...ww......ww...",
            "..wwww....wwww..",
            ".wwwwww..wwwwww.",
            "................",
            "................",
            "................",
            "................",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "kite",
        (
            ".......r........",
            "......ryb.......",
            ".....ryybb......",
            "....ryyyybb.....",
            "...ryyyyyybb....",
            "..ryyyyyyyybb...",
            "...gyyyyyyvv....",
            "....ggggvv......",
            ".....ggvv.......",
            "......gv........",
            ".......g........",
            "........g.......",
            ".......y.y......",
            "......b...b.....",
            ".....r.....r....",
            "................",
        ),
    ),
    SpriteArt(
        "teddy_bear",
        (
            "...dddd..dddd...",
            "..ddttddddttdd..",
            ".ddttttttttttdd.",
            ".ddttkkttkkttdd.",
            ".ddttttttttttdd.",
            "..ddtttwwtttdd..",
            "...ddwwwwwwdd...",
            "....dddddddd....",
            "...dddddddddd...",
            "..dddddddddddd..",
            "..dddbbbbbbddd..",
            "...ddbbbbbbdd...",
            "...ddd....ddd...",
            "....cc....cc....",
            "................",
            "................",
        ),
    ),
    SpriteArt(
        "robot",
        (
            ".......y........",
            ".......q........",
            ".....qqqqq......",
            "....qqqqqqq.....",
            "...qqlllllqq....",
            "...qllkllkllq...",
            "...qllllllllq...",
            "....qqqqqqq.....",
            "..qqqqqqqqqqq...",
            "..qqqbbbbbbbq...",
            "..qqqbbbbbbbq...",
            "...qqqqqqqqq....",
            "...qqq...qqq....",
            "...qqq...qqq....",
            "...cc.....cc....",
            "................",
        ),
    ),
)

# Longer horizontal spacecraft are drawn separately from the bouncing sprite set.
# The light-blue cockpit is overdrawn with a pilot chosen by the motion model.
SHIP_ROWS = (
    ".....................y..",
    "....................yyy.",
    "..............qqbbbbbbcc",
    "........ccccqbbbbbbbbccc",
    "....ccqqbbbbbbbbbbbbbbcc",
    "r...ccbbbbbbllbbbbbbbbcc",
    "y...ccbbbbbbbbbbbbbbbbcc",
    "...ccqqbbbbbbbbbbbbbbcc.",
    "......cccqqbbbbbbccc...",
    ".........yyy..rrr.......",
    "...........y....y........",
)

PILOT_ROWS = {
    "human_male": ("..hhh..", ".hhhhhh", ".hsssh.", ".ssks..", ".sssss.", "..bbbbb"),
    "human_female": (".hhhhh.", "hhssshh", "hskkssh", "hssssh.", ".sssss.", "..vvvvv"),
    "alien": ("...g...", "..gug..", ".gugug.", ".ggkgg.", "..ggg..", "..uuu.."),
}
