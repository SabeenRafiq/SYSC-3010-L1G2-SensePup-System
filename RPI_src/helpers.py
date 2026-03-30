"""
Filename: helpers.py
Author: Amelia Percival
Date: 2026, March 19th
Version: 1.0
Description: This script contains common functions to be reused across all nodes
"""

def updateDictRecursively(d, u):
        """Helper function to update dictionary recursively
        
        Parameters: d (dict): dictionary to be updated
                    u (dict): dictionary to update with
        """
        for k, v in u.items():
            if isinstance(v, dict):
                d[k] = updateDictRecursively(d.get(k, {}), v)
            else:
                d[k] = v
        return d