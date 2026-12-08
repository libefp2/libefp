import torch
import os
from ase import Atoms
import numpy as np
import torchani

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Unit conversion constants
BOHR_TO_ANGSTROM = 0.529177
HARTREE_PER_EV = 1.0 / 27.211
HARTREE_PER_KCAL_MOL = 1.0 / 627.509

def load_models(retrained_ani):
    
    if not os.path.isabs(retrained_ani):
        module_dir = os.path.dirname(os.path.abspath(__file__))
        retrained_ani = os.path.join(module_dir, retrained_ani)

    model_ani1x = torchani.models.ANI1x(periodic_table_index=False).to(device)
    model_ani1x.eval()
    
    model_net = torch.load(retrained_ani, map_location=device, weights_only = False)
    model_net.eval()

    return model_ani1x, model_net

def compute_energy_and_gradient(coordinates, elecpots, cspecies, model_ani1x, model_net):

    org_ani_energy = model_ani1x((cspecies,coordinates)).energies
    _, corrected_ani = model_net((cspecies, coordinates, elecpots))

    total_energy = org_ani_energy + corrected_ani

    gradient = torch.autograd.grad(total_energy.sum(), coordinates)[0]
    gradient = gradient.detach().cpu().numpy().squeeze(0)

    return total_energy.item(), gradient

def run_ani_energy_calculation(ani_input):
    
    print(os.getcwd())

    print(os.path.abspath('ANIMM_LZ5_03K_model.pt'))
    model_ani1x, model_net = load_models('ANIMM_LZ5_03K_model.pt')

    # check units !!!
    # PyLIBEFP providing the coordinates and electrostatic potential
    coordinates= ani_input[:,1:4].astype(np.float32) 
    elecpots = ani_input[:,4].astype(np.float32) 
    symbols = ani_input[:,0]

    geometry = torch.tensor(coordinates, requires_grad=True, device=device).unsqueeze(0)

    structure = Atoms(symbols=symbols, positions=coordinates)
    
    species = structure.get_atomic_numbers()  
    species_converter = torchani.SpeciesConverter(['H', 'C', 'N', 'O'])
    species_pt = torch.tensor(species, dtype=torch.long).unsqueeze(0)
    cspecies = species_converter((species_pt, geometry)).species
    
    elpots = torch.tensor(elecpots, dtype=torch.float32, device=device).view(1, -1, 1)

    energy, gradient = compute_energy_and_gradient(
        geometry, elpots, cspecies,
        model_ani1x, model_net
    )

    return energy, gradient

    
