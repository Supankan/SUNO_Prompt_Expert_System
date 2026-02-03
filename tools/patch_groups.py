# tools/patch_groups.py
import json

GROUP_MAPPING = {
    "Performance": "✨ Vibe & Mood",
    "Feel": "✨ Vibe & Mood",
    "Sound": "🎛️ Production",
    "Space": "🎛️ Production",
    "Instrumentation": "🎸 Instruments",
    "Rhythm": "🥁 Rhythm",
    "Groove": "🥁 Rhythm",
    "Harmonic": "🎼 Theory",
    "Chord": "🎼 Theory"
}

def patch():
    with open('data/knowledge_base.json', 'r') as f:
        data = json.load(f)

    for cat in data['categories']:
        # Default group
        cat['ui_group'] = "⚙️ Other"
        
        # Assign group based on name
        for keyword, group in GROUP_MAPPING.items():
            if keyword in cat['name']:
                cat['ui_group'] = group
                break

    with open('data/knowledge_base.json', 'w') as f:
        json.dump(data, f, indent=2)
    print("✅ JSON patched with UI groups.")

if __name__ == "__main__":
    patch()