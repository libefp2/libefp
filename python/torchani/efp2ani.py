#import os
import numpy as np
from efp_corrected_ani import run_ani_energy_calculation

def get_ani_energy(species, coordinates, elecpots):

    nfrag_atoms = len(species)
    ani_input = []

    for i in range(nfrag_atoms):

        at = []
        at.append(species[i])
        at.append(coordinates[i,0])
        at.append(coordinates[i,1])
        at.append(coordinates[i,2])
        at.append(elecpots[i])
        ani_input.append(at)

    energy, gradient = run_ani_energy_calculation(np.array(ani_input))

    return (energy, gradient)


