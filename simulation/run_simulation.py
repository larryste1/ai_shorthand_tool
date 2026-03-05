#!/usr/bin/env python3
"""
5-Year Codebase Evolution Simulation - Main Runner

This script executes the full simulation:
1. Creates Star Trader base codebase
2. Simulates 5 years of evolution
3. Collects metrics at each phase
4. Generates comprehensive report

Evidence-based. No AI hype. Just data.
"""

import os
import sys
import time
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'ai_shorthand_tool'))

from measurement_framework import (
    SimulationMetrics, FeatureMetric, BugMetric,
    CodebaseState, DeveloperExperience, calculate_roi
)


class CodebaseEvolutionSimulator:
    """Execute the 5-year codebase evolution simulation."""

    def __init__(self, output_dir: str = "simulation_output"):
        self.output_dir = Path(output_dir)
        self.codebase_dir = self.output_dir / "star_trader"
        self.metrics = SimulationMetrics(str(self.output_dir / "simulation.db"))
        self.year_data: Dict[int, Dict] = {}

        # Create output directories
        self.output_dir.mkdir(exist_ok=True)

    def create_base_codebase(self, year: int = 1) -> int:
        """
        Create Star Trader base codebase.

        Year 1: ~5,000 LOC
        Year 2: ~25,000 LOC
        Year 3: ~50,000 LOC
        Year 4: ~85,000 LOC
        Year 5: ~100,000 LOC

        Returns: Total lines of code
        """
        print(f"\n📁 Creating Year {year} codebase...")

        # Clean previous
        if self.codebase_dir.exists():
            shutil.rmtree(self.codebase_dir)

        self.codebase_dir.mkdir(parents=True)

        # Create base structure
        modules = {
            'main.py': self._generate_main_py(year),
            'gamestate.py': self._generate_gamestate_py(year),
            'economy.py': self._generate_economy_py(year),
            'combat.py': self._generate_combat_py(year),
            'ui.py': self._generate_ui_py(year),
        }

        total_loc = 0
        for filename, content in modules.items():
            filepath = self.codebase_dir / filename
            filepath.write_text(content)
            loc = len(content.split('\n'))
            total_loc += loc
            print(f"   Created {filename}: {loc} LOC")

        # Add more files for later years
        if year >= 2:
            extra_modules = {
                'multiplayer.py': self._generate_multiplayer_py(year),
                'database.py': self._generate_database_py(year),
                'ai_opponents.py': self._generate_ai_opponents_py(year),
            }
            for filename, content in extra_modules.items():
                filepath = self.codebase_dir / filename
                filepath.write_text(content)
                loc = len(content.split('\n'))
                total_loc += loc
                print(f"   Created {filename}: {loc} LOC")

        if year >= 3:
            extra_modules = {
                'plugin_system.py': self._generate_plugin_system_py(year),
                'api_v2.py': self._generate_api_v2_py(year),
                'cross_platform.py': self._generate_cross_platform_py(year),
            }
            for filename, content in extra_modules.items():
                filepath = self.codebase_dir / filename
                filepath.write_text(content)
                loc = len(content.split('\n'))
                total_loc += loc
                print(f"   Created {filename}: {loc} LOC")

        print(f"   Total Year {year} LOC: {total_loc:,}")
        return total_loc

    def _generate_main_py(self, year: int) -> str:
        """Generate main.py with year-appropriate complexity."""
        base = '''"""
Star Trader - Main Game Loop
Year: {year}
"""

import sys
import time
from typing import Optional, Dict, List
from dataclasses import dataclass

from gamestate import GameState, Player, Ship
from economy import Economy, Market, Commodity
from combat import CombatSystem, Battle
from ui import GameUI, UIState


@dataclass
class GameConfig:
    """Game configuration."""
    title: str = "Star Trader"
    version: str = "{year}.0.0"
    debug_mode: bool = False
    auto_save: bool = True
    save_interval_seconds: int = 300


class StarTraderGame:
    """Main game class."""

    def __init__(self, config: GameConfig = None):
        self.config = config or GameConfig()
        self.game_state = GameState()
        self.economy = Economy()
        self.combat = CombatSystem()
        self.ui = GameUI()
        self.running = False
        self.last_save_time = time.time()

    def initialize(self) -> bool:
        """Initialize game systems."""
        print(f"Initializing {self.config.title} v{self.config.version}...")

        # Initialize game state
        if not self.game_state.initialize():
            print("Failed to initialize game state")
            return False

        # Initialize economy
        self.economy.initialize(num_markets=10)

        # Initialize UI
        self.ui.initialize()

        print("Initialization complete")
        return True

    def run(self):
        """Main game loop."""
        self.running = True

        while self.running:
            # Process input
            self._process_input()

            # Update game state
            self._update()

            # Render
            self._render()

            # Auto-save
            if self.config.auto_save:
                self._check_auto_save()

            # Frame timing
            time.sleep(1/60)  # 60 FPS

    def _process_input(self):
        """Process user input."""
        events = self.ui.get_events()

        for event in events:
            if event.type == "QUIT":
                self.running = False
            elif event.type == "KEYDOWN":
                self._handle_key_event(event)
            elif event.type == "MOUSECLICK":
                self._handle_mouse_event(event)

    def _update(self):
        """Update game state."""
        # Update economy
        self.economy.update_prices()

        # Update missions
        self.game_state.update_missions()

        # Check win/lose conditions
        self._check_game_end_conditions()

    def _render(self):
        """Render game state."""
        self.ui.render(self.game_state)

    def _check_auto_save(self):
        """Check if auto-save is needed."""
        current_time = time.time()
        if current_time - self.last_save_time > self.config.save_interval_seconds:
            self.save_game()
            self.last_save_time = current_time

    def save_game(self, filename: str = None) -> bool:
        """Save game state."""
        if filename is None:
            filename = f"save_{self.game_state.player.name}_{int(time.time())}.json"

        try:
            save_data = self.game_state.to_dict()
            # In real implementation, would write to file
            print(f"Game saved: {filename}")
            return True
        except Exception as e:
            print(f"Save failed: {e}")
            return False

    def load_game(self, filename: str) -> bool:
        """Load game state."""
        try:
            # In real implementation, would read from file
            save_data = {}
            self.game_state.from_dict(save_data)
            print(f"Game loaded: {filename}")
            return True
        except Exception as e:
            print(f"Load failed: {e}")
            return False

    def _handle_key_event(self, event):
        """Handle keyboard input."""
        key = event.key

        if key == "ESCAPE":
            self.ui.show_pause_menu()
        elif key == "M":
            self.ui.show_market_screen()
        elif key == "C":
            self.ui.show_ship_screen()
        elif key == "S":
            self.save_game()
        elif key == "L":
            self.ui.show_load_screen()

    def _handle_mouse_event(self, event):
        """Handle mouse input."""
        x, y = event.pos
        button = event.button

        if button == "LEFT":
            self.ui.handle_click(x, y)
        elif button == "RIGHT":
            self.ui.handle_right_click(x, y)

    def _check_game_end_conditions(self):
        """Check for win/lose conditions."""
        player = self.game_state.player

        # Lose condition: Bankruptcy
        if player.credits < 0:
            self._trigger_game_over("bankruptcy")

        # Win condition: Reach target wealth
        if player.credits >= 1000000:
            self._trigger_victory()

    def _trigger_game_over(self, reason: str):
        """Trigger game over."""
        self.running = False
        self.ui.show_game_over(reason)

    def _trigger_victory(self):
        """Trigger victory."""
        self.running = False
        self.ui.show_victory()

    def shutdown(self):
        """Shutdown game cleanly."""
        print("Shutting down...")
        self.save_game()
        self.ui.shutdown()
        print("Shutdown complete")


def main():
    """Main entry point."""
    config = GameConfig(
        debug_mode="--debug" in sys.argv,
        auto_save=True
    )

    game = StarTraderGame(config)

    if game.initialize():
        try:
            game.run()
        finally:
            game.shutdown()
    else:
        print("Failed to initialize")
        sys.exit(1)


if __name__ == "__main__":
    main()
'''
        return base.format(year=year)

    def _generate_gamestate_py(self, year: int) -> str:
        """Generate gamestate.py."""
        return f'''"""
Game State Management
Year: {year}
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class Player:
    """Player state."""
    name: str
    credits: int = 1000
    rank: str = "Novice"
    reputation: float = 0.0
    ship_id: str = "starter_ship"
    inventory: Dict[str, int] = field(default_factory=dict)
    missions: List[str] = field(default_factory=list)
    play_time_seconds: float = 0.0

    def to_dict(self) -> dict:
        return {{
            'name': self.name,
            'credits': self.credits,
            'rank': self.rank,
            'reputation': self.reputation,
            'ship_id': self.ship_id,
            'inventory': self.inventory,
            'missions': self.missions,
            'play_time_seconds': self.play_time_seconds
        }}

    def from_dict(self, data: dict):
        self.name = data.get('name', 'Unknown')
        self.credits = data.get('credits', 1000)
        self.rank = data.get('rank', 'Novice')
        self.reputation = data.get('reputation', 0.0)
        self.ship_id = data.get('ship_id', 'starter_ship')
        self.inventory = data.get('inventory', {{}})
        self.missions = data.get('missions', [])
        self.play_time_seconds = data.get('play_time_seconds', 0.0)


@dataclass
class Ship:
    """Ship state."""
    ship_id: str
    name: str
    hull_strength: int = 100
    max_hull: int = 100
    cargo_capacity: int = 50
    fuel: int = 100
    max_fuel: int = 100
    weapons: List[dict] = field(default_factory=list)
    modules: List[str] = field(default_factory=list)

    def damage(self, amount: int):
        """Apply damage to ship."""
        self.hull_strength = max(0, self.hull_strength - amount)

    def repair(self, amount: int):
        """Repair ship."""
        self.hull_strength = min(self.max_hull, self.hull_strength + amount)

    def is_destroyed(self) -> bool:
        return self.hull_strength <= 0


@dataclass
class Mission:
    """Mission state."""
    mission_id: str
    title: str
    description: str
    reward_credits: int
    reward_reputation: float
    deadline_timestamp: float
    completed: bool = False
    failed: bool = False

    def is_expired(self) -> bool:
        return time.time() > self.deadline_timestamp and not self.completed


class GameState:
    """Central game state manager."""

    def __init__(self):
        self.player: Optional[Player] = None
        self.player_ship: Optional[Ship] = None
        self.current_location: str = "Earth"
        self.game_time: datetime = datetime.now()
        self.missions: Dict[str, Mission] = {{}}
        self.discovered_systems: List[str] = []
        self.statistics: Dict[str, float] = {{}}

    def initialize(self, player_name: str = "Commander") -> bool:
        """Initialize new game."""
        self.player = Player(name=player_name)
        self.player_ship = Ship(
            ship_id="starter_ship",
            name="Beginner's Luck",
            cargo_capacity=50
        )
        self.current_location = "Earth"
        self.discovered_systems = ["Earth"]
        self.statistics = {{
            'trades_completed': 0,
            'battles_won': 0,
            'battles_lost': 0,
            'total_credits_earned': 0,
            'distance_traveled': 0
        }}
        return True

    def to_dict(self) -> dict:
        """Serialize game state."""
        return {{
            'player': self.player.to_dict() if self.player else None,
            'player_ship': {{
                'ship_id': self.player_ship.ship_id,
                'name': self.player_ship.name,
                'hull_strength': self.player_ship.hull_strength,
                'cargo_capacity': self.player_ship.cargo_capacity,
                'fuel': self.player_ship.fuel
            }} if self.player_ship else None,
            'current_location': self.current_location,
            'game_time': self.game_time.isoformat(),
            'missions': {{k: v.__dict__ for k, v in self.missions.items()}},
            'discovered_systems': self.discovered_systems,
            'statistics': self.statistics
        }}

    def from_dict(self, data: dict):
        """Deserialize game state."""
        if data.get('player'):
            self.player = Player()
            self.player.from_dict(data['player'])

        if data.get('player_ship'):
            ship_data = data['player_ship']
            self.player_ship = Ship(
                ship_id=ship_data['ship_id'],
                name=ship_data['name'],
                hull_strength=ship_data['hull_strength'],
                cargo_capacity=ship_data['cargo_capacity'],
                fuel=ship_data['fuel']
            )

        self.current_location = data.get('current_location', 'Earth')

        if data.get('game_time'):
            self.game_time = datetime.fromisoformat(data['game_time'])

        self.discovered_systems = data.get('discovered_systems', [])
        self.statistics = data.get('statistics', {{}})

    def update_missions(self):
        """Update mission states."""
        for mission in self.missions.values():
            if mission.is_expired() and not mission.completed:
                mission.failed = True

    def add_mission(self, mission: Mission):
        """Add new mission."""
        self.missions[mission.mission_id] = mission

    def complete_mission(self, mission_id: str) -> bool:
        """Mark mission as complete."""
        if mission_id in self.missions:
            self.missions[mission_id].completed = True
            return True
        return False


import time
'''

    def _generate_economy_py(self, year: int) -> str:
        """Generate economy.py."""
        return f'''"""
Economy System - Market prices, trade, supply/demand
Year: {year}
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
import random
import math


@dataclass
class Commodity:
    """Tradeable commodity."""
    commodity_id: str
    name: str
    base_price: int
    volatility: float  # 0.0-1.0
    category: str  # basic, luxury, illegal, technology
    min_price: int = 1
    max_price: int = 10000


@dataclass
class Market:
    """Market at a location."""
    market_id: str
    location: str
    commodities: Dict[str, int]  # commodity_id -> quantity
    prices: Dict[str, int]  # commodity_id -> current_price
    supply_modifiers: Dict[str, float] = field(default_factory=dict)
    demand_modifiers: Dict[str, float] = field(default_factory=dict)

    def get_price(self, commodity_id: str) -> int:
        """Get current price for commodity."""
        if commodity_id not in self.prices:
            return 0
        return self.prices[commodity_id]

    def buy(self, commodity_id: str, quantity: int) -> int:
        """Buy commodity. Returns total cost."""
        if commodity_id not in self.commodities:
            return 0

        available = self.commodities[commodity_id]
        actual_quantity = min(quantity, available)

        if actual_quantity <= 0:
            return 0

        price = self.get_price(commodity_id)
        total_cost = price * actual_quantity

        self.commodities[commodity_id] -= actual_quantity
        self._update_price_after_trade(commodity_id, actual_quantity, is_buy=True)

        return total_cost

    def sell(self, commodity_id: str, quantity: int) -> int:
        """Sell commodity. Returns total revenue."""
        if commodity_id not in self.commodities:
            self.commodities[commodity_id] = 0

        self.commodities[commodity_id] += quantity
        self._update_price_after_trade(commodity_id, quantity, is_buy=False)

        price = self.get_price(commodity_id)
        return price * quantity

    def _update_price_after_trade(self, commodity_id: str, quantity: int, is_buy: bool):
        """Update price based on supply/demand."""
        if commodity_id not in self.prices:
            return

        current_price = self.prices[commodity_id]

        # Price changes based on trade direction
        if is_buy:
            # Buying reduces supply, increases price
            price_change = 1.0 + (quantity / 100) * 0.1
        else:
            # Selling increases supply, decreases price
            price_change = 1.0 - (quantity / 100) * 0.1

        new_price = int(current_price * price_change)
        commodity = COMMODITIES.get(commodity_id)

        if commodity:
            new_price = max(commodity.min_price, min(commodity.max_price, new_price))

        self.prices[commodity_id] = new_price


# Predefined commodities
COMMODITIES = {{
    "food": Commodity("food", "Food", 50, 0.3, "basic"),
    "water": Commodity("water", "Water", 30, 0.2, "basic"),
    "ore": Commodity("ore", "Metallic Ore", 100, 0.4, "basic"),
    "electronics": Commodity("electronics", "Electronics", 500, 0.5, "technology"),
    "medicine": Commodity("medicine", "Medicine", 800, 0.6, "technology"),
    "weapons": Commodity("weapons", "Weapons", 1000, 0.7, "illegal"),
    "drugs": Commodity("drugs", "Narcotics", 2000, 0.8, "illegal"),
    "luxury_goods": Commodity("luxury_goods", "Luxury Goods", 1500, 0.5, "luxury"),
    "precious_metals": Commodity("precious_metals", "Precious Metals", 3000, 0.4, "luxury"),
    "ai_components": Commodity("ai_components", "AI Components", 5000, 0.6, "technology"),
}}


class Economy:
    """Economy simulation system."""

    def __init__(self):
        self.markets: Dict[str, Market] = {{}}
        self.market_history: Dict[str, List[Dict]] = {{}}
        self.trade_routes: List[Tuple[str, str]] = []

    def initialize(self, num_markets: int = 10):
        """Initialize economy with markets."""
        locations = [
            "Earth", "Mars", "Moon Base Alpha", "Europa Station",
            "Titan Colony", "Asteroid Belt Hub", "Venus Orbital",
            "Mercury Mining Station", "Pluto Outpost", "Deep Space 9"
        ]

        for i in range(min(num_markets, len(locations))):
            location = locations[i]
            market = Market(
                market_id=f"market_{location.lower().replace(' ', '_')}",
                location=location,
                commodities={{}},
                prices={{}}
            )

            # Initialize with random commodities
            for comm_id, comm in COMMODITIES.items():
                market.commodities[comm_id] = random.randint(50, 500)
                market.prices[comm_id] = comm.base_price

            # Apply location-based modifiers
            self._apply_location_modifiers(market)

            self.markets[location] = market
            self.market_history[location] = []

        # Create trade routes
        location_list = list(self.markets.keys())
        for i in range(len(location_list) - 1):
            self.trade_routes.append((location_list[i], location_list[i + 1]))

    def _apply_location_modifiers(self, market: Market):
        """Apply location-based price modifiers."""
        location = market.location.lower()

        # Mining locations have cheaper ore
        if "mining" in location or "asteroid" in location:
            market.supply_modifiers["ore"] = 0.7
            market.demand_modifiers["electronics"] = 1.3

        # Agricultural locations have cheaper food
        if "earth" in location or "mars" in location:
            market.supply_modifiers["food"] = 0.8
            market.demand_modifiers["food"] = 0.9

        # Technology hubs have cheaper electronics
        if "station" in location or "orbital" in location:
            market.supply_modifiers["electronics"] = 0.85
            market.demand_modifiers["ai_components"] = 1.2

        # Apply modifiers to prices
        for comm_id in market.prices:
            supply_mod = market.supply_modifiers.get(comm_id, 1.0)
            demand_mod = market.demand_modifiers.get(comm_id, 1.0)

            base_price = COMMODITIES[comm_id].base_price
            market.prices[comm_id] = int(base_price * supply_mod * demand_mod)

    def update_prices(self):
        """Update all market prices based on simulation."""
        for market in self.markets.values():
            # Record current state for history
            self.market_history[market.location].append({{
                'prices': dict(market.prices),
                'timestamp': __import__('time').time()
            }})

            # Update prices with some randomness
            for comm_id in market.prices:
                commodity = COMMODITIES[comm_id]
                current_price = market.prices[comm_id]

                # Random fluctuation based on volatility
                change_percent = random.uniform(-commodity.volatility, commodity.volatility)
                new_price = int(current_price * (1 + change_percent))

                # Apply bounds
                new_price = max(commodity.min_price, min(commodity.max_price, new_price))
                market.prices[comm_id] = new_price

    def get_best_trade_route(self, from_location: str) -> Optional[Tuple[str, List[Dict]]]:
        """Find best trade route from location."""
        if from_location not in self.markets:
            return None

        source_market = self.markets[from_location]
        best_profit = 0
        best_destination = None
        best_trades = []

        for dest_location, dest_market in self.markets.items():
            if dest_location == from_location:
                continue

            potential_trades = []

            for comm_id in source_market.commodities:
                if comm_id not in dest_market.commodities:
                    continue

                buy_price = source_market.get_price(comm_id)
                sell_price = dest_market.get_price(comm_id)

                if sell_price > buy_price:
                    profit = sell_price - buy_price
                    potential_trades.append({{
                        'commodity_id': comm_id,
                        'buy_price': buy_price,
                        'sell_price': sell_price,
                        'profit_per_unit': profit
                    }})

            total_profit = sum(t['profit_per_unit'] for t in potential_trades)

            if total_profit > best_profit:
                best_profit = total_profit
                best_destination = dest_location
                best_trades = potential_trades

        if best_destination:
            return (best_destination, best_trades)
        return None


import time
'''

    def _generate_combat_py(self, year: int) -> str:
        """Generate combat.py."""
        return f'''"""
Combat System - Space battles, tactics
Year: {year}
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
import random


@dataclass
class Weapon:
    """Ship weapon."""
    weapon_id: str
    name: str
    damage: int
    accuracy: float  # 0.0-1.0
    range: int
    fire_rate: int  # shots per turn

    def fire(self, target_accuracy_modifier: float = 1.0) -> Dict:
        """Fire weapon. Returns hit/miss and damage."""
        hit_chance = self.accuracy * target_accuracy_modifier
        is_hit = random.random() < hit_chance

        if is_hit:
            # Damage variance ±20%
            variance = random.uniform(0.8, 1.2)
            actual_damage = int(self.damage * variance)
        else:
            actual_damage = 0

        return {{
            'hit': is_hit,
            'damage': actual_damage,
            'weapon': self.name
        }}


@dataclass
class BattleShip:
    """Ship in battle."""
    ship_id: str
    name: str
    hull: int
    max_hull: int
    shields: int
    max_shields: int
    weapons: List[Weapon] = field(default_factory=list)
    speed: int = 10
    evasion: float = 0.5

    def take_damage(self, amount: int):
        """Apply damage (shields absorb first)."""
        shield_damage = min(self.shields, amount)
        hull_damage = amount - shield_damage

        self.shields = max(0, self.shields - shield_damage)
        self.hull = max(0, self.hull - hull_damage)

    def is_destroyed(self) -> bool:
        return self.hull <= 0

    def recharge_shields(self, amount: int):
        """Recharge shields."""
        self.shields = min(self.max_shields, self.shields + amount)


@dataclass
class Battle:
    """Active battle state."""
    battle_id: str
    player_ship: BattleShip
    enemy_ships: List[BattleShip]
    turn: int = 1
    player_won: bool = False
    battle_ended: bool = False
    battle_log: List[str] = field(default_factory=list)

    def player_turn(self, target_index: int, weapon_index: int) -> Dict:
        """Execute player turn."""
        if target_index >= len(self.enemy_ships):
            return {{'error': 'Invalid target'}}

        target = self.enemy_ships[target_index]
        weapon = self.player_ship.weapons[weapon_index] if weapon_index < len(self.player_ship.weapons) else None

        if not weapon:
            return {{'error': 'Invalid weapon'}}

        # Calculate hit chance based on target evasion
        hit_chance = weapon.accuracy * (1 - target.evasion)
        result = weapon.fire(target.evasion)

        if result['hit']:
            target.take_damage(result['damage'])
            self.battle_log.append(
                f"Turn {{self.turn}}: {{weapon.name}} hits {{target.name}} for {{result['damage']}} damage"
            )
        else:
            self.battle_log.append(
                f"Turn {{self.turn}}: {{weapon.name}} misses {{target.name}}"
            )

        # Check if enemy destroyed
        if target.is_destroyed():
            self.enemy_ships.pop(target_index)
            self.battle_log.append(f"{{target.name}} destroyed!")

        return result

    def enemy_turn(self) -> List[Dict]:
        """Execute enemy turn."""
        results = []

        for enemy in self.enemy_ships:
            if not enemy.weapons:
                continue

            # Enemy fires random weapon at player
            weapon = random.choice(enemy.weapons)
            result = weapon.fire(1 - self.player_ship.evasion)

            if result['hit']:
                self.player_ship.take_damage(result['damage'])
                self.battle_log.append(
                    f"Turn {{self.turn}}: {{enemy.name}}'s {{weapon.name}} hits player for {{result['damage']}} damage"
                )
            else:
                self.battle_log.append(
                    f"Turn {{self.turn}}: {{enemy.name}}'s {{weapon.name}} misses player"
                )

            results.append(result)

        return results

    def check_battle_end(self) -> bool:
        """Check if battle should end."""
        # Player wins if all enemies destroyed
        if len(self.enemy_ships) == 0:
            self.battle_ended = True
            self.player_won = True
            self.battle_log.append("Battle won! All enemies destroyed.")
            return True

        # Player loses if ship destroyed
        if self.player_ship.is_destroyed():
            self.battle_ended = True
            self.player_won = False
            self.battle_log.append("Battle lost! Ship destroyed.")
            return True

        return False

    def next_turn(self):
        """Advance to next turn."""
        self.turn += 1


class CombatSystem:
    """Combat simulation system."""

    def __init__(self):
        self.active_battles: Dict[str, Battle] = {{}}
        self.battle_history: List[Battle] = []

    def create_battle(
        self,
        player_ship: BattleShip,
        enemy_ships: List[BattleShip],
        battle_id: str = None
    ) -> Battle:
        """Create new battle."""
        import time
        if battle_id is None:
            battle_id = f"battle_{{int(time.time())}}"

        battle = Battle(
            battle_id=battle_id,
            player_ship=player_ship,
            enemy_ships=enemy_ships
        )

        self.active_battles[battle_id] = battle
        return battle

    def resolve_battle_auto(self, battle_id: str) -> Battle:
        """Auto-resolve battle (for quick combat)."""
        if battle_id not in self.active_battles:
            raise ValueError(f"Battle {{battle_id}} not found")

        battle = self.active_battles[battle_id]

        while not battle.battle_ended and battle.turn <= 20:
            # Player fires best weapon at random target
            if battle.player_ship.weapons and battle.enemy_ships:
                target_idx = random.randint(0, len(battle.enemy_ships) - 1)
                weapon_idx = 0
                battle.player_turn(target_idx, weapon_idx)

            # Enemy turn
            if not battle.battle_ended:
                battle.enemy_turn()

            # Check end conditions
            battle.check_battle_end()

            if not battle.battle_ended:
                battle.next_turn()

        # Move to history
        self.battle_history.append(battle)
        del self.active_battles[battle_id]

        return battle

    def get_battle_rewards(self, battle: Battle) -> Dict:
        """Calculate battle rewards."""
        if not battle.player_won:
            return {{'credits': 0, 'reputation': 0, 'loot': []}}

        # Base rewards
        credits = 0
        reputation = 0.0
        loot = []

        for enemy in battle.enemy_ships:
            # Would be destroyed, but we calculate what they would have dropped
            credits += random.randint(100, 500)
            reputation += 0.1

            # Chance of loot
            if random.random() < 0.3:
                loot.append({{
                    'type': 'cargo',
                    'quantity': random.randint(5, 20)
                }})

        return {{
            'credits': credits,
            'reputation': reputation,
            'loot': loot
        }}
'''

    def _generate_ui_py(self, year: int) -> str:
        """Generate ui.py."""
        return f'''"""
User Interface System
Year: {year}
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class UIState(Enum):
    """UI states."""
    MAIN_MENU = "main_menu"
    GAME = "game"
    MARKET = "market"
    SHIP = "ship"
    COMBAT = "combat"
    PAUSE = "pause"
    GAME_OVER = "game_over"
    VICTORY = "victory"


@dataclass
class UIEvent:
    """UI event."""
    event_type: str
    data: Any = None
    x: int = 0
    y: int = 0
    key: str = ""
    button: str = ""


class GameUI:
    """Game user interface."""

    def __init__(self):
        self.current_state = UIState.MAIN_MENU
        self.screen_width = 1024
        self.screen_height = 768
        self.ui_elements: Dict[str, Dict] = {{}}
        self.event_queue: List[UIEvent] = []
        self.initialized = False

    def initialize(self) -> bool:
        """Initialize UI system."""
        print("Initializing UI...")
        self.initialized = True
        self._setup_main_menu()
        return True

    def shutdown(self):
        """Shutdown UI."""
        print("Shutting down UI...")
        self.initialized = False
        self.ui_elements.clear()

    def render(self, game_state):
        """Render current UI state."""
        if not self.initialized:
            return

        if self.current_state == UIState.MAIN_MENU:
            self._render_main_menu()
        elif self.current_state == UIState.GAME:
            self._render_game(game_state)
        elif self.current_state == UIState.MARKET:
            self._render_market(game_state)
        elif self.current_state == UIState.SHIP:
            self._render_ship(game_state)
        elif self.current_state == UIState.COMBAT:
            self._render_combat(game_state)
        elif self.current_state == UIState.PAUSE:
            self._render_pause_menu()
        elif self.current_state == UIState.GAME_OVER:
            self._render_game_over()
        elif self.current_state == UIState.VICTORY:
            self._render_victory()

    def get_events(self) -> List[UIEvent]:
        """Get pending events."""
        events = self.event_queue.copy()
        self.event_queue.clear()
        return events

    def handle_click(self, x: int, y: int):
        """Handle mouse click."""
        event = UIEvent(event_type="MOUSECLICK", x=x, y=y, button="LEFT")
        self.event_queue.append(event)

        # Check UI element clicks
        for name, element in self.ui_elements.items():
            if self._point_in_rect(x, y, element.get('rect', (0, 0, 0, 0))):
                if element.get('clickable', False):
                    self._trigger_element(name)

    def handle_right_click(self, x: int, y: int):
        """Handle right mouse click."""
        event = UIEvent(event_type="MOUSECLICK", x=x, y=y, button="RIGHT")
        self.event_queue.append(event)

    def show_main_menu(self):
        """Show main menu."""
        self.current_state = UIState.MAIN_MENU
        self._setup_main_menu()

    def show_market_screen(self):
        """Show market screen."""
        self.current_state = UIState.MARKET

    def show_ship_screen(self):
        """Show ship screen."""
        self.current_state = UIState.SHIP

    def show_pause_menu(self):
        """Show pause menu."""
        self.current_state = UIState.PAUSE
        self._setup_pause_menu()

    def show_load_screen(self):
        """Show load game screen."""
        self.current_state = UIState.MAIN_MENU
        # Would show file browser in real implementation

    def show_game_over(self, reason: str = ""):
        """Show game over screen."""
        self.current_state = UIState.GAME_OVER

    def show_victory(self):
        """Show victory screen."""
        self.current_state = UIState.VICTORY

    def _setup_main_menu(self):
        """Setup main menu elements."""
        self.ui_elements = {{
            'title': {{
                'type': 'text',
                'text': 'STAR TRADER',
                'rect': (312, 100, 400, 80),
                'font_size': 48
            }},
            'new_game': {{
                'type': 'button',
                'text': 'New Game',
                'rect': (412, 300, 200, 50),
                'clickable': True,
                'action': 'new_game'
            }},
            'load_game': {{
                'type': 'button',
                'text': 'Load Game',
                'rect': (412, 370, 200, 50),
                'clickable': True,
                'action': 'load_game'
            }},
            'options': {{
                'type': 'button',
                'text': 'Options',
                'rect': (412, 440, 200, 50),
                'clickable': True,
                'action': 'options'
            }},
            'quit': {{
                'type': 'button',
                'text': 'Quit',
                'rect': (412, 510, 200, 50),
                'clickable': True,
                'action': 'quit'
            }}
        }}

    def _setup_pause_menu(self):
        """Setup pause menu elements."""
        self.ui_elements = {{
            'pause_title': {{
                'type': 'text',
                'text': 'PAUSED',
                'rect': (412, 100, 200, 60),
                'font_size': 36
            }},
            'resume': {{
                'type': 'button',
                'text': 'Resume',
                'rect': (412, 250, 200, 50),
                'clickable': True,
                'action': 'resume'
            }},
            'save': {{
                'type': 'button',
                'text': 'Save Game',
                'rect': (412, 320, 200, 50),
                'clickable': True,
                'action': 'save'
            }},
            'main_menu': {{
                'type': 'button',
                'text': 'Main Menu',
                'rect': (412, 390, 200, 50),
                'clickable': True,
                'action': 'main_menu'
            }}
        }}

    def _render_main_menu(self):
        """Render main menu."""
        print("\\n" + "="*50)
        print("           STAR TRADER")
        print("="*50)
        print("  1. New Game")
        print("  2. Load Game")
        print("  3. Options")
        print("  4. Quit")
        print("="*50)

    def _render_game(self, game_state):
        """Render main game view."""
        print("\\n[Game View]")
        if game_state and game_state.player:
            print(f"  Player: {{game_state.player.name}}")
            print(f"  Credits: {{game_state.player.credits}}")
            print(f"  Location: {{game_state.current_location}}")

    def _render_market(self, game_state):
        """Render market screen."""
        print("\\n[Market Screen]")
        print("  Commodities available for trade...")

    def _render_ship(self, game_state):
        """Render ship screen."""
        print("\\n[Ship Screen]")
        if game_state and game_state.player_ship:
            print(f"  Ship: {{game_state.player_ship.name}}")
            print(f"  Hull: {{game_state.player_ship.hull_strength}}/{{game_state.player_ship.max_hull}}")

    def _render_combat(self, game_state):
        """Render combat screen."""
        print("\\n[COMBAT]")
        print("  Battle in progress...")

    def _render_pause_menu(self):
        """Render pause menu."""
        print("\\n[PAUSED]")
        print("  Press Resume to continue")

    def _render_game_over(self):
        """Render game over."""
        print("\\n" + "="*50)
        print("           GAME OVER")
        print("="*50)

    def _render_victory(self):
        """Render victory screen."""
        print("\\n" + "="*50)
        print("           VICTORY!")
        print("="*50)

    def _point_in_rect(self, x: int, y: int, rect: tuple) -> bool:
        """Check if point is in rectangle."""
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def _trigger_element(self, element_name: str):
        """Trigger element action."""
        element = self.ui_elements.get(element_name, {{}})
        action = element.get('action', '')
        print(f"Triggered: {{action}}")
'''
