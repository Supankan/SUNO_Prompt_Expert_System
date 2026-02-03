import json
import os
import re

# CONFIGURATION
INPUT_FILE = "data/raw_dump.txt"
OUTPUT_FILE = os.path.join("data", "knowledge_base.json")

def parse_text_to_json():
    categories = []
    current_cat = None
    
    # Priority counter to keep categories in order of appearance
    priority_counter = 1

    if not os.path.exists(INPUT_FILE):
        print(f"❌ Error: {INPUT_FILE} not found.")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        text = line.strip()
        
        # Skip empty lines
        if not text:
            continue

        # HEURISTIC 1: Check if line is a Header (All Caps)
        # We assume headers have at least 3 characters to avoid artifacts
        if text.isupper() and len(text) > 2:
            
            # Save the previous category if it exists
            if current_cat:
                categories.append(current_cat)
            
            # Create new category
            cat_id = text.lower().replace(" & ", "_").replace(" ", "_")
            current_cat = {
                "id": cat_id,
                "name": text.title(), # Convert "SOUND & SPACE" -> "Sound & Space"
                "priority": priority_counter,
                "options": []
            }
            priority_counter += 1
            print(f"Found Category: {text}")

        # HEURISTIC 2: It's an Option
        elif current_cat is not None:
            # Generate ID: "Clean and modern" -> "clean_modern"
            opt_id = re.sub(r'[^a-zA-Z0-9]', '_', text.lower())
            opt_id = re.sub(r'_+', '_', opt_id).strip('_')[:20] # Limit length

            # Default logic: Token is just the lowercase text
            # You can manually edit specific tokens in the JSON later
            suno_token = text.lower()
            
            # Special Handling for specific keywords (optional automation)
            param_type = None
            if current_cat["id"] == "harmonic_pace":
                param_type = "harmonic_pace"
                # Simplify token: "Slow changes" -> "slow"
                if "slow" in suno_token: suno_token = "slow"
                if "fast" in suno_token: suno_token = "fast"
            
            elif current_cat["id"] == "chord_type":
                param_type = "chord_type"
                if "triads" in suno_token: suno_token = "triad"

            option = {
                "id": opt_id,
                "label": text,
                "suno_token": suno_token,
                "param_type": param_type
            }
            
            current_cat["options"].append(option)

    # Append the final category
    if current_cat:
        categories.append(current_cat)

    # Wrap in the KnowledgeBase structure
    final_structure = {"categories": categories}

    # Write to JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(final_structure, f, indent=2)
    
    print(f"\n✅ Successfully generated {OUTPUT_FILE} with {len(categories)} categories.")

if __name__ == "__main__":
    parse_text_to_json()