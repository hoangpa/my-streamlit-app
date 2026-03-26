import streamlit as st
import uuid
import time
from simulation import EcosystemSimulation
from telemetry import init_db, export_telemetry

def log_interaction(event_type, details, system_state):
    """Logs an interaction to the session state telemetry log."""
    if 'telemetry_log' not in st.session_state:
        return
        
    current_time = time.time()
    time_taken = current_time - st.session_state.last_interaction_time
    
    # Only record detailed reaction times if the user hasn't opted out
    recorded_time = time_taken if st.session_state.telemetry.get('track_reactions', True) else 0.0
    
    event = {
        "timestamp": current_time,
        "event_type": event_type,
        "details": details if st.session_state.telemetry.get('track_strategies', True) else {"opted_out": True},
        "system_state": system_state,
        "time_taken": recorded_time
    }
    
    st.session_state.telemetry_log.append(event)
    st.session_state.last_interaction_time = current_time

def initialize_session_state():
    """Initializes the session state variables required for the simulation."""
    if 'initialized' not in st.session_state:
        init_db() # Ensure DB is ready for Phase 4 export
        
        st.session_state.initialized = False
        st.session_state.user_id = str(uuid.uuid4())
        
        # Telemetry settings (Smart Defaults: ON)
        st.session_state.telemetry = {
            'track_reactions': True,
            'track_strategies': True,
            'save_legacy': True
        }
        
        # Telemetry log to hold "Data Exhaust"
        st.session_state.telemetry_log = []
        st.session_state.last_interaction_time = time.time()

def draw_sidebar():
    """Draws the sidebar with the granular privacy toggles (The Control Paradox)."""
    st.sidebar.title("⚙️ Telemetry & Profile Settings")
    
    with st.sidebar.expander("Privacy & Telemetry", expanded=True):
        st.session_state.telemetry['track_reactions'] = st.toggle(
            "Track Reaction Times", 
            value=st.session_state.telemetry['track_reactions'],
            help="Used to calculate your 'Panic Index' and grace under pressure."
        )
        st.session_state.telemetry['track_strategies'] = st.toggle(
            "Track Parameter Strategies", 
            value=st.session_state.telemetry['track_strategies'],
            help="Used to compare your ecosystem management style against the Global Meta."
        )
        st.session_state.telemetry['save_legacy'] = st.toggle(
            "Save Evolutionary Legacy", 
            value=st.session_state.telemetry['save_legacy'],
            help="Allows your mutated Flora/Fauna to carry over to your next playthrough."
        )

def world_seeding_ui():
    """Builds the 'World Seeding' Genesis Point UI (IKEA Effect)."""
    st.title("Ecosystem God: World Seeding")
    st.write("Welcome, Deity. You have **200 Genesis Points** to build your starting ecosystem.")
    
    # Users must name their world to create attachment
    world_name = st.text_input("Name your ecosystem:", placeholder="e.g., The Scorched Plains of Dave")
    
    st.divider()
    
    st.subheader("Distribute Genesis Points")
    st.write("Allocate points to set the starting populations.")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        starting_grass = st.slider("🌿 Starting Flora (Grass)", 100, 1000, 500, step=100)
        cost_grass = starting_grass // 10
    
    with col2:
        starting_prey = st.slider("🐇 Starting Prey (Rabbits)", 10, 200, 50, step=10)
        cost_prey = starting_prey
    
    with col3:
        starting_predators = st.slider("🦊 Starting Predators (Foxes)", 2, 50, 10, step=2)
        cost_predators = starting_predators * 2
        
    total_cost = cost_grass + cost_prey + cost_predators
    remaining_points = 200 - total_cost
    
    # Display the remaining budget dynamically
    st.metric("Remaining Genesis Points", remaining_points)
    
    if remaining_points < 0:
        st.error("You have exceeded your 200 Genesis Points budget! Please reduce starting populations.")
    else:
        # The creation button
        if st.button("🌱 Bring Life to this World", use_container_width=True):
            if not world_name:
                st.warning("Please name your world to create a psychological attachment to it.")
            else:
                # Save settings and start the simulation
                st.session_state.world_name = world_name
                st.session_state.sim = EcosystemSimulation(
                    initial_grass=starting_grass,
                    initial_prey=starting_prey,
                    initial_predator=starting_predators
                )
                
                # Remaining genesis points are converted to Divine Energy
                st.session_state.energy = 100 + remaining_points 
                st.session_state.initialized = True
                
                # Implicit Telemetry initialization (record when the world was created)
                log_interaction(
                    event_type="world_created",
                    details={
                        "world_name": world_name, 
                        "genesis_points_remaining": remaining_points,
                        "initial_energy": st.session_state.energy
                    },
                    system_state=st.session_state.sim.get_state_dict()
                )
                
                # Benefit Framing / Telemetry Toast Notification
                st.toast(
                    "🧠 **Neural Telemetry is Active.** We are analyzing your reaction times and strategic tradeoffs in real-time to generate your Psychological Deity Profile.", 
                    icon="🧠"
                )
                
                st.rerun()

