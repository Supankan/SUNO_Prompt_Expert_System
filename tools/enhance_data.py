import json
import os

KB_FILE = "data/knowledge_base.json"

def enhance_data():
    with open(KB_FILE, 'r') as f:
        data = json.load(f)
    
    # 1. ADD NEW CATEGORIES (Genre, Type)
    # Check if they exist first
    existing_ids = [c['id'] for c in data['categories']]
    
    if "genre" not in existing_ids:
        data['categories'].append({
            "id": "genre",
            "name": "Genre",
            "priority": 2, # After Instrumentation (1)
            "ui_group": "🎵 Core Style",
            "options": [
                {"id": "funk", "label": "Funk", "suno_token": "modern funk", "param_type": "genre"},
                {"id": "cinematic", "label": "Cinematic", "suno_token": "cinematic score", "param_type": "genre"},
                {"id": "techno", "label": "Techno", "suno_token": "minimal techno", "param_type": "genre"},
                {"id": "ambient", "label": "Ambient", "suno_token": "ambient soundscape", "param_type": "genre"},
                {"id": "rock", "label": "Rock", "suno_token": "alt-rock", "param_type": "genre"},
                {"id": "jazz", "label": "Jazz", "suno_token": "smooth jazz", "param_type": "genre"},
                {"id": "pop", "label": "Pop", "suno_token": "modern pop", "param_type": "genre"}
            ]
        })
        print("Added 'Genre' category.")

    if "type" not in existing_ids:
        data['categories'].append({
            "id": "type",
            "name": "Type",
            "priority": 3, # After Genre
            "ui_group": "🎵 Core Style",
            "options": [
                {"id": "instrumental", "label": "Instrumental", "suno_token": "instrumental", "param_type": "type"},
                {"id": "song", "label": "Song (Lyrics)", "suno_token": "song", "param_type": "type"},
                {"id": "loop", "label": "Loop", "suno_token": "seamless loop", "param_type": "type"}
            ]
        })
        print("Added 'Type' category.")

    # 2. UPDATE PRIORITIES & UI GROUPS (To match User's "Bass-led modern funk instrumental" structure)
    # Desired Order:
    # 1. Instrumentation (e.g. Bass-led)
    # 2. Genre (e.g. Modern Funk)
    # 3. Type (e.g. Instrumental)
    # 4. Performance Feel (e.g. Energetic)
    # 5. Groove (e.g. Straight)
    # ...
    
    priority_map = {
        "instrumentation": 1,
        "genre": 2,
        "type": 3,
        "performance_feel": 4,
        "groove": 5,
        "rhythm": 6,
        "harmonic_pace": 7, # (Merged with Chord Type often)
        "chord_type": 8,
        "sound_space": 9, # Production headers usually go late
        "vocal_style": 10
    }

    group_map = {
        "instrumentation": "🎵 Core Style", # Moving into Core to sit with Genre
        "genre": "🎵 Core Style",
        "type": "🎵 Core Style"
    }

    for cat in data['categories']:
        # Update Priority
        if cat['id'] in priority_map:
            cat['priority'] = priority_map[cat['id']]
        
        # Update UI Group
        if cat['id'] in group_map:
            cat['ui_group'] = group_map[cat['id']]

    # 3. ENRICH TOKENS (Make them fuller)
    # Format: "CatID:OptionID": "New Token"
    token_updates = {
        "performance_feel:energetic": "energetic driving feel",
        "performance_feel:dreamy": "dreamy ethereal atmosphere",
        "performance_feel:aggressive": "aggressive high-energy",
        "performance_feel:chill": "chill relaxed vibe",
        
        "groove:straight": "straight on-the-beat pocket",
        "groove:heavy_swing": "heavy drunk-swing feel",
        
        "sound_space:clean_and_modern": "pristine modern mix",
        "sound_space:lo_fi_and_warm": "warm lo-fi tape saturation",
        "sound_space:wide_cinematic": "expansive cinematic soundstage",
        "sound_space:close_intimate": "dry intimate close-mic sound",
        
        "rhythm:funk_ghost_notes": "tight drums with ghost notes",
        "rhythm:trap_hats": "rolling trap hi-hats",
        
        "instrumentation:bass_led": "bass-led", # Keep simple prefixes simple? Or make fuller? 
                                                # User example: "Bass-led" -> "Bass-led". Keep this one.
        "instrumentation:piano_led": "piano-driven",
    }

    count = 0
    for cat in data['categories']:
        for opt in cat['options']:
            key = f"{cat['id']}:{opt['id']}"
            if key in token_updates:
                opt['suno_token'] = token_updates[key]
                count += 1
    
    print(f"Updated {count} tokens.")

    # Save
    with open(KB_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    print("KB Enhanced Successfully.")

if __name__ == "__main__":
    enhance_data()
