WIDTH, HEIGHT = 690, 830 # Makes screen wider and longer, original was too small
WALL_THICKNESS = 10
WALL_THRESHOLD = 180 # Made lower to make the game more challenging
COOLDOWN_TIME = 800  # Milliseconds before each shot

# Adjusted container (box) coordinates
BOX_LEFT = 55
BOX_RIGHT = WIDTH - 55
BOX_TOP = 300
BOX_BOTTOM = HEIGHT - 85 #shifted up for the voicelines.

# Original ball colors
COLORS = {
    "yellow": (255, 255, 186),
    "orange": (255, 223, 186),
    "red": (255, 179, 186),
    "blue": (186, 225, 255),
    "purple": (195, 177, 225),
    "green": (186, 255, 201),
    "dark_green": (184, 216, 190),
    "dark_blue": (62, 71, 114),
    "pink": (248, 200, 220),
    "lavender": (230, 230, 250),
    "crimson": (220, 20, 60),
    "gold": (255, 215, 0),
}

# Scales the ball tiers.
BALL_SCALE = 1.1

# Ball tiers in evolution order (add/remove tiers here to change total tier count)
# Uses colors, with different merge_points and a new drop_points system
# Colours will not be needed since pictures are used instead. The colours are still displayed in code if the images are not found.
BALL_TIERS = {
    1:  {"color": COLORS["yellow"],     "radius": 12,  "image": "images/ball_1.png",  "drop_points": 1,  "merge_points": 0, "mass": 1},
    2:  {"color": COLORS["orange"],     "radius": 15,  "image": "images/ball_2.png",  "drop_points": 2,  "merge_points": 4, "mass": 1.5},
    3:  {"color": COLORS["red"],        "radius": 30,  "image": "images/ball_3.png",  "drop_points": 4,  "merge_points": 8, "mass": 1.4},
    4:  {"color": COLORS["blue"],       "radius": 36,  "image": "images/ball_4.png",  "drop_points": 6,  "merge_points": 16, "mass": 1.8},
    5:  {"color": COLORS["purple"],     "radius": 44,  "image": "images/ball_5.png",  "drop_points": 8,  "merge_points": 32, "mass": 2.0},
    6:  {"color": COLORS["green"],      "radius": 55,  "image": "images/ball_6.png",  "drop_points": 10, "merge_points": 64, "mass": 2.4},
    7:  {"color": COLORS["dark_green"], "radius": 64,  "image": "images/ball_7.png",  "drop_points": 12, "merge_points": 67, "mass": 2.9},
    8:  {"color": COLORS["dark_blue"],  "radius": 74, "image": "images/ball_8.png",  "drop_points": 14, "merge_points": 256, "mass": 3.4},
    9:  {"color": COLORS["pink"],       "radius": 82, "image": "images/ball_9.png",  "drop_points": 16, "merge_points": 512, "mass": 3.9},
    10: {"color": COLORS["lavender"],   "radius": 88, "image": "images/ball_10.png", "drop_points": 18, "merge_points": 1024, "mass": 4.6},
    11: {"color": COLORS["crimson"],    "radius": 96, "image": "images/ball_11.png", "drop_points": 24, "merge_points": 2048, "mass": 6.0},
    12: {"color": COLORS["gold"],       "radius": 130, "image": "images/ball_12.png", "drop_points": 30, "merge_points": 4096, "mass": 8.0},
}

MAX_TIER = max(BALL_TIERS.keys())

# Scale every tier's radius once when the game starts
for tier_info in BALL_TIERS.values():
    tier_info["radius"] = max(4, round(tier_info["radius"] * BALL_SCALE))

# Dropper pool: Starts by dropping tiers 1-3 by slicing [:3] initially, 
# Range expands to the fourth tier by slicing [:4] once highest_tier > UNLOCK_TIER_THRESHOLD
DROP_TIERS = [1, 2, 3, 4]
UNLOCK_TIER_THRESHOLD = 7

# Voiceline settings
VOICELINE_CHANCE = 0.4  # Chance of a voiceline on merge
VOICELINE_DURATION = 2.5  # Seconds voiceline is shown at bottom of screen
VOICELINES = [
    "Board's that way.",
    "That's clever!",
    "Whatchu' know 'bout rolling down in the deep?",
    "Alex <3 Tobin",
    "The names Rick, Brick Rick.",
    "Pick a card, any card.",
    "I almost caught a vibe!",
    "Guys, is it clear?",
    "Don't Blink...",
    "I am not doing any magic",
    "437-608-5572",
    "Breathe, do not hold your breath."
]

# Loading screen Top Scores leaderboard
TOP_SCORES = [
    ("Brick Rick", 67676767),
    ("Koga", 1300135),
    ("Bard", 67420),
    ("Kozlov", 4),
]

# First-time warning popups for Tiers 9-12
WARNING_DURATION = 4.0  # Seconds the game stays paused
TIER_WARNINGS = {
    9:  "! WARNING: KAMKAR APPEARED! BALANCE IS DISTURBED !",
    10: "! WARNING: KAMKAR ALERT! TOO MUCH PRESSURE !",
    11: "! WARNING: CUTIE PIE? WHAT'S HIS NAME... !",
    12: "! KAMKAR! KAMKAR KAMKAR KAMKAR KAMKAR KAMKAR !",
}

# Power-Ups, size, shrink size for box, and their effects
POWERUP_SPAWN_INTERVAL = 12.0  # Seconds between spawns
POWERUP_LIFETIME = 5.0        # Seconds before an uncollected orb disappears
POWERUP_RADIUS = 20            # Size of the orb
BOX_SHRINK_AMOUNT = 55         # Pixels each side wall slides inward during Shrink

POWERUPS = {
    "double_exp": {
        "name": "Double EXP (2x)",
        "short": "2X",
        "is_good": True,
        "duration": 12.0,
    },
    "no_cooldown": {
        "name": "No Drop Timer",
        "short": "NO CD",
        "is_good": True,
        "duration": 8.0,
    },
    "tier_5_only": {
        "name": "Tier 5 Drops Only",
        "short": "T5",
        "is_good": True,
        "duration": 10.0,
    },
    "shrink_box": {
        "name": "Shrinking Box!",
        "short": "SHRINK",
        "is_good": False,
        "duration": 8.0,
    },
    "reverse_controls": {
        "name": "Flipped Controls!",
        "short": "FLIP",
        "is_good": False,
        "duration": 10.0,
    },
    "slow_claw": {
        "name": "Slow Claw!",
        "short": "SLOW",
        "is_good": False,
        "duration": 8.0,
    },
}