def main():
    st.set_page_config(page_title="Ecosystem God", page_icon="🌍", layout="wide")
    initialize_session_state()
    draw_sidebar()
    
    if not st.session_state.initialized:
        world_seeding_ui()
    else:
        game_loop_ui()

def game_loop_ui():
    """Phase 3: The Gamified UI Loop"""
    import plotly.graph_objects as go
    import pandas as pd
    
    st.title(f"🌍 {st.session_state.world_name}")
    
    # Initialize history if not present
    if 'history' not in st.session_state:
        st.session_state.history = [st.session_state.sim.get_state_dict()]
        
    # Initialize auto-play state
    if 'auto_play' not in st.session_state:
        st.session_state.auto_play = False
    
    sim_state = st.session_state.sim.get_state_dict()
    current_month = sim_state["month"]
    
    # --- The Dashboard Layout: Top (The Goal) ---
    col_score, col_energy, col_reset = st.columns([2, 2, 1])
    with col_score:
        st.metric("Years Ecosystem Survived", current_month // 12)
    with col_energy:
        st.metric("Divine Energy (AP)", int(st.session_state.energy))
    with col_reset:
        if st.button("Reset World", key="reset"):
            log_interaction("world_abandoned", {"reason": "reset_button_clicked"}, sim_state)
            export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
            st.session_state.initialized = False
            del st.session_state.history
            st.rerun()

    # --- Middle (The Feedback): Plotly Chart ---
    st.subheader("Population Dynamics & Forecast")
    df = pd.DataFrame(st.session_state.history)
    
    fig = go.Figure()
    # Historical Data
    fig.add_trace(go.Scatter(x=df['month'], y=df['grass'], mode='lines', name='🌿 Flora (Actual)', line=dict(color='green')))
    fig.add_trace(go.Scatter(x=df['month'], y=df['prey'], mode='lines', name='🐇 Prey (Actual)', line=dict(color='blue')))
    fig.add_trace(go.Scatter(x=df['month'], y=df['predators'], mode='lines', name='🦊 Predators (Actual)', line=dict(color='red')))
    
    # Calculate Forecast (Ghost Lines)
    import copy
    future_sim = copy.deepcopy(st.session_state.sim)
    future_states = [future_sim.get_state_dict()]
    # Project 12 months into the future without any random events
    for _ in range(12):
        new_state = future_sim.advance_time(months=1)
        future_states.append(new_state)
    
    df_future = pd.DataFrame(future_states)
    # Adjust future month indexing to connect visually with the present
    df_future['month'] = df_future.index + current_month
    
    # Add Future Projections (Dotted Lines)
    fig.add_trace(go.Scatter(x=df_future['month'], y=df_future['grass'], mode='lines', name='🌿 Flora (Forecast)', line=dict(color='lightgreen', dash='dot')))
    fig.add_trace(go.Scatter(x=df_future['month'], y=df_future['prey'], mode='lines', name='🐇 Prey (Forecast)', line=dict(color='lightblue', dash='dot')))
    fig.add_trace(go.Scatter(x=df_future['month'], y=df_future['predators'], mode='lines', name='🦊 Predators (Forecast)', line=dict(color='pink', dash='dot')))
    
    # Add a vertical line marking "Today"
    fig.add_vline(x=current_month, line_width=2, line_dash="dash", line_color="gray", annotation_text="Present", annotation_position="top right")

    fig.update_layout(
        height=400, 
        margin=dict(l=20, r=20, t=30, b=20), 
        xaxis_title="Months", 
        yaxis_title="Population",
        uirevision=True # This ensures the chart doesn't reset its zoom/pan state constantly when updating
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- Contextual Micro-Survey (Chatty Advisor) & Random Events ---
    
    # Check for random events passed from the physics engine
    if sim_state.get('event_msg'):
        st.warning(f"⚠️ **Random Shock:** {sim_state['event_msg']}")
        
    if current_month > 0 and sim_state['grass'] < 100 and st.session_state.energy > 50:
        st.info("🧙‍♂️ **Advisor:** My Liege... I once let an ecosystem starve because I was afraid of over-intervening. I'm noticing you are letting the flora die. Is this a deliberate strategy to cull the herd, or are you saving your Energy?")
        col_ans1, col_ans2, col_ans3 = st.columns(3)
        if col_ans1.button("Deliberate Strategy"):
            log_interaction("micro_survey_answered", {"question": "flora_dying", "answer": "deliberate_strategy"}, sim_state)
            st.toast("Advisor: A bold strategy. I shall observe.")
        if col_ans2.button("Saving Energy"):
            log_interaction("micro_survey_answered", {"question": "flora_dying", "answer": "saving_energy"}, sim_state)
            st.toast("Advisor: Very wise. Resources are scarce.")
        if col_ans3.button("Wait, they're dying?!"):
            log_interaction("micro_survey_answered", {"question": "flora_dying", "answer": "unaware"}, sim_state)
            st.toast("Advisor: Quick, use Miracle Rain!")

    # --- Bottom (The Controls): God Powers ---
    st.subheader("Divine Interventions")
    
    col_sys, col_band = st.columns(2)
    
    with col_sys:
        st.markdown("**Category 2: The Laws of Nature** (Costs 5 Energy to modify)")
        
        # Visible Personalization: Default to last used value or 0.5
        # Calculate historical average for personalization
        slider_events = [e for e in st.session_state.telemetry_log if e['event_type'] == 'slider_adjust']
        if slider_events:
            default_camo = float(slider_events[-1]['details'].get('prey_camouflage', 0.5))
            default_density = float(slider_events[-1]['details'].get('flora_density', 0.5))
        else:
            default_camo = 0.5
            default_density = 0.5
        
        camo = st.slider("🧬 Prey Camouflage / Evasion", 0.0, 1.0, value=default_camo, step=0.1, help="Lowers predation rate. Makes prey harder to catch. (Values pre-populated based on your previous strategy)")
        density = st.slider("🌿 Flora Nutritional Density", 0.0, 1.0, value=default_density, step=0.1, help="Increases grass carrying capacity. (Values pre-populated based on your previous strategy)")
        
        if st.button("Apply Laws (Cost: 5)", use_container_width=True):
            if st.session_state.energy >= 5:
                st.session_state.energy -= 5
                st.session_state.sim.set_prey_camouflage(camo)
                st.session_state.sim.set_flora_density(density)
                log_interaction("slider_adjust", {"prey_camouflage": camo, "flora_density": density}, sim_state)
                st.toast("Laws of nature updated.")
            else:
                st.error("Not enough Divine Energy!")

    with col_band:
        st.markdown("**Category 1: The Band-Aids** (Instant effects)")
        col_rain, col_bounty, col_pathogen, col_breed = st.columns(4)
        
        if col_rain.button("⚡ Miracle Rain\n(Cost: 20)", use_container_width=True):
            if st.session_state.energy >= 20:
                st.session_state.energy -= 20
                st.session_state.sim.miracle_rain()
                log_interaction("button_click", {"action": "miracle_rain", "cost": 20}, sim_state)
                # Apply instantly to state without advancing time to show immediate UI feedback
                st.session_state.history[-1] = st.session_state.sim.get_state_dict()
                st.rerun()
            else:
                st.error("Not enough Energy!")
                
        if col_bounty.button("🎯 Apex Bounty\n(Cost: 40)", use_container_width=True):
            if st.session_state.energy >= 40:
                st.session_state.energy -= 40
                st.session_state.sim.apex_bounty()
                log_interaction("button_click", {"action": "apex_bounty", "cost": 40}, sim_state)
                st.session_state.history[-1] = st.session_state.sim.get_state_dict()
                st.rerun()
            else:
                st.error("Not enough Energy!")
                
        if col_pathogen.button("🦠 Pathogen\n(Cost: 10)", use_container_width=True):
            if st.session_state.energy >= 10:
                st.session_state.energy -= 10
                # Randomly target prey or predator
                import random
                target = random.choice(['prey', 'predator'])
                st.session_state.sim.introduce_pathogen(target=target)
                log_interaction("button_click", {"action": "pathogen", "target": target, "cost": 10}, sim_state)
                st.session_state.history[-1] = st.session_state.sim.get_state_dict()
                st.rerun()
            else:
                st.error("Not enough Energy!")

        if col_breed.button("🐇 Forced Breeding\n(Cost: 30)", use_container_width=True, help="Doubles Prey population instantly, but overgrazing destroys 50% of the Grass."):
            if st.session_state.energy >= 30:
                st.session_state.energy -= 30
                st.session_state.sim.forced_breeding()
                log_interaction("button_click", {"action": "forced_breeding", "cost": 30}, sim_state)
                st.session_state.history[-1] = st.session_state.sim.get_state_dict()
                st.rerun()
            else:
                st.error("Not enough Energy!")

    st.divider()
    
    # Phase 4 Game Over transition hook
    if st.session_state.get('game_over', False):
        if st.session_state.get('game_over_reason') == 'victory':
            st.success("🎉 VICTORY! YOU HAVE STABILIZED THE ECOSYSTEM FOR 120 MONTHS (10 YEARS) 🎉")
        else:
            st.error("🚨 ECOSYSTEM COLLAPSE DETECTED 🚨")
            
        if st.button("Proceed to Deity Profile (Debrief)"):
            st.session_state.show_profile = True
            st.rerun()
    else:
        # --- Time Controls ---
        st.subheader("Time Controls")
        col_auto, col_step, col_skip = st.columns([1, 1, 1])
        
        with col_auto:
            # Auto-Play Toggle
            def toggle_auto_play():
                st.session_state.auto_play = not st.session_state.auto_play
                if st.session_state.auto_play:
                    log_interaction("toggle_auto_play", {"state": "started"}, sim_state)
                else:
                    log_interaction("toggle_auto_play", {"state": "stopped"}, sim_state)
            
            button_label = "⏸️ PAUSE Auto-Play" if st.session_state.auto_play else "▶️ START Auto-Play"
            button_type = "primary" if not st.session_state.auto_play else "secondary"
            
            st.button(button_label, on_click=toggle_auto_play, type=button_type, use_container_width=True)
            
        with col_step:
            # Manual Step (Disabled if auto_play is running)
            if st.button("⏳ ADVANCE 1 MONTH (+5 Energy)", use_container_width=True, disabled=st.session_state.auto_play, help="Manually intervene and harvest 5 Divine Energy from the world."):
                st.session_state.energy += 5 # Manual attention rewards energy
                
                new_state = st.session_state.sim.advance_time(months=1)
                st.session_state.history.append(new_state)
                log_interaction("advance_time", {"months": 1}, new_state)
                
                # Check game over conditions
                if new_state['grass'] == 0 or new_state['prey'] == 0 or new_state['predators'] == 0:
                    st.session_state.game_over = True
                    st.session_state.game_over_reason = "collapse"
                    log_interaction("game_over", {"reason": "ecosystem_collapse"}, new_state)
                    export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                elif (current_month + 1) >= 120:
                    st.session_state.game_over = True
                    st.session_state.game_over_reason = "victory"
                    log_interaction("game_over", {"reason": "victory_120_months"}, new_state)
                    export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                
                st.rerun()

        with col_skip:
             if st.button("⏩ SKIP 1 YEAR (-50 Energy)", use_container_width=True, disabled=st.session_state.auto_play, help="High risk! Skips 12 months ahead immediately without letting you intervene. Costs heavily."):
                st.session_state.energy -= 50 # The Massive Skip Tax
                
                if st.session_state.energy <= 0:
                    st.session_state.game_over = True
                    st.session_state.game_over_reason = "energy_depleted"
                    log_interaction("game_over", {"reason": "energy_depleted_during_skip"}, sim_state)
                    export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                    st.rerun()
                    
                log_interaction("advance_time_skip", {"months": 12}, sim_state)
                
                for _ in range(12):
                    new_state = st.session_state.sim.advance_time(months=1)
                    st.session_state.history.append(new_state)
                    if new_state['grass'] == 0 or new_state['prey'] == 0 or new_state['predators'] == 0:
                        st.session_state.game_over = True
                        st.session_state.game_over_reason = "collapse"
                        log_interaction("game_over", {"reason": "ecosystem_collapse_during_skip"}, new_state)
                        export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                        break
                    
                if not st.session_state.get('game_over', False) and (current_month + 12) >= 120:
                    st.session_state.game_over = True
                    st.session_state.game_over_reason = "victory"
                    log_interaction("game_over", {"reason": "victory_120_months"}, new_state)
                    export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                
                st.rerun()

        # The Auto-Play Loop Execution
        if st.session_state.auto_play and not st.session_state.get('game_over', False):
            # Pause briefly so the user can actually see the chart animate
            time.sleep(0.5) 
            
            # If a random shock happened, pause auto-play so they have time to react
            if sim_state.get('event_msg'):
                st.session_state.auto_play = False
                st.toast("Auto-Play paused due to Random Shock!")
                st.rerun()
            
            # Step the simulation forward automatically
            new_state = st.session_state.sim.advance_time(months=1)
            st.session_state.history.append(new_state)
            
            # Progressive Energy Generation (The Worship Metric)
            # If the ecosystem is currently healthy (nothing is dead), you slowly generate energy passively
            if new_state['grass'] > 0 and new_state['prey'] > 0 and new_state['predators'] > 0:
                st.session_state.energy += 2 # Passive income!
            
            # Check game over conditions
            if new_state['grass'] == 0 or new_state['prey'] == 0 or new_state['predators'] == 0:
                st.session_state.game_over = True
                st.session_state.game_over_reason = "collapse"
                log_interaction("game_over", {"reason": "ecosystem_collapse"}, new_state)
                export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
            elif (current_month + 1) >= 120:
                st.session_state.game_over = True
                st.session_state.game_over_reason = "victory"
                log_interaction("game_over", {"reason": "victory_120_months"}, new_state)
                export_telemetry(st.session_state.user_id, st.session_state.telemetry_log)
                
            st.rerun()

def analyze_telemetry_for_archetype():
    """Calculates the Deity Archetype based on the telemetry log."""
    log = st.session_state.telemetry_log
    
    total_months = max([event.get('system_state', {}).get('month', 1) for event in log])
    
    # Heuristics
    moves_per_turn = len([e for e in log if e['event_type'] in ['slider_adjust', 'button_click']]) / max(1, total_months)
    pathogen_uses = len([e for e in log if e['event_type'] == 'button_click' and e['details'].get('action') == 'pathogen'])
    avg_hesitation = sum([e['time_taken'] for e in log if e['time_taken'] > 0]) / max(1, len([e for e in log if e['time_taken'] > 0]))
    
    # Analyze reactions to random shocks
    shock_reactions = len([e for e in log if e['event_type'] == 'button_click' and e['time_taken'] < 1.0])
    
    if pathogen_uses >= 2:
        return "The Agent of Chaos", "You introduced pathogens multiple times. You seek entropy over balance."
    elif shock_reactions > 3:
        return "The Reactive Firefighter", "You repeatedly panic-clicked interventions immediately after systemic shocks."
    elif moves_per_turn > 3:
        return "The Helicopter God", f"You micromanaged heavily, averaging {moves_per_turn:.1f} interventions per month."
    elif moves_per_turn < 0.5:
        return "The Zen Architect", "You let the system run its course, intervening only when necessary."
    elif avg_hesitation < 1.0:
        return "The Panicked Dictator", "Your rapid-fire reactions suggest panic when the ecosystem destabilized."
    else:
        return "The Pragmatic Ruler", "You balanced intervention and observation well, though the system still collapsed."

def reciprocity_dashboard_ui():
    """Phase 4: The 'Spotify Wrapped' UI"""
    import plotly.graph_objects as go
    import pandas as pd
    
    st.title("📜 Psychological Deity Debrief")
    
    if st.session_state.get('game_over_reason') == 'victory':
        st.write(f"The ecosystem of **{st.session_state.world_name}** has reached **10 Years of Stability (120 Months)** and is now self-sustaining.")
    else:
        st.write(f"The ecosystem of **{st.session_state.world_name}** has fallen.")
    
    archetype_title, archetype_desc = analyze_telemetry_for_archetype()
    
    # Section 1: The "Hero" Metric
    st.markdown(f"## Your Simulation Identity: **{archetype_title}**")
    st.markdown(f"*{archetype_desc}*")
    st.divider()
    
    # Section 2: Heartbeat of Chaos
    st.subheader("📈 The Heartbeat of Chaos (Your Stress Graph)")
    st.write("This chart maps *your* interventions over time.")
    
    df = pd.DataFrame(st.session_state.history)
    actions = [e for e in st.session_state.telemetry_log if e['event_type'] in ['slider_adjust', 'button_click']]
    action_months = [e.get('system_state', {}).get('month', 0) for e in actions]
    action_times = [e['time_taken'] for e in actions]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['month'], y=df['grass']/100, mode='lines', name='Grass (/100)', line=dict(color='lightgrey', dash='dot')))
    fig.add_trace(go.Scatter(
        x=action_months, 
        y=action_times, 
        mode='markers', 
        name='Your Interventions (Hesitation Time)',
        marker=dict(size=12, color='red')
    ))
    
    fig.update_layout(height=400, xaxis_title="Months", yaxis_title="Hesitation Time (Seconds)")
    st.plotly_chart(fig, use_container_width=True)
    
    st.info("Insight: The red dots show where you hesitated the most. Were you considering the consequences, or frozen in panic?")
    st.divider()
    
    # Section 4: Progressive Profiling & Social Hook
    st.subheader("🌍 Global Deity Matrix (Leaderboards)")
    st.write("To see how your archetype compares globally, tell us your profession.")
    
    col_prof, col_sub = st.columns([3, 1])
    with col_prof:
        profession = st.selectbox("Your Profession:", ["Select...", "Software Engineer", "Finance/Business", "Student", "Healthcare", "Other"])
    with col_sub:
        st.write("") # spacing
        st.write("")
        if st.button("Unlock Matrix"):
            if profession != "Select...":
                st.success(f"Data integrated! Did you know 65% of {profession}s get the 'Panicked Dictator' profile?")
                st.balloons()
            else:
                st.warning("Please select a profession.")
                
    st.divider()
    st.markdown("### Want to try again with an Evolutionary Penalty?")
    if st.button("🌱 Start Next Generation", type="primary"):
        st.session_state.initialized = False
        st.session_state.game_over = False
        st.session_state.show_profile = False
        st.session_state.telemetry_log = []
        del st.session_state.history
        st.rerun()

def main():
    st.set_page_config(page_title="Ecosystem God", page_icon="🌍", layout="wide")
    initialize_session_state()
    draw_sidebar()
    
    if not st.session_state.initialized:
        world_seeding_ui()
    elif st.session_state.get('show_profile', False):
        reciprocity_dashboard_ui()
    else:
        game_loop_ui()

if __name__ == "__main__":
    main()
