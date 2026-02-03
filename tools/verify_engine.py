import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from inference_engine import SunoExpertSystem

def verify():
    print("Loading Engine...")
    kb_path = os.path.join("data", "knowledge_base.json")
    engine = SunoExpertSystem(kb_path)
    
    print("Running Tests...\n")
    
    # TEST 1: Harmony Fusion
    selections_1 = {
        "harmonic_pace": "slow_changes",
        "chord_type": "simple_triads"
    }
    result_1 = engine.process_selections(selections_1)
    print(f"Test 1 (Harmony):\nInput: {selections_1}\nResult: '{result_1}'")
    
    assert "slow triad changes" in result_1
    print("✅ Passed Test 1\n")
    
    # TEST 2: Vocal Fusion (New Concept)
    selections_2 = {
        "vocal_style": "whispering",
        "gender": "male"
    }
    result_2 = engine.process_selections(selections_2)
    print(f"Test 2 (Vocals):\nInput: {selections_2}\nResult: '{result_2}'")
    
    assert "whispering male vocals" in result_2, f"Expected 'whispering male vocals' but got '{result_2}'"
    print("✅ Passed Test 2\n")
    
    # TEST 3: No Fusion (Unrelated items)
    selections_3 = {
        "performance_feel": "energetic",
        "instrumentation": "guitar_led"
    }
    result_3 = engine.process_selections(selections_3)
    print(f"Test 3 (No Fusion):\nInput: {selections_3}\nResult: '{result_3}'")
    
    # Should use default priorities. Energetic (p=1), Guitar-led (p=3)
    assert "energetic" in result_3 and "guitar-led" in result_3
    print("✅ Passed Test 3\n")

if __name__ == "__main__":
    verify()
