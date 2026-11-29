'''
This will include the key components including boundaries of the box,
the ball types, voicelines and chance of obtaining it, and gravity 
'''

WIDTH, HEIGHT = 560, 760
FPS = 60 # allows the game to be run at a consistent speed on different computers
PHYSICS_SUBSTEPS = 8 # lets the physics engine run accurately and stable without dropping frames

# Physics constants
GRAVITY = 1000 # this is the force of gravity applied to each ball
BOUNCE = 0.35 # a slightly low bounce factor to make it feel realistic and not too bouncy
AIR_DAMPING = 0.99 # this is the air resistance that will slow down the balls as they fall

# Box boundaries
BOX_LEFT = 80
BOX_RIGHT = 480
BOX_TOP = 180
BOX_BOTTOM = 675
WALL_THICKNESS = 10

#Dropper tuning, voicelines, and timers (in seconds)
DROP_DELAY = 0.67 # time between each dropped ball
VOICELINE_CHANCE = 0.5 # 10% chance of a voiceline to appear when merging
VOICELINE_DURATION = 2.5 # 5 seconds of voiceline on screen
#ADD when dropping tier 7 it displays +67 everywhere

# SIZE MULTIPLIER ***
SIZE_MULTIPLIER = 1.0 # just a scale to test different sizes of the balls, can be changed

# the different types of balls that can be dropped into the box
BALL_TYPES = {
    1: {"name": "Tier 1", "radius": 16, "colour": (255, 238, 150), "image": "images/ball1.png", "drop_points": 1, "merge_points": 0},
    2: {"name": "Tier 2", "radius": 22, "colour": (255, 195, 130), "image": "images/ball2.png", "drop_points": 2, "merge_points": 4},
    3: {"name": "Tier 3", "radius": 30, "colour": (255, 145, 155), "image": "images/ball3.png", "drop_points": 4, "merge_points": 8},
    4: {"name": "Tier 4", "radius": 36, "colour": (160, 210, 255), "image": "images/ball4.png", "drop_points": 6, "merge_points": 16},
    5: {"name": "Tier 5", "radius": 46, "colour": (165, 240, 185), "image": "images/ball5.png", "drop_points": 8, "merge_points": 32},
    6: {"name": "Tier 6", "radius": 57, "colour": (195, 170, 230), "image": "images/ball6.png", "drop_points": 10, "merge_points": 64},
    7: {"name": "Tier 7", "radius": 67, "colour": (140, 200, 150), "image": "images/ball7.png", "drop_points": 12, "merge_points": 67},
    8: {"name": "Tier 8", "radius": 78, "colour": (110, 135, 195), "image": "images/ball8.png", "drop_points": 14, "merge_points": 256},
    9: {"name": "Tier 9", "radius": 92, "colour": (245, 175, 205), "image": "images/ball9.png", "drop_points": 16, "merge_points": 512},
    10: {"name": "Tier 10", "radius": 103, "colour": (225, 95, 115), "image": "images/ball10.png", "drop_points": 18, "merge_points": 1024},
    11: {"name": "Tier 11", "radius": 114, "colour": (255, 215, 45), "image": "images/ball11.png", "drop_points": 20, "merge_points": 2048},
}

MAX_TIER = max(BALL_TYPES.keys()) # displays the max tier of the balls that can be dropped
DROP_TIERS = [1, 2, 3, 4] # the tiers of balls that can be dropped

VOICELINES = [
    "Eyes on the board.",
    "That's clever!",
    "Whatchu' know 'bout rolling down in the deep?",
    "Alex <3 Tobin",
    "The names Brick, Brick Rick.",
    "Are you bored?",
    "Let me show you a card trick.",
    "I almost caught a vibe!",
]