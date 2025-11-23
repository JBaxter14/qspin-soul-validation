#!/usr/bin/env python3
"""
Catastrophic Normalization Detection
Identifies and handles phase transitions in qSPIN/SOUL dynamics
Author: Dr. James Baxter
"""

import numpy as np

class CatastrophicNormalizationDetector:
    """Detect and prevent catastrophic phase transitions"""
    
    def __init__(self, threshold=0.5):
        self.threshold = threshold
        self.history = []
        self.interventions = 0
        
    def calculate_noise_to_drift(self, state):
        """
        Criterion A from paper
        Returns ratio of noise to drift - high values indicate approaching criticality
        """
        if len(self.history) < 2:
            return 0.0
            
        # Estimate noise (variance in recent states)
        recent_coherences = [h['mean_coherence'] for h in self.history[-10:]]
        noise = np.std(recent_coherences) if len(recent_coherences) > 1 else 0.0
        
        # Estimate drift (mean change)
        drift = abs(np.mean(np.diff(recent_coherences))) if len(recent_coherences) > 1 else 1.0
        
        return noise / (drift + 1e-10)
    
    def calculate_effective_curvature(self, state):
        """
        Criterion B - effective curvature measure
        High curvature indicates approaching singularity
        """
        entangle_matrix = state['entanglement']
        eigenvalues = np.linalg.eigvalsh(entangle_matrix)
        
        # Effective curvature from eigenvalue spread
        curvature = np.std(eigenvalues) / (np.mean(np.abs(eigenvalues)) + 1e-10)
        
        return curvature
    
    def check_criticality(self, state):
        """Check if approaching catastrophic normalization"""
        # Store state for history
        self.history.append({
            'mean_coherence': np.mean(state['coherence']),
            'entanglement': state['entanglement'].copy()
        })
        
        # Calculate criteria
        noise_to_drift = self.calculate_noise_to_drift(state)
        curvature = self.calculate_effective_curvature(state)
        
        # Combined criticality measure
        criticality = max(noise_to_drift, curvature)
        
        if criticality > self.threshold:
            self.interventions += 1
            return True, criticality
            
        return False, criticality
    
    def emergency_intervention(self, state):
        """
        Apply emergency control near criticality
        Prevents system collapse through rapid memory dissipation
        """
        # Rapid memory dissipation
        state['entanglement'] *= 0.5
        state['coherence'] = state['coherence'] * 0.7 + 0.3 * np.mean(state['coherence'])
        
        # Redistribute energy to maintain conservation
        total_before = np.sum(state['entanglement'])
        state['entanglement'] += np.eye(len(state['entanglement'])) * 0.1
        state['entanglement'] *= total_before / (np.sum(state['entanglement']) + 1e-10)
        
        return state
    
    def predict_time_to_catastrophe(self, state_history):
        """Estimate time until catastrophic normalization"""
        if len(state_history) < 3:
            return float('inf')
        
        # Extract criticality trend
        criticalities = []
        for state in state_history:
            _, crit = self.check_criticality(state)
            criticalities.append(crit)
        
        # Fit exponential growth
        if len(criticalities) > 3:
            times = np.arange(len(criticalities))
            log_crit = np.log(np.array(criticalities) + 1e-10)
            slope, _ = np.polyfit(times, log_crit, 1)
            
            if slope > 0:
                # Extrapolate to threshold
                current_crit = criticalities[-1]
                time_to_threshold = (np.log(self.threshold) - np.log(current_crit)) / slope
                return max(0, time_to_threshold)
        
        return float('inf')
