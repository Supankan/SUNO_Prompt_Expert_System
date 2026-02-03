import json
import os
import re

# CONFIGURATION
INPUT_FILE = "data/raw_dump.txt"
KB_FILE = os.path.join("data", "knowledge_base.json")

def smart_merge():
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Error: {INPUT_FILE} not found.")
        return

    print("Loading existing Knowledge Base...")
    with open(KB_FILE, 'r', encoding='utf-8') as f:
        existing_kb = json.load(f)

    # Index existing data for fast lookup
    # Map: category_id -> Category Dict
    existing_cats = {c['id']: c for c in existing_kb.get('categories', [])}
    
    print("Parsing new data from raw_dump.txt...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_cat_id = None
    # We maintain a local list of categories to preserve order from the text file
    # for *new* categories, but we'll re-assemble the final list carefully.
    
    # We will build a structure of what the text file *says* the world looks like
    parsed_cats_order = []
    parsed_cats_data = {}

    priority_counter = 1

    for line in lines:
        text = line.strip()
        if not text: continue

        # Header Detection (Same heuristics as before)
        if text.isupper() and len(text) > 2:
            cat_id = text.lower().replace(" & ", "_").replace(" ", "_")
            current_cat_id = cat_id
            
            if cat_id not in parsed_cats_data:
                parsed_cats_order.append(cat_id)
                parsed_cats_data[cat_id] = {
                    "id": cat_id,
                    "name": text.title(),
                    "priority": priority_counter, # This might get overridden by existing priority
                    "options": [],
                    "ui_group": "⚙️ Other" # Default for new cats
                }
                priority_counter += 1
            
        elif current_cat_id:
            # It's an option
            opt_id = re.sub(r'[^a-zA-Z0-9]', '_', text.lower())
            opt_id = re.sub(r'_+', '_', opt_id).strip('_')[:20]
            
            # Basic token logic
            suno_token = text.lower()
            
            # Simple heuristic for token cleanup (optional, copied from original)
            if current_cat_id == "harmonic_pace":
                if "slow" in suno_token: suno_token = "slow"
                if "fast" in suno_token: suno_token = "fast"
            elif current_cat_id == "chord_type":
                if "triads" in suno_token: suno_token = "triad"

            option = {
                "id": opt_id,
                "label": text,
                "suno_token": suno_token,
                "param_type": None,
                "incompatible_with": []
            }
            parsed_cats_data[current_cat_id]["options"].append(option)

    print("Merging data...")
    
    final_categories = []
    
    # Strategy: 
    # 1. Iterate through the parsed categories (allows adding NEW categories from text)
    # 2. If category exists in DB, merge properties.
    # 3. If option exists in DB, merge properties.
    
    # Note: This approach implies that the text file is the SOURCE OF TRUTH for the *existence* of options.
    # If you want to keep options that are in JSON but NOT in text, you'd need a different loop.
    # Assumed Goal: Upgrade JSON with text file content, preserving JSON metadata.
    
    for cat_id in parsed_cats_order:
        new_cat_data = parsed_cats_data[cat_id]
        
        if cat_id in existing_cats:
            # EXISTING CATEGORY
            old_cat = existing_cats[cat_id]
            
            # Preserve metadata
            new_cat_data['priority'] = old_cat.get('priority', new_cat_data['priority'])
            new_cat_data['ui_group'] = old_cat.get('ui_group', "⚙️ Other")
            
            # Merge Options
            old_opts = {o['id']: o for o in old_cat.get('options', [])}
            merged_options = []
            
            for new_opt in new_cat_data['options']:
                if new_opt['id'] in old_opts:
                    # EXISTING OPTION: Keep the JSON metadata (param_type, incompat, etc)
                    old_opt = old_opts[new_opt['id']]
                    # We basically keep the old option entirely, maybe updating label if text changed?
                    # Let's trust the JSON for everything if ID matches, 
                    # but maybe update label if it looks "default" in JSON?
                    # Safest: Keep JSON version entirely to preserve 'param_type' edits.
                    merged_options.append(old_opt)
                else:
                    # NEW OPTION
                    merged_options.append(new_opt)
            
            new_cat_data['options'] = merged_options
            final_categories.append(new_cat_data)
            
            # Remove from existing_cats so we know we processed it
            del existing_cats[cat_id]
            
        else:
            # COMPLETELY NEW CATEGORY
            final_categories.append(new_cat_data)

    # 4. If there were categories in JSON that were NOT in text file (e.g. 'vocal_style'), 
    # we should probably keep them!
    for leftover_cat_id, leftover_cat in existing_cats.items():
        print(f"Keeping custom category not in dump: {leftover_cat['name']}")
        final_categories.append(leftover_cat)

    # Re-sort final categories by priority
    final_categories.sort(key=lambda x: x['priority'])

    # Update Knowledge Base
    existing_kb['categories'] = final_categories
    
    # Rules are preserved automatically since we modified existing_kb['categories'] in place-ish
    # or rather, we assigned a new list to the key 'categories'.
    
    with open(KB_FILE, 'w', encoding='utf-8') as f:
        json.dump(existing_kb, f, indent=2, ensure_ascii=False)

    print(f"✅ Smart Merge Complete. Saved to {KB_FILE}")

if __name__ == "__main__":
    smart_merge()
