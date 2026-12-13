from dataclasses import dataclass
from Options import Choice, Toggle, Range, DeathLink, PerGameCommonOptions, StartInventoryPool, OptionCounter, OptionGroup
from schema import Schema

class LimitTournamentLogic(Choice):
    """Sets how the item pool is distributed within tournament courses.

    disabled: Progression items may appear in any course.
    limited: Progression items will only appear in required courses (except Gold Trophies if gold_trophy_shuffle is disabled).
    required_courses_only: Courses that are not required will be completely removed from the item pool."""
    display_name = "Limit Tournament Logic"
    option_disabled = 0
    option_limited = 1
    option_required_courses_only = 2
    default = 0

class StartingPutter(Choice):
    """Which putter distance you start with.

    short_putter:  30ft (requires accurate shots to green)
    middle_putter: 100ft (best middle-ground starter)
    long_putter:   200ft (requires accurate power)"""
    display_name = "Starting Putter"
    option_short_putter  = 0
    option_middle_putter = 1
    option_long_putter   = 2
    default = 1

class EarlyShortPutter(Choice):
    """Force a Short Putter item to appear early in the seed.
    
    This setting has no effect if already starting with a short putter."""
    display_name = "Early Short Putter"
    option_disabled = 0
    option_enabled  = 1
    option_enabled_local_only = 2
    default = 0

class ExtraItems(OptionCounter):
    """This determines how many extra of each individual item are added to the item pool."""
   
    display_name = "Number of Extra Items"
    schema = Schema({
        "Maple": int,
        "Metal Mario": int,
        "Power Shot": int,
        "Approach Shot": int,
        "Woods": int,
        "Wedges": int,
        "Short Putter": int,
        "Middle Putter": int,
        "Long Putter": int,
    })
    min = 0
    default = {
        "Maple": 0,
        "Metal Mario": 0,
        "Power Shot": 0,
        "Approach Shot": 0,
        "Woods": 0,
        "Wedges": 0,
        "Short Putter": 0,
        "Middle Putter": 0,
        "Long Putter": 0,
    }

class Goal(Choice):
    """This determines the victory condition/goal of the game.

    win_mario_open: Reach the winning score set in gold_trophy_difficulty for Mario Open.
    gold_trophies: Collect the number of trophies set in trophy_count."""
    display_name = "Goal"
    option_win_mario_open = 0
    option_gold_trophies = 1
    default = 0

class GoldTrophyShuffle(Toggle):
    """This determines how Gold Trophies are placed in the multiworld item pool. It also affects how trophy_amount and trophy_count work.

    When disabled, Gold Trophies are collected by reaching the winning score set in gold_trophy_difficulty for each tournament.
    When enabled, Gold Trophies from all main tournaments (except Mario Open) can instead be placed anywhere in the item pool."""
    display_name = "Shuffle Gold Trophies"
    default = 0

class TrophyAmount(Range):
    """Total number of Gold Trophies in the pool.

    This option only works if gold_trophy_shuffle is enabled. Otherwise, the total number of gold trophies in the pool is automatically set to 5 (6 if Mario Open likeness is greater than 0)."""
    display_name = "Amount of Trophies"
    range_start = 1
    range_end = 200
    default = 5

class TrophyCount(Range):
    """Required trophy amount. This setting does one of two things depending on which goal is selected.

    win_mario_open: Number of Gold Trophies required to access Mario Open.
    gold_trophies: Sets the amount of gold trophies required to goal. trophy_count must be less than or equal to trophy_amount for this option.
    
    If gold_trophy_shuffle is disabled, the maximum value is 5 (6 if Mario Open likeness is greater than 0 and goal is set to gold_trophies).
    If gold_trophy_shuffle is enabled, the maximum value is 200."""
    display_name = "Required Trophies"
    range_start = 1
    range_end = 200
    default = 2

class GoldTrophyDifficulty(Range):
    """Score required to earn a Gold Trophy in each tournament. Note that this number is negative. Some examples are listed below.
    -4 (14 pars + 4 birdies)
    -18 (0 pars + 18 birdies)
    -22 (4 eagles + 14 birdies)
    -30 (12 eagles + 6 birdies)"""
    display_name = "Gold Trophy Score Requirement"
    range_start = -30
    range_end = -1
    default = -4

class NumberOfTournaments(Range):
    """Number of required tournaments to include in the pool when gold_trophy_shuffle is enabled. If win_mario_open is selected, the maximum value is 5.
    
    This option only works for limited and required_courses_only tournament logic.
    If gold_trophy_shuffle is disabled, this value is automatically set equal to trophy_count.

    Which tournaments that get included is determined by the option below (likeliness). Make sure that this value does not exceed the number of tournaments with a likeliness greater than 0.
    Set this to 0 or -1 if you want all tournaments (it will auto-calculate the maximum amount of tournaments based on the likeliness values set)."""
    display_name = "Number of Tournaments"
    range_start = -1
    range_end = 6
    default = -1

