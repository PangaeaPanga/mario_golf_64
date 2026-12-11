import settings, typing

from typing import Dict, List, TextIO, Any
from Options import OptionError

from BaseClasses import Region, Tutorial, ItemClassification, LocationProgressType
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, components, Type, launch_subprocess, icon_paths
from worlds.generic.Rules import add_rule

from .Items import MG64Item, MG64ItemData, item_data_table, item_table
from .Locations import MG64Location, MG64LocationData, location_data_table, location_table
from .Regions import region_data_table
from .Options import MG64Options, mg64_option_groups
from .Rules import set_rules

# Dictionaries that map each setting per player during generation
player_trophy_map = dict()
player_location_map = dict()
player_ticket_map = dict()
player_putter_map = dict()
player_tournament_map = dict()
player_logic_map = dict()

def run_client() -> None:
    from .Client import main
    launch_subprocess(main, name="Mario Golf 64 Client")

icon_paths["mg64"] = f"ap:{__name__}/assets/mg64_ap_logo.png"
components.append(Component("Mario Golf 64 Client", func=run_client, component_type=Type.CLIENT, icon="mg64"))

class MarioGolf64Settings(settings.Group):
  class EnableTracker(settings.Bool):
    """
      Whether to include the built-in Universal Tracker tab.
    """

  enable_tracker: typing.Union[EnableTracker, bool] = True

class MG64WebWorld(WebWorld):
    theme = "grass"
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up the Mario Golf 64 Archipelago client",
            "English",
            "setup_en.md",
            "setup/en",
            ["PangaeaPanga"],
        )
    ]
    option_groups = mg64_option_groups

