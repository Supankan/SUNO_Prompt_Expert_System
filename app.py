import streamlit as st
import sys
import os
import json
import random

# Add 'src' to the python path so imports work correctly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from inference_engine import SunoExpertSystem
from history_manager import HistoryManager
import pandas as pd

# -----------------------------------------------------------------------------
# CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Suno Prompt Expert",
    page_icon="🎵",
    layout="wide"
)

# -----------------------------------------------------------------------------
# ENGINE INITIALIZATION
# -----------------------------------------------------------------------------
@st.cache_resource
def get_engine():
    """
    Initializes the Expert System. 
    Cached so we don't reload the JSON on every button click.
    """
    kb_path = os.path.join("data", "knowledge_base.json")
    if not os.path.exists(kb_path):
        st.error(f"🚨 Knowledge Base not found at: {kb_path}")
        return None
    return SunoExpertSystem(kb_path)

@st.cache_resource
def get_history_manager():
    return HistoryManager()

def load_presets():
    try:
        with open("data/presets.json", "r") as f:
            return json.load(f)
    except:
        return {}

engine = get_engine()
history_mgr = get_history_manager()

# -----------------------------------------------------------------------------
# UI LAYOUT
# -----------------------------------------------------------------------------
st.title("🎹 Suno AI Expert System")
st.markdown("""
This system generates optimized prompts for Suno AI using a **Rule-Based Architecture**.
Select your parameters below.
""")

if engine:
    # --- SIDEBAR CONTROLS ---
    with st.sidebar:
        st.title("🎛️ Controls")
        
        # 1. Preset Loader
        presets = load_presets()
        preset_names = ["(None)"] + list(presets.keys())
        selected_preset = st.selectbox("📂 Load Preset", preset_names)
        
        if st.button("Apply Preset"):
            if selected_preset != "(None)":
                data = presets[selected_preset]
                
                # 1. RESET all categories to default first
                for cat in engine.get_categories():
                    if cat.id in st.session_state:
                         st.session_state[cat.id] = "(Select...)"

                # 2. Apply preset to session state
                for cat_id, opt_id in data.items():
                    # Find label for this ID
                    for cat in engine.get_categories():
                        if cat.id == cat_id:
                            for opt in cat.options:
                                if opt.id == opt_id:
                                    st.session_state[cat.id] = opt.label
                st.success(f"Loaded: {selected_preset}")
                st.rerun()

        st.divider()

        # 2. Randomizer
        if st.button("🎲 I'm Feeling Lucky"):
            temp_selections = {}
            for cat in engine.get_categories():
                # Get valid options based on what we've picked so far in this loop
                valid_labels = engine.get_valid_options(cat.id, temp_selections)
                if valid_labels:
                    choice_label = random.choice(valid_labels)
                    
                    # Map back to ID for the logic check
                    choice_id = next(o.id for o in cat.options if o.label == choice_label)
                    temp_selections[cat.id] = choice_id
                    
                    # Update UI
                    st.session_state[cat.id] = choice_label
            
            st.success("🎲 Randomized!")
            st.rerun()
            
        st.divider()
    # 1. Result Placeholder (Keeps the output at the top)
    result_container = st.container()
    st.divider()

    # 2. UI Setup: Get Categories and Create Tabs
    categories = engine.get_categories()
    
    # Extract unique UI groups (e.g., "✨ Vibe & Mood", "🥁 Rhythm")
    # We use 'set' to get unique values, then sort them so they stay in order
    all_groups = sorted(list(set(c.ui_group for c in categories)))
    
    # Create the Tabs container
    # tabs = st.tabs(all_groups) <--- REMOVED
    
    # Dictionary to store what the user picks
    user_selections = {}

    # 3. Render Dropdowns (Groups side-by-side)
    # We create two main columns for the *Groups* themselves to save vertical space
    main_col1, main_col2 = st.columns(2)
    
    for idx, group_name in enumerate(all_groups):
        # Alternate between left and right column
        target_main_col = main_col1 if idx % 2 == 0 else main_col2
        
        with target_main_col:
            st.subheader(group_name)
            with st.container(border=True):
                # Filter categories for this specific group
                group_cats = [c for c in categories if c.ui_group == group_name]
                
                # Keep the internal 2-column layout for dropdowns (or maybe 1 is enough now?)
                # If the main column is already split, 2 internal columns might be too squashed.
                # Let's switch to 1 internal column per group for better readability in the split layout.
                
                for category in group_cats:
                    # --- CONSTRAINT LOGIC ---
                    valid_labels = engine.get_valid_options(category.id, user_selections)
                    
                    display_options = ["(Select...)"] + valid_labels
                    options_map = {opt.label: opt.id for opt in category.options}

                    # --- STATE MANAGEMENT ---
                    current_choice = st.session_state.get(category.id, "(Select...)")
                    if current_choice not in display_options:
                        current_choice = "(Select...)"

                    choice = st.selectbox(
                        label=category.name, 
                        options=display_options, 
                        key=category.id,
                        index=display_options.index(current_choice)
                    )
                    
                    if choice != "(Select...)":
                        user_selections[category.id] = options_map[choice]

    # 4. Logic Monitor (Sidebar)
    # This runs AFTER the selections are made, so it can see 'user_selections'
    with st.sidebar:
        st.header("🧠 Logic Monitor")
        st.info("This panel explains why certain options might be hidden.")
        
        active_constraints = []
        if user_selections:
            # Check every selected item to see if it has 'enemies'
            for cat_id, opt_id in user_selections.items():
                # Find the actual option object to read its 'incompatible_with' field
                for cat in categories:
                    if cat.id == cat_id:
                        for opt in cat.options:
                            if opt.id == opt_id and opt.incompatible_with:
                                active_constraints.append(f"**{opt.label}** excludes: `{', '.join(opt.incompatible_with)}`")
        
        if active_constraints:
            st.write("🚫 **Active Constraints:**")
            for c in active_constraints:
                st.markdown(f"- {c}")
        else:
            st.caption("No active constraints.")

    # 5. Action Button
    st.divider()
    if st.button("✨ Generate Prompt", type="primary", width="stretch"):
        
        # Call the Inference Engine
        final_prompt = engine.process_selections(user_selections)
        
        # Save to History
        history_mgr.add_entry(final_prompt)
        
        # Display Result
        with result_container:
            st.success("### Generated Prompt")
            st.code(final_prompt, language="text")
            st.caption("Copy and paste this into Suno AI's Custom Mode")

    # 6. History Section
    st.divider()
    st.markdown("### 📜 Prompt History & Lab Journal")
    
    df = history_mgr.get_history()
    if not df.empty:
        column_config = {
            "id": None, 
            "timestamp": st.column_config.TextColumn("Time", disabled=True),
            "prompt": st.column_config.TextColumn("Prompt", disabled=True),
            "rating": st.column_config.NumberColumn("Rating (0-5)", min_value=0, max_value=5, step=1, format="%d ⭐"),
            "notes": st.column_config.TextColumn("Notes")
        }
        
        edited_df = st.data_editor(
            df, 
            column_config=column_config, 
            use_container_width=True, 
            hide_index=True,
            num_rows="fixed",
            key="history_table"
        )
        
        if st.button("💾 Save Journal"):
            for index, row in edited_df.iterrows():
                history_mgr.update_entry(row['id'], row['rating'], row['notes'])
            st.toast("Journal Saved!", icon="✅")
            st.rerun()
    else:
        st.caption("History is empty. Generate something!")