class TournamentLikeliness(OptionCounter):
    """Likeliness of each tournament to be included in the pool. Each number can go as high as you want (kind of). The greater the number, the more likely that tournament will be selected.

    If goal is set to win_mario_open, then Mario Open likeliness will be ignored.
    If goal is set to gold_trophies, you can add Mario Open to the pool by setting the likeliness to be greater than 0 here. Note that this also adds an additional Gold Trophy to the pool if gold_trophy_shuffle is disabled.

    If gold_trophy_shuffle is disabled, make sure that the number of tournaments in the pool is greater than or equal to trophy_count.
    
    For disabled tournament logic, any tournament set to 0 will be removed from the pool completely.
    For both limited and required_courses_only, this determines which tournaments will likely be selected as required to win."""
   
    display_name = "Likeliness of Tournaments"
    # all keys must be present and values must be integers >= 0
    schema = Schema({
        "1. Toad Tournament": int,
        "2. Koopa Cup": int,
        "3. Shy Guy International": int,
        "4. Yoshi Championship": int,
        "5. Boo Classic": int,
        "6. Mario Open": int,
    })
    min = 0
    default = {
        "1. Toad Tournament": 1,
        "2. Koopa Cup": 1,
        "3. Shy Guy International": 1,
        "4. Yoshi Championship": 1,
        "5. Boo Classic": 1,
        "6. Mario Open": 0,
    }

class CourseDifficulty(Choice):
    """Determines the club threshold for getting certain scores on each hole.
    difficult may require you to re-roll wind RNG multiple times.

    NOT YET IMPLEMENTED — enabling this option has no effect."""
    display_name = "Course Difficulty (Coming Soon)"
    option_basic = 0
    option_advanced = 1
    option_difficult = 2
    default = 0

class WindDifficulty(Range):
    """Maximum wind speed per hole."""
    display_name = "Wind Difficulty"
    range_start = 0
    range_end = 21
    default = 10

class Birdiesanity(Toggle):
    """Add a location for achieving birdie on every tournament hole."""
    display_name = "Birdie Sanity"
    default = 0

class BirdiesanityPercentage(Range):
    """Percentage of required birdies (floored). Once this threshold is met, the remaining birdiesanity locations are automatically sent.
    
    This setting only works if birdiesanity is enabled."""
    display_name = "Required Birdie Badge Percentage"
    range_start = 1
    range_end = 100
    default = 100

class Parsanity(Toggle):
    """Add a location for achieving par on every tournament hole."""
    display_name = "Par Sanity"
    default = 1

class Holesanity(Toggle):
    """Add a location for every individual tournament hole completion."""
    display_name = "Hole Sanity"
    default = 0

class Ringshotsanity(Toggle):
    """Add a location for every Ring Shot challenge.

    Toad Highlands - Ring Shot Ticket is added as a starting item by default when enabled."""
    display_name = "Ring Shot Sanity"
    default = 0

class Liesanity(Choice):
    """Add a location for every ball lie.

    Useful for creating extra locations in Sphere 1."""
    display_name = "Lie Sanity"
    option_disabled = 0
    option_enabled  = 1
    option_enabled_no_water_or_oob = 2
    default = 0

class Windsanity(Toggle):
    """Wind speed and direction changes after every shot."""
    display_name = "Wind Sanity"
    default = 0

class Pinsanity(Toggle):
    """Pin location changes after every shot. This includes putting."""
    display_name = "Pin Sanity"
    default = 0

class Minigolfsanity(Toggle):
    """Add a location for every Mini Golf hole completion.

    NOT YET IMPLEMENTED — enabling this option has no effect."""
    display_name = "Mini Golf Sanity (Coming Soon)"
    default = 0

class Versussanity(Toggle):
    """Add a location for every Character Match victory.

    NOT YET IMPLEMENTED — enabling this option has no effect."""
    display_name = "Versus Sanity (Coming Soon)"
    default = 0

class Clubsanity(Toggle):
    """Individual clubs will be added to the item pool.

    NOT YET IMPLEMENTED — enabling this option has no effect."""
    display_name = "Club Sanity (Coming Soon)"
    default = 0

class Charactersanity(Toggle):
    """Characters will be added to the item pool.
    Maple and Metal Mario are already added by default.

    NOT YET IMPLEMENTED — enabling this option has no effect."""
    display_name = "Club Sanity (Coming Soon)"
    default = 0