class MG64World(World):
    """
    Mario Golf 64 is a golf simulation game for the Nintendo 64. Play as one of
    fourteen characters across six tournaments, ring shot challenges, and mini
    golf courses. Unlock characters, clubs, and courses to conquer the Mario Open.
    """

    game                 = "Mario Golf 64"
    ap_world_version     = "0.2.0"
    web                  = MG64WebWorld()
    options_dataclass    = MG64Options
    options: MG64Options
    settings: MarioGolf64Settings
    settings_key         = "mg64_options"
    data_version         = 1
    location_name_to_id  = location_table
    item_name_to_id      = item_table

    # Universal Tracker yaml-less
    ut_can_gen_without_yaml = True

    # Item creation

    def create_item(self, name: str) -> MG64Item:
        data = item_data_table[name]
        classification = data.classification

        # Classify gold trophies as progression, but deprioritized and skips balancing (only if gold trophy shuffle is on)
        if self.options.gold_trophy_shuffle.value == 1 and name == "Gold Trophy":
            classification = ItemClassification.progression_deprioritized_skip_balancing

        return MG64Item(name, classification, data.code, self.player)

    def create_filler(self) -> MG64Item:
        return self.create_item(self.get_filler_item_name())

    def get_filler_item_name(self) -> str:
        filler = ["Golf Ball", "Titleist Pro V1", "TaylorMade TP5x"]
        return self.random.choice(filler)
    
        #traps  = ["Terrible Lie Trap", "Rain Trap", "Hurricane Trap", "Fast Shot Meter Trap"]
        #pool   = filler + traps
        #return self.random.choice(pool)
    
        # Percentage of traps are filler. 20% for now
        #filler_type = self.random.randint(1, 100)
        #if filler_type > 20:
            #return self.random.choice(filler)
        #else:
            #return self.random.choice(traps)
    
    def create_trap(self) -> MG64Item:
        return self.create_item(self.get_trap_item_name())
    
    def get_trap_item_name(self) -> str:
        traps  = ["Terrible Lie Trap", "Rain Trap", "Hurricane Trap", "Fast Shot Meter Trap"]

        # Randomly select a trap based on the weighted options
        # If all traps are set to 0, set them to have equal weight
        if self.options.terrible_lie_trap_percentage == 0 and self.options.rain_trap_percentage == 0 and self.options.hurricane_trap_percentage == 0 and self.options.fast_meter_trap_percentage == 0:
            return self.random.choice(traps)
        else:
            selected_trap = self.random.choices(traps, weights=[self.options.terrible_lie_trap_percentage, self.options.rain_trap_percentage, self.options.hurricane_trap_percentage, self.options.fast_meter_trap_percentage], k=1)

            # Since this returns a list with only 1 item, we need to get the trap name this way (I think)
            return selected_trap[0]
    
    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        spoiler_handle.write("Starting tournament:             " + str(player_ticket_map.get(self.player)).replace(' Ticket', '\n'))
        if player_logic_map.get(self.player):
            spoiler_handle.write("Tournaments in logic:            " + ', '.join(player_logic_map.get(self.player)) + '\n')

    # Early generation

    def generate_early(self) -> None:
        # Universal Tracker support
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        if re_gen_passthrough and self.game in re_gen_passthrough:
            slot_data: dict[str, Any] = self.multiworld.re_gen_passthrough[self.game]
            self.options.goal.value = slot_data["goal"]
            self.options.starting_putter.value = slot_data["starting_putter"]
            self.options.trophy_amount.value = slot_data["trophy_amount"]
            self.options.trophy_count.value = slot_data["trophy_count"]
            self.options.gold_trophy_shuffle.value = slot_data["gold_trophy_shuffle"]
            self.options.ringshotsanity.value = slot_data["ringshotsanity"]
            self.options.holesanity.value = slot_data["holesanity"]
            self.options.birdiesanity.value = slot_data["birdiesanity"]
            self.options.birdiesanity_percentage.value = slot_data["birdiesanity_percentage"]
            self.options.parsanity.value = slot_data["parsanity"]
            self.options.liesanity.value = slot_data["liesanity"]
            self.options.minigolfsanity.value = slot_data["minigolfsanity"]
            self.options.versussanity.value = slot_data["versussanity"]
            self.options.wind_difficulty.value = slot_data["wind_difficulty"]
            self.options.windsanity.value = slot_data["windsanity"]
            self.options.pinsanity.value = slot_data["pinsanity"]
            self.options.gold_trophy_difficulty.value = slot_data["gold_trophy_difficulty"]

        # Check to see if a valid amount of gold trophies is set
        if self.options.trophy_count.value == 0 and self.options.goal == 1:
            raise OptionError("trophy_amount must be greater than 0 for gold_trophy goal. Please fix your YAML.")
        
        self.multiworld.push_precollected(self.create_item("Peach"))
        self.multiworld.push_precollected(self.create_item("Irons"))

        # Starting ringshot ticket
        # TODO either change logic so any ringshot ticket can be used, or not start with a ringshot ticket
        if self.options.ringshotsanity:
            self.multiworld.push_precollected(self.create_item("Toad Highlands - Ring Shot Ticket"))

        # Set tournament logic
        logic_option = self.options.limit_tournament_logic.value
        tournament_locations = [
            "Toad Tournament",
            "Koopa Cup",
            "Shy Guy International",
            "Yoshi Championship",
            "Boo Classic",
        ]
        tournaments_to_remove = []
        tournament_weights = self.options.tournament_likeliness.value

        # Determine if Mario Open should be added to the pool
        if self.options.goal == 0 or tournament_weights.get("6. Mario Open") == 0:
            tournament_weights.pop("6. Mario Open")
            
        if self.options.goal == 1:
            if tournament_weights.get("6. Mario Open") == 0:
                tournaments_to_remove.append("Mario Open")
            else:
                tournament_locations.append("Mario Open")

        # Check to see if a valid amount of gold trophies required is set
        if self.options.gold_trophy_shuffle.value == 0 and self.options.trophy_count.value > len([w for w in tournament_weights.values() if w > 0]):
            raise OptionError("trophy_count is greater than the number of tournaments with a likeliness above 0. Please fix your YAML.")

        # Calculate which courses are in the pool
        global tournament_tickets
        global tournaments_in_logic
        global trophy_locations
        global tournaments_not_in_logic
        global trophies_in_pool
        global required_courses

        indexes_to_remove = []
        tournament_tickets = []

        # Create a copy of the location data table for each player
        current_player_locations = location_data_table.copy()

        # Remove omitted tournaments from the pool (weight is set to 0). Only for disabled and required_courses_only tournament logic
        if logic_option != 1:
            for course, weight in tournament_weights.items():
                if weight == 0:
                    tournament_locations.remove(course[3:])
                    tournaments_to_remove.append(course[3:])
            for loc_name, loc_data in list(current_player_locations.items()):
                for i, val in enumerate(tournaments_to_remove):
                    if tournaments_to_remove[i] in loc_name:
                        current_player_locations.pop(loc_name)

        # Determine what courses are in logic
        if logic_option == 0:
            pool = tournament_locations
        else:
            # Remove Mario Open from the pool if the win_mario_open goal is selected
            if self.options.goal == 0 and tournament_weights.get("6. Mario Open"):
                tournament_weights.pop("6. Mario Open")

            # Select which courses are in the pool
            population = list(tournament_weights.keys())
            weights = list(tournament_weights.values())

            if self.options.number_of_tournaments.value == -1 or self.options.number_of_tournaments.value == -0: # Eventually make this only 0 instead of -1?
                self.options.number_of_tournaments.value = len([w for w in weights if w > 0])
            if self.options.gold_trophy_shuffle.value == 0:
                self.options.number_of_tournaments.value = self.options.trophy_count.value
            k = min(self.options.number_of_tournaments.value, len([w for w in weights if w > 0]))

            pool = []
            for _ in range(k):
                choice = self.multiworld.random.choices(population=population, weights=weights, k=k)[0]
                idx = population.index(choice)
                pool.append(choice[3:])
                population.pop(idx)
                weights.pop(idx)

            # Get the list of courses to remove from the pool
            for i, location in enumerate(tournament_locations):
                for j, course in enumerate(pool):
                    if pool[j] in tournament_locations[i]:
                        indexes_to_remove.append(i)
        
        # Tickets and trophies are removed only if limit_tournament_logic is required_courses_only
        if logic_option != 2:
            trophies_in_pool = [val + " - Gold Trophy" for i, val in enumerate(tournament_locations)]
            tournament_tickets = [val + " Ticket" for i, val in enumerate(tournament_locations)]
        else:
            trophies_in_pool = [val + " - Gold Trophy" for i, val in enumerate(tournament_locations) if i in indexes_to_remove]
            tournament_tickets = [val + " Ticket" for i, val in enumerate(tournament_locations) if i in indexes_to_remove]

        tournaments_in_logic = [val for i, val in enumerate(tournament_locations) if i in indexes_to_remove]
        tournaments_not_in_logic = [val for i, val in enumerate(tournament_locations) if i not in indexes_to_remove]

        # Calculate the list of required courses into a single number to send to slot data. -1 means not applicable
        if indexes_to_remove:
            required_courses = int("".join(map(str,[x + 1 for x in indexes_to_remove])))
        else:
            required_courses = 0

        # Remove locations for tournaments not in pool
        if logic_option == 2:

            # Remove locations from the pool
            for loc_name, loc_data in list(current_player_locations.items()):
                for i, val in enumerate(tournaments_not_in_logic):
                    if tournaments_not_in_logic[i] in loc_name:
                        current_player_locations.pop(loc_name)

        # Check if early short putter is enabled
        if self.options.early_short_putter.value == 1:
            self.multiworld.early_items[self.player]["Short Putter"] = 1
        elif self.options.early_short_putter.value == 2:
            self.multiworld.local_early_items[self.player]["Short Putter"] = 1

        # Liesanity
        if self.options.liesanity.value == 2:

            # Remove locations from the pool
            liesanity_remove_locations = [
                "Ball Lie - Water Hazard",
                "Ball Lie - Out Of Bounds"
            ]

            for loc_name, loc_data in list(current_player_locations.items()):
                for i, val in enumerate(liesanity_remove_locations):
                    if liesanity_remove_locations[i] in loc_name:
                        current_player_locations.pop(loc_name)

        # Calculate Birdiesanity required percentage
        global total_birdies
        total_birdies = 0

        if self.options.birdiesanity.value == 1:
            for loc_name, loc_data in list(current_player_locations.items()):
                if "Birdie Badge" in loc_name:
                    total_birdies = total_birdies + 1
            print(total_birdies)

        # Associate the correct locations and trophies for each player (needed if more than one Mario Golf YAML is in the same seed)
        player_location_map[self.player] = current_player_locations
        player_trophy_map[self.player] = trophies_in_pool

        # Starting tournament ticket
        global starting_ticket

        # Determine logic for trophy count
        if self.options.trophy_count.value != 0:
            if self.options.limit_tournament_logic.value == 0:
                starting_ticket = self.random.choice(tournament_tickets)
            else:
                starting_ticket = self.random.choice(tournaments_in_logic) + " Ticket"
            self.multiworld.push_precollected(self.create_item(starting_ticket))

            # Remove the starting ticket from the item pool
            tournament_tickets.remove(starting_ticket)

        # This was code for when trophy_count was set to 0, it would add a Mario Open Ticket to the pool instead
        # if self.options.trophy_count.value != 0:
        #     if self.options.limit_tournament_logic.value == 0:
        #         starting_ticket = self.random.choice(tournament_tickets)
        #     else:
        #         starting_ticket = self.random.choice(tournaments_in_logic) + " Ticket"
        #     self.multiworld.push_precollected(self.create_item(starting_ticket))

        #     # Remove the starting ticket from the item pool
        #     tournament_tickets.remove(starting_ticket)

        # else:
        #     starting_ticket = "Mario Open Ticket"

        #     if not self.options.ringshotsanity:
        #         self.multiworld.push_precollected(self.create_item(starting_ticket))

        # Starting putter based on YAML option
        global putter_item

        starting_putter = getattr(self.options, "starting_putter", None)
        if starting_putter is not None:
            val = starting_putter.value if hasattr(starting_putter, "value") else int(starting_putter)
            putter_map = {0: "Short Putter", 1: "Middle Putter", 2: "Long Putter"}
            putter_item = putter_map.get(val, "Middle Putter")
            
            self.multiworld.push_precollected(self.create_item(putter_item))

        # Associate starting items for each player (needed if more than one Mario Golf YAML is in the same seed)
        player_ticket_map[self.player] = starting_ticket
        player_putter_map[self.player] = putter_item
        player_tournament_map[self.player] = tournament_tickets
        player_logic_map[self.player] = tournaments_in_logic

    # Region and location creation

    def create_regions(self) -> None:
        player = self.player
        mw     = self.multiworld
        goal   = self.options.goal.value

        # Regions are named areas of the game. Locations sit inside regions.
        # Entrances are the connections between regions — Rules.py adds
        # access_rule functions to entrances to gate them behind items.
        #
        # Step 1: Create a Region object for every region defined in Regions.py
        #         and add it to self.multiworld.regions so Archipelago can find it.
        regions: Dict[str, Region] = {}
        for name in region_data_table:
            region = Region(name, player, mw)
            regions[name] = region
            mw.regions.append(region)

        # Step 2: Connect regions to each other.
        # region.connect(dest) creates a one-way entrance from region -> dest.
        # The entrance is named "RegionName -> DestName" automatically.
        # Rules.py later calls mw.get_entrance("Menu -> Toad Tournament", player)
        # to attach an access rule to that entrance.
        for name, data in region_data_table.items():
            source = regions[name]
            for dest_name in data.connecting_regions:
                dest = regions[dest_name]
                source.connect(dest)

        # Step 3: Create Location objects and add them to their regions.
        # Each location needs: player, name, address (numeric ID), parent region.
        # Victory locations have address=None and get a locked Victory item placed on them.
        # The Victory item is what triggers goal completion when collected.

        # Get the locations in the pool for the current player
        player_locations = player_location_map.get(self.player)

        for loc_name, loc_data in list(player_locations.items()):
            if not self._location_active(loc_data):
                continue

            region = regions[loc_data.region]
            address = None if loc_data.victory else loc_data.address
            location = MG64Location(player, loc_name, address, region)

            # Exclude all locations for not required tournaments if limited_tournament_logic
            if self.options.limit_tournament_logic.value == 1:
                for i, val in enumerate(tournaments_not_in_logic):
                    if tournaments_not_in_logic[i] in loc_name:
                        location.progress_type = LocationProgressType.EXCLUDED

            # Don't create the trophy victory location if goal is not selected
            if not (goal == 0 and loc_name == "Trophy Victory - Goal"):
                region.locations.append(location)

                if loc_data.victory:
                    if goal == 0 and loc_name == "Mario Open - Gold Trophy":
                        location.place_locked_item(self.create_item("Victory"))
                    elif goal == 1 and loc_name == "Trophy Victory - Goal":
                        location.place_locked_item(self.create_item("Victory"))

            else:
                location.place_locked_item(self.create_item("Victory"))

        # If gold trophy shuffle is off, Gold Trophies are fixed rewards —
        # place them directly on their locations so they can't be randomised away.
        if not self.options.gold_trophy_shuffle.value:
            self._lock_gold_trophies(regions)

    # Checks whether a location should exist in this seed.
    # Victory locations always exist.
    # Locations with option=None are always on (e.g. birdie badges, trophies).
    # Locations with an option name (e.g. "ringshotsanity") only exist when
    # that option is enabled in the player's YAML.
    #
    # getattr(self.options, loc_data.option) fetches the option object by name,
    # then .value gives the current setting (0 or 1 for Toggles).
    def _location_active(self, loc_data: MG64LocationData) -> bool:
        if loc_data.victory:
            return True
        if loc_data.option is None:
            return True
        return bool(getattr(self.options, loc_data.option).value)

    # When gold_trophy_shuffle is disabled, Gold Trophies are not randomised.
    # place_locked_item() puts an item directly on a location, preventing
    # Archipelago from placing anything else there.
    def _lock_gold_trophies(self, regions: Dict[str, Region]) -> None:

        # Get the trophies in the pool for the current player
        current_player_trophies = player_trophy_map.get(self.player)
        
        for loc_name in current_player_trophies:
            loc = self.multiworld.get_location(loc_name, self.player)
            if loc is not None:
                loc.place_locked_item(self.create_item("Gold Trophy"))

    # Item pool

    def create_items(self) -> None:
        pool: List[MG64Item] = []

        pool += [self.create_item(name) for name in player_tournament_map.get(self.player)]

        #pool += [self.create_item(name) for name in [
            #"Toad Tournament Ticket",
            #"Koopa Cup Ticket",
            #"Shy Guy International Ticket",
            #"Yoshi Championship Ticket",
            #"Boo Classic Ticket",
        #]]

        # Set the number of tournament tickets in the pool based on YAML setting
        #if self.options.limit_tournament_logic.value == 2:
            #pool = self.random.sample(pool, self.options.trophy_count.value)

        # if self.options.trophy_count.value == 0:
        #     pool.append(self.create_item("Mario Open Ticket"))

        if self.options.ringshotsanity:
            pool += [self.create_item(name) for name in [
                #"Toad Highlands - Ring Shot Ticket",
                "Koopa Park - Ring Shot Ticket",
                "Shy Guy Desert - Ring Shot Ticket",
                "Yoshi's Island - Ring Shot Ticket",
                "Boo Valley - Ring Shot Ticket",
                "Mario's Star - Ring Shot Ticket",
            ]]

        # if self.options.minigolfsanity:
        #     pool += [self.create_item(name) for name in [
        #         "Luigi's Garden Ticket",
        #         "Peach's Castle Ticket",
        #     ]]

        # Characters and club abilities are always shuffled.
        character_and_club_items = [
                    "Maple",
                    "Metal Mario",
                    "Power Shot",
                    "Approach Shot",
                    "Woods",
                    "Wedges",
                    "Short Putter",
                    "Middle Putter",
                    "Long Putter",
                ]
        
        pool += [self.create_item(name) for name in character_and_club_items if name != player_putter_map.get(self.player)] # Make sure to remove the starting putter from the pool.

        # Gold Trophies only enter the pool when trophy shuffle is on.
        if self.options.gold_trophy_shuffle.value:

            # Check to see if the amount of required trophies is less than the total amount in the pool
            if self.options.trophy_amount.value < self.options.trophy_count.value:
                raise OptionError("trophy_amount is less than trophy_count. Please fix your YAML.")
            
            pool += [self.create_item("Gold Trophy") for _ in range(self.options.trophy_amount.value)]

        # There are 5 main tournaments, each awarding one Gold Trophy.
        # Check to see if a valid amount of trophies are required
        elif self.options.trophy_count.value > 5:
            raise OptionError("trophy_count is greater than 5 when gold_trophy_shuffle is disabled. Please fix your YAML.")

        # Add extra progression items to the pool
        extra_items = self.options.extra_items.value

        for item_name in character_and_club_items:
            num_items = extra_items.get(item_name)
            pool += [self.create_item(item_name) for _ in range(num_items)]

        # Add the pool to the multiworld item list.
        self.multiworld.itempool += pool

        # Count how many locations still have no item placed on them.
        # Subtract the pool size to find how many filler items we need.
        # max(0, ...) prevents negative filler counts if something was over-placed.
        unfilled = sum(
            1 for loc in self.multiworld.get_locations(self.player)
            if not loc.item
        )

        # Set the number of traps to include in the pool
        trap_count = max(0, int((self.options.trap_fill_percentage * 0.01) * unfilled))

        for _ in range(trap_count):
            self.multiworld.itempool.append(self.create_trap())

        # Set the new unfilled amount after traps have been added
        unfilled -= trap_count
        filler_count = max(0, unfilled - len(pool))

        for _ in range(filler_count):
            self.multiworld.itempool.append(self.create_filler())

    # Rules

    def set_rules(self) -> None:
        set_rules(self)

        # If tournament logic is set to limited, make the trophies not in logic unreachable
        # For now, this is achieved by making them require a Mario Open Ticket
        if self.options.limit_tournament_logic.value == 1:
            for i, val in enumerate(tournaments_not_in_logic):
                add_rule(self.multiworld.get_location(tournaments_not_in_logic[i] + " - Gold Trophy", self.player),
                    lambda state: state.has("Mario Open Ticket", self.player))

    # Slot data
    @staticmethod
    def interpret_slot_data(slot_data: dict[str, Any]) -> dict[str, Any]:
        return slot_data

    def fill_slot_data(self) -> Dict:

        # Calculate death_link depending on if either receive or send is enabled.
        if self.options.receive_death_link.value or self.options.death_link_on_bad_shot.value or self.options.death_link_on_bad_shot.value:
            death_link = 1
        else:
            death_link = 0

        return {
            "goal":                    self.options.goal.value,
            "starting_putter":         self.options.starting_putter.value,
            "trophy_amount":           self.options.trophy_amount.value,
            "trophy_count":            self.options.trophy_count.value,
            "gold_trophy_shuffle":     self.options.gold_trophy_shuffle.value,
            "ringshotsanity":          self.options.ringshotsanity.value,
            "holesanity":              self.options.holesanity.value,
            "birdiesanity":            self.options.birdiesanity.value,
            "birdiesanity_total":      total_birdies,
            "birdiesanity_percentage": self.options.birdiesanity_percentage.value,
            "parsanity":               self.options.parsanity.value,
            "liesanity":               self.options.liesanity.value,
            "minigolfsanity":          self.options.minigolfsanity.value,
            "versussanity":            self.options.versussanity.value,
            "wind_difficulty":         self.options.wind_difficulty.value,
            "windsanity":              self.options.windsanity.value,
            "pinsanity":               self.options.pinsanity.value,
            "gold_trophy_difficulty":  self.options.gold_trophy_difficulty.value,
            "required_courses":        required_courses,
            "starting_ticket":         starting_ticket,
            "death_link":              death_link, # self.options.death_link.value,
            "receive_death_link":      self.options.receive_death_link.value,
            "death_link_on_bad_shot":  self.options.death_link_on_bad_shot.value,
            "death_link_on_bogey":     self.options.death_link_on_bogey.value,
            "seed":                    str(self.multiworld.seed_name),
        }