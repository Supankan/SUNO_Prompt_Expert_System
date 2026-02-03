import json
from typing import List, Dict, Set
from schemas import KnowledgeBase, PromptOption

class SunoExpertSystem:
    def __init__(self, kb_path: str):
        self.kb_path = kb_path
        self.knowledge_base = self._load_knowledge_base()

    def _load_knowledge_base(self) -> KnowledgeBase:
        with open(self.kb_path, 'r') as f:
            data = json.load(f)
        return KnowledgeBase(**data)

    def get_categories(self):
        return sorted(self.knowledge_base.categories, key=lambda c: c.priority)

    def process_selections(self, user_selections: Dict[str, str]) -> str:
        """
        Advanced Inference Step:
        1. Gather all active options.
        2. Apply Fusion Rules (e.g., merge Speed + Chord Type).
        3. Assemble final string.
        """
        
        # 1. Gather all selected Option objects
        active_options: List[PromptOption] = []
        for cat in self.knowledge_base.categories:
            if cat.id in user_selections:
                opt_id = user_selections[cat.id]
                option = next((o for o in cat.options if o.id == opt_id), None)
                if option:
                    active_options.append(option)

        # 2. Apply Logic Fusion
        # We pass the list of objects, and the method returns a list of text tokens.
        final_tokens = self._apply_fusion_rules(active_options)

        # 3. Assemble
        return ", ".join(final_tokens)

    def _apply_fusion_rules(self, options: List[PromptOption]) -> List[str]:
        """
        The 'Expert' Brain.
        Now purely data-driven: matches rules from KnowledgeBase.
        """
        final_tokens_with_priority = []
        processed_ids: Set[str] = set()

        # 1. Map param_type -> Option (for fast lookup by rules)
        active_params = {opt.param_type: opt for opt in options if opt.param_type}

        # 2. Iterate over KnowledgeBase Rules
        for rule in self.knowledge_base.rules:
            # Check if all triggers are present 
            # AND none of the required options have been consumed by a higher-priority rule
            if all(pt in active_params and active_params[pt].id not in processed_ids for pt in rule.trigger_params):
                
                # Build the replacement string using the template
                # e.g. "{harmonic_pace} {chord_type}" -> "slow triad"
                format_args = {pt: active_params[pt].suno_token for pt in rule.trigger_params}
                fused_text = rule.template.format(**format_args)
                
                # Determine priority
                # Use override if set, otherwise default to a reasonable middle ground (e.g. 10)
                prio = rule.priority_override if rule.priority_override is not None else 10
                
                final_tokens_with_priority.append((prio, fused_text))
                
                # Mark these options as "consumed"
                for pt in rule.trigger_params:
                    processed_ids.add(active_params[pt].id)

        # 3. Handle remaining options (Default Fallback)
        
        # Build option_id -> priority map for remaining lookups
        opt_priority_map = {}
        for cat in self.knowledge_base.categories:
            for opt in cat.options:
                opt_priority_map[opt.id] = cat.priority

        for opt in options:
            if opt.id not in processed_ids:
                prio = opt_priority_map.get(opt.id, 99)
                final_tokens_with_priority.append((prio, opt.suno_token))
        
        # 4. Sort by priority and return strings
        final_tokens_with_priority.sort(key=lambda x: x[0])
        return [t[1] for t in final_tokens_with_priority]

        # ... inside class SunoExpertSystem ...

    def get_valid_options(self, category_id: str, current_selections: Dict[str, str]) -> List[str]:
        """
        Returns only the option IDs that are allowed based on current constraints.
        """
        # 1. Identify all currently active constraints
        banned_ids = set()
        
        for sel_cat_id, sel_opt_id in current_selections.items():
            # Find the option object for the current selection
            cat = next((c for c in self.knowledge_base.categories if c.id == sel_cat_id), None)
            if cat:
                opt = next((o for o in cat.options if o.id == sel_opt_id), None)
                if opt:
                    # Add its enemies to the banned list
                    banned_ids.update(opt.incompatible_with)

        # 2. Filter the requested category
        category = next((c for c in self.knowledge_base.categories if c.id == category_id), None)
        if not category:
            return []

        # Return options that are NOT in the banned list
        # We also ensure we don't ban the option that is currently selected (to prevent UI lockouts)
        valid_options = []
        for opt in category.options:
            if opt.id not in banned_ids or (category_id in current_selections and current_selections[category_id] == opt.id):
                valid_options.append(opt.label)
        
        return valid_options