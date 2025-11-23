#!/usr/bin/env python3
"""
Core PIAN (Perturbation-Integration-Agitation-Normalization) cycle dynamics
From the qSPIN/SOUL theoretical framework
Author: Dr. James Baxter
"""

import numpy as np
from collections import deque

class TheoreticalLedger:
    """Implementation of qSPIN/SOUL ledger dynamics"""
    
    def __init__(self, n_particles=100):
        self.n_particles = n_particles
        self.memory = np.zeros(n_particles)  # Accumulated memory (dark matter analog)
        self.baseline = 0.1  # Dark energy analog (ρ_Λ)
        self.g_factor = 0.94  # Growth suppression from theory
        self.tau_memory = 1e-6  # Memory timescale
        self.agitation_threshold = 0.3
        self.normalization_count = 0
        self.history = []
        
    def pian_cycle(self, perturbation, dt):
        """
        Execute PIAN cycle:
        P - Perturbation input
        I - Integration with memory
        A - Agitation (variance)
        N - Normalization if threshold exceeded
        """
        # P: Perturbation input
        # I: Integration with memory
        self.memory = self.memory * np.exp(-dt/self.tau_memory) + perturbation * dt
        
        # A: Agitation (variance)
        variance = np.var(self.memory)
        
        # N: Normalization if threshold exceeded
        if variance > self.agitation_threshold:
            self.memory *= 0.5  # Catastrophic normalization
            self.normalization_count += 1
            
        # Store state
        total_memory = np.mean(np.abs(self.memory))
        self.history.append({
            'memory': total_memory,
            'variance': variance,
            'baseline': self.baseline
        })
        
        return total_memory + self.baseline
    
    def get_memory_evolution(self, perturbations, timesteps, dt=1e-7):
        """Evolve memory through multiple timesteps"""
        results = []
        for t in range(timesteps):
            if t < len(perturbations):
                pert = perturbations[t]
            else:
                pert = np.random.randn(self.n_particles) * 0.1
            
            ledger_value = self.pian_cycle(pert, dt)
            results.append({
                'time': t * dt,
                'ledger_value': ledger_value,
                'memory_mean': np.mean(self.memory),
                'memory_variance': np.var(self.memory),
                'normalizations': self.normalization_count
            })
        
        return results

class PIANDynamics:
    """Base class for PIAN cycle implementation"""
    
    def __init__(self, n_particles, tau_memory=1e-6):
        self.n_particles = n_particles
        self.tau_memory = tau_memory
        self.ledger_history = deque(maxlen=1000)
        self.integrated_perturbations = np.zeros(n_particles)
        self.agitation_threshold = 0.3
        self.normalization_events = 0
        
    def update_ledger(self, state, dt):
        """Implement true PIAN dynamics"""
        # P: Perturbation detection
        perturbation = self.detect_perturbations(state)
        
        # I: Integration with finite lag (memory accumulation)
        self.integrated_perturbations += perturbation * dt
        self.integrated_perturbations *= np.exp(-dt/self.tau_memory)
        
        # A: Agitation calculation (variance growth)
        variance = np.var(self.integrated_perturbations)
        
        # N: Normalization when threshold exceeded
        if variance > self.agitation_threshold:
            self.integrated_perturbations *= 0.7
            self.normalization_events += 1
            
        ledger_value = np.mean(np.abs(self.integrated_perturbations))
        self.ledger_history.append(ledger_value)
        
        return self.integrated_perturbations, variance
    
    def detect_perturbations(self, state):
        """Detect deviations from equilibrium"""
        # Override in specific implementations
        return np.zeros(self.n_particles)
