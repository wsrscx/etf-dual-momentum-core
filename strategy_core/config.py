POOL = [
    "518880",
    "159509",
    "588000",
    "501225",
    "513100",
    "513310",
    "159915",
    "162719",
    "159985",
    "513030",
    "513290",
    "513520",
]

LIMIT_PCT = {code: 0.10 for code in POOL}
LIMIT_PCT["159915"] = 0.20
LIMIT_PCT["588000"] = 0.20

MOMENTUM_GROUPS = (
    {"period": 20, "lower": 0.0, "upper": 3.0},
    {"period": 26, "lower": 0.0, "upper": 10.0},
)

TOP_N = 1
