import numpy as np
from scipy.integrate import odeint
import random

class EcosystemSimulation:
    def __init__(self, initial_grass=500.0, initial_prey=50.0, initial_predator=10.0):
        """
        Initializes the 3-variable Lotka-Volterra ecosystem.
        """
        # System parameters (The "Laws of Nature")
        self.params = {
            'alpha': 1.5,    # Grass intrinsic growth rate
            'K': 5000.0,     # Grass carrying capacity
            'beta': 0.005,   # Grass consumption rate per Prey (VERY low)
            'gamma': 0.005,  # Prey reproduction efficiency
            'delta': 0.05,   # Prey natural death rate
            'epsilon': 0.005, # Predation rate
            'zeta': 0.002,   # Predator reproduction efficiency
            'eta': 0.2       # Predator natural death rate
        }
        
        # State vector: [Grass, Prey, Predators]
        self.state = np.array([initial_grass, initial_prey, initial_predator], dtype=float)
        self.current_month = 0
        
        # Track if an event just happened so the UI can display it
        self.last_event_msg = None
        
        # Track the rolling history for equilibrium detection
        self.rolling_history = [self.state.copy()]
        
    def _derivatives(self, state, t, alpha, K, beta, gamma, delta, epsilon, zeta, eta):
        """
        The differential equations defining the population rates of change.
        """
        R, P, F = state
        
        # dR/dt = alpha * R * (1 - R/K) - beta * R * P
        # To prevent the initial crash, we scale down the consumption impact of prey on grass
        # The higher the K, the more robust the grass is
        dRdt = alpha * R * (1.0 - R / K) - (beta * 0.1) * R * P
        
        # dP/dt = gamma * R * P - delta * P - epsilon * P * F
        dPdt = (gamma * 0.1) * R * P - delta * P - epsilon * P * F
        
        # dF/dt = zeta * P * F - eta * F
        dFdt = (zeta * 0.1) * P * F - eta * F
        
        return [dRdt, dPdt, dFdt]

    def advance_time(self, months=1, steps_per_month=10):
        """
        Advances the simulation by the specified number of months.
        Returns the new state.
        """
        self.last_event_msg = None # Clear previous messages
        
        t = np.linspace(0, months, steps_per_month)
        p = tuple(self.params.values())
        
        # Solve ODE
        solution = odeint(self._derivatives, self.state, t, args=p)
        
        # Update state (ensure populations don't mathematically drop below 0)
        self.state = np.maximum(0, solution[-1])
        self.current_month += months
        
        # Track history for equilibrium shocks (keep last 12 months)
        self.rolling_history.append(self.state.copy())
        if len(self.rolling_history) > 12:
            self.rolling_history.pop(0)
            
        # If a population drops below a tiny threshold, consider it extinct (0)
        self.state[self.state < 0.1] = 0.0
        
        # --- Contextual Events (Mario Party Spice!) ---
        # Instead of pure randomness, we analyze the current state to punish equilibrium
        if self.current_month > 2:
            self._check_contextual_shocks()
        
        return self.get_state_dict()

    def _check_contextual_shocks(self):
        """Analyzes the ecosystem state and triggers shocks to disrupt 'boring' stability."""
        grass, prey, predators = self.state
        
        # 0. "The Stagnant Equilibrium" -> Black Swan Event
        # If the user has managed to completely flatline the system for 12 months, 
        # we punish the lack of variance to keep engagement high.
        if len(self.rolling_history) == 12:
            hist_array = np.array(self.rolling_history)
            variance = np.var(hist_array, axis=0) # [Var(Grass), Var(Prey), Var(Predators)]
            
            # Increased thresholds massively to catch "wiggling" equilibriums, not just perfectly flat lines
            # A variance of 200,000 for grass means it's barely fluctuating relative to a carrying capacity of 5000
            if variance[0] < 200000.0 and variance[1] < 5000.0 and variance[2] < 500.0:
                # 80% chance per month to shatter the equilibrium
                if random.random() < 0.80:
                    self._event_stagnation_mutation()
                    return # Skip other checks
        
        # 1. "Too Much Grass" -> Wildfire Risk increases dramatically
        # If Grass is at 80%+ of carrying capacity, it acts as dry tinder
        if grass > (self.params['K'] * 0.8): 
            if random.random() < 0.30: # 30% chance per month to ignite
                self._event_wildfire()
                return # Only one shock per month
                
        # 2. "Too Many Rabbits" -> Disease / Migration Risk
        # If Prey count exceeds 400, they start leaving or dying off
        if prey > 400:
            if random.random() < 0.25:
                self._event_prey_migration()
                return
                
        # 3. "Predator Starvation Imminent" -> Desperation / Invasive Species
        # Lots of food, but predators are dying out. Nature abhors a vacuum.
        if predators < 5 and prey > 100: 
            if random.random() < 0.20:
                self._event_invasive_predator()
                return
                
        # 4. "The Boring Middle" -> Pure Random Chaos
        # If the system is perfectly stable and none of the extremes above hit, 
        # we have a small chance to just throw a wrench in it anyway.
        if random.random() < 0.05:
            self._event_super_bloom()

    def _event_wildfire(self):
        burn_amount = self.state[0] * 0.40  # Burns 40% of grass
        self.state[0] -= burn_amount
        # The ash permanently lowers carrying capacity slightly, forcing the user to adapt their sliders
        self.params['K'] *= 0.90 
        self.last_event_msg = "🔥 Wildfire! 40% of the Flora burned, and the soil's Carrying Capacity permanently dropped by 10%!"

    def _event_invasive_predator(self):
        spawn_amount = max(5, self.state[2] * 0.50) # Adds 50% more predators
        self.state[2] += spawn_amount
        # The new predators are deadlier, increasing predation rate
        self.params['epsilon'] *= 1.20 
        self.last_event_msg = "🦊 Invasive Predators arrived! They spawned quickly and permanently increased Predation Rate by 20%!"

    def _event_prey_migration(self):
        leave_amount = self.state[1] * 0.30 # 30% of prey leaves
        self.state[1] -= leave_amount
        # The remaining prey are weaker, lowering their reproduction efficiency
        self.params['gamma'] *= 0.80
        self.last_event_msg = "🐇 Mass Migration! 30% of Prey left. The remaining herd's Reproduction Efficiency permanently dropped by 20%."

    def _event_super_bloom(self):
        bloom_amount = 800
        self.state[0] += bloom_amount
        # The super bloom creates thick brush, making it harder for predators to catch prey (lowers epsilon)
        self.params['epsilon'] *= 0.80
        self.last_event_msg = "🌸 Super Bloom! Flora exploded, but the thick brush permanently dropped Predation Rate by 20%."

    def _event_stagnation_mutation(self):
        # A massive, system-wide disruption to punish perfectly flat lines
        self.state[0] *= 0.50 # Kill half grass
        self.state[1] *= 1.50 # Boost prey
        self.state[2] *= 1.20 # Boost predators
        # Scrambles the core Lotka-Volterra parameters violently
        self.params['K'] *= random.uniform(0.7, 1.3)
        self.params['beta'] *= random.uniform(0.5, 2.0)
        self.last_event_msg = "🦠 Equilibrium Stagnation! The system was too quiet. The Laws of Nature have been randomly violently scrambled. Adapt or die!"

    def get_state_dict(self):
        return {
            "month": self.current_month,
            "grass": max(0, float(self.state[0])),
            "prey": max(0, float(self.state[1])),
            "predators": max(0, float(self.state[2])),
            "event_msg": self.last_event_msg
        }

    # --- God Interventions (Category 1: Direct, High-Cost Interventions) ---

    def miracle_rain(self, grass_boost=500.0):
        """Instantly spawns Grass."""
        self.state[0] += grass_boost

    def apex_bounty(self, cull_percentage=0.20):
        """Instantly culls a percentage of Predators."""
        self.state[2] *= (1.0 - cull_percentage)

    def introduce_pathogen(self, target='prey', mortality_rate=0.50):
        """Applies a massive mortality shock to either Prey or Predators."""
        if target == 'prey':
            self.state[1] *= (1.0 - mortality_rate)
        elif target == 'predator':
            self.state[2] *= (1.0 - mortality_rate)

    def forced_breeding(self):
        """
        Instantly doubles Prey, but destroys 50% of current Grass 
        due to immediate overgrazing. An intense trade-off lever.
        """
        self.state[1] *= 2.0
        self.state[0] *= 0.50

    # --- Systemic Interventions (Category 2: Parameter Sliders) ---

    def set_prey_camouflage(self, evasion_slider_value):
        """
        Slider: 0.0 to 1.0
        Lowers the predation rate (epsilon). 
        0.0 = Base rate (0.01), 1.0 = High evasion (0.002)
        """
        base_rate = 0.01
        min_rate = 0.002
        # Linearly interpolate based on slider
        self.params['epsilon'] = base_rate - (evasion_slider_value * (base_rate - min_rate))

    def set_flora_density(self, density_slider_value):
        """
        Slider: 0.0 to 1.0
        Increases the carrying capacity (K) of grass.
        0.0 = Base capacity (1000), 1.0 = High capacity (5000)
        """
        base_k = 1000.0
        max_k = 5000.0
        self.params['K'] = base_k + (density_slider_value * (max_k - base_k))

if __name__ == "__main__":
    # Quick test to ensure the math engine runs
    sim = EcosystemSimulation()
    print("Initial State:", sim.get_state_dict())
    for _ in range(5):
        print(sim.advance_time(months=1))
