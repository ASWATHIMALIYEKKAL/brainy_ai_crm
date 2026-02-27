"""
BrainyWorks – Campaign Rule Evaluator
Logic for evaluating lead conditions against campaign automation rules.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class RuleEvaluator:
    def evaluate(self, lead: Dict[str, Any], rule: Dict[str, Any]) -> bool:
        """
        Check if a lead meets the conditions of a campaign rule.
        Ex: IF status == 'Not Responded' AND last_contact_days > 3
        """
        try:
            conditions = rule.get("conditions", [])
            for cond in conditions:
                field = cond.get("field")
                operator = cond.get("operator")
                value = cond.get("value")
                
                lead_value = lead.get(field)
                
                if field == "last_contact_days":
                    last_contact = lead.get("last_contact_at")
                    if not last_contact:
                        lead_value = 999 # Treat as very old if never contacted
                    else:
                        lead_value = (datetime.utcnow() - last_contact).days

                if not self._compare(lead_value, operator, value):
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Rule Evaluation Error: {e}")
            return False

    def _compare(self, l_val, op, r_val) -> bool:
        if op == "==": return l_val == r_val
        if op == "!=": return l_val != r_val
        if op == ">": return l_val > r_val
        if op == "<": return l_val < r_val
        if op == "contains": return r_val in str(l_val)
        return False

# Singleton instance
rule_evaluator = RuleEvaluator()