class ReceiveDeath(Toggle):
    """Receive a death link when someone else in the multiworld dies (your next shot will be a forced whiff)."""
    display_name = "Receive Death Link"
    default = 0

class DeathOnBadShot(Toggle):
    """Send a death link when a shot is hit into the water or out-of-bounds."""
    display_name = "Send Death Link on Bad Shot"
    default = 0

class DeathOnBogey(Toggle):
    """Send a death link when scoring a bogey or worse on a hole."""
    display_name = "Send Death Link on Bogey or Worse"
    default = 0

class TrapFillPercentage(Range):
    """Replace a percentage of junk items in the item pool with random traps.
    
    Percentages for each individual trap type are listed below. Setting all traps to 0 makes it an equal likelihood to receive any trap."""
    display_name = "Trap Fill Percentage"
    range_start = 0
    range_end = 100
    default = 5

class TerribleLieTrapPercentage(Range):
    """Likelihood of receiving a terrible lie trap."""
    display_name = "Terrible Lie Trap Weight"
    range_start = 0
    range_end = 100
    default = 0

class RainTrapPercentage(Range):
    """Likelihood of receiving a rain trap."""
    display_name = "Rain Trap Weight"
    range_start = 0
    range_end = 100
    default = 0

class HurricaneTrapPercentage(Range):
    """Likelihood of receiving a hurricane trap."""
    display_name = "Hurricane Trap Weight"
    range_start = 0
    range_end = 100
    default = 0

class FastMeterTrapPercentage(Range):
    """Likelihood of receiving a Fast Shot Meter Trap."""
    display_name = "Fast Meter Trap Weight"
    range_start = 0
    range_end = 100
    default = 0

mg64_option_groups = [
    OptionGroup("Goal Options", [
        Goal,
        GoldTrophyShuffle,
        TrophyAmount,
        TrophyCount,
    ]),
    OptionGroup("Logic", [
        GoldTrophyDifficulty,
        LimitTournamentLogic,
        NumberOfTournaments,
        TournamentLikeliness,
        WindDifficulty,
        Windsanity,
        Pinsanity,
    ]),
    OptionGroup("Item Options", [
        StartingPutter,
        EarlyShortPutter,
        ExtraItems,
    ]),
    OptionGroup("Location Options", [
        Birdiesanity,
        BirdiesanityPercentage,
        Parsanity,
        Holesanity,
        Ringshotsanity,
        Liesanity,
    ]),
    OptionGroup("Death Link Options", [
        ReceiveDeath,
        DeathOnBadShot,
        DeathOnBogey,
    ]),
    OptionGroup("Traps", [
        TrapFillPercentage,
        TerribleLieTrapPercentage,
        RainTrapPercentage,
        HurricaneTrapPercentage,
        FastMeterTrapPercentage,
    ]),
    OptionGroup("Not Yet Implemented", [
        CourseDifficulty,
        Minigolfsanity,
        Clubsanity,
        Charactersanity,
        Versussanity,
    ]),
]

@dataclass
class MG64Options(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool
    goal: Goal
    gold_trophy_shuffle: GoldTrophyShuffle
    trophy_amount: TrophyAmount
    trophy_count: TrophyCount
    gold_trophy_difficulty: GoldTrophyDifficulty
    limit_tournament_logic: LimitTournamentLogic
    number_of_tournaments: NumberOfTournaments
    tournament_likeliness: TournamentLikeliness
    wind_difficulty: WindDifficulty
    windsanity: Windsanity
    pinsanity: Pinsanity
    starting_putter: StartingPutter
    early_short_putter: EarlyShortPutter
    extra_items: ExtraItems
    birdiesanity: Birdiesanity
    birdiesanity_percentage: BirdiesanityPercentage
    parsanity: Parsanity
    holesanity: Holesanity
    ringshotsanity: Ringshotsanity
    liesanity: Liesanity
    # death_link: DeathLink
    receive_death_link: ReceiveDeath
    death_link_on_bad_shot: DeathOnBadShot
    death_link_on_bogey: DeathOnBogey
    trap_fill_percentage: TrapFillPercentage
    terrible_lie_trap_percentage: TerribleLieTrapPercentage
    rain_trap_percentage: RainTrapPercentage
    hurricane_trap_percentage: HurricaneTrapPercentage
    fast_meter_trap_percentage: FastMeterTrapPercentage
    course_difficulty: CourseDifficulty
    minigolfsanity: Minigolfsanity
    clubsanity: Clubsanity
    charactersanity: Charactersanity
    versussanity: Versussanity