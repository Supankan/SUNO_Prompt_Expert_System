import json

def patch_kb():
    kb_path = 'data/knowledge_base.json'
    with open(kb_path, 'r') as f:
        data = json.load(f)

    # 1. Add Rules if not present or overwrite
    data['rules'] = [
        {
            "trigger_params": ["harmonic_pace", "chord_type"],
            "template": "{harmonic_pace} {chord_type} changes",
            "priority_override": 6
        },
        {
            "trigger_params": ["vocal_style", "gender"],
            "template": "{vocal_style} {gender} vocals",
            "priority_override": 3
        }
    ]

    # 2. Add new categories for the second rule
    existing_ids = [c['id'] for c in data['categories']]
    
    if "vocal_style" not in existing_ids:
        data['categories'].append({
            "id": "vocal_style",
            "name": "Vocal Style",
            "priority": 20,
            "ui_group": "🎤 Vocals",
            "options": [
                {"id": "whispering", "label": "Whispering", "suno_token": "whispering", "param_type": "vocal_style"},
                {"id": "shouting", "label": "Shouting", "suno_token": "shouting", "param_type": "vocal_style"},
                {"id": "angelic", "label": "Angelic", "suno_token": "angelic", "param_type": "vocal_style"}
            ]
        })
        print("Added 'vocal_style' category.")
        
    if "gender" not in existing_ids:
        data['categories'].append({
            "id": "gender",
            "name": "Voice Gender",
            "priority": 21,
            "ui_group": "🎤 Vocals",
            "options": [
                {"id": "male", "label": "Male", "suno_token": "male", "param_type": "gender"},
                {"id": "female", "label": "Female", "suno_token": "female", "param_type": "gender"}
            ]
        })
        print("Added 'gender' category.")

    with open(kb_path, 'w') as f:
        json.dump(data, f, indent=2)
    print("KB patched successfully.")

if __name__ == "__main__":
    patch_kb()
