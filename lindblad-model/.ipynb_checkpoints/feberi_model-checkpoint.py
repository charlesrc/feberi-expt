import matplotlib.pyplot as plt
import numpy as np
from IPython.display import clear_output
from matplotlib import cm
from qutip import *
import matplotlib.style as style
import seaborn as sns
from utils import *

def run_model(gamma1_array, current_array, omega_rabi_array, fwhm_array, gamma2_array, tlist, 
              base_dir = "/Users/crc/MIT Dropbox/Charles Roques-Carmes/Research projects/FEBERI/model",
             N = 10, delta_range = 2, active_tlist = False):
    '''
        gamma1_array, current_array, omega_rabi_array, fwhm_array, gamma2_array: arrays over which the sweep is ran
        t_list : times over which simulation is carried
        N is number of point in inhomogeneous broadening sampling
        delta_range is the sampled range 
    '''

    T1_array = 1. / np.array(gamma1_array) / 2.
    T2_array = 1. / (np.array(gamma2_array) + np.array(gamma1_array))
    FWHMf_array = np.array(fwhm_array) / 2. / np.pi
    T2star_array = 2.*np.sqrt(np.log(2.))/np.pi/np.array(FWHMf_array)

    print(f"T1_array: min = {T1_array.min():.4e}, max = {T1_array.max():.4e}")
    print(f"T2_array: min = {T2_array.min():.4e}, max = {T2_array.max():.4e}")
    print(f"T2star_array: min = {T2star_array.min():.4e}, max = {T2star_array.max():.4e}")

    # print(T2star_array <= T2_array)
    # Sanity check
    # if not (np.all(T2star_array <= T2_array)):
    #     print("Sanity check failed: skipping sweep.")
    #     return  # or `continue` if inside a loop

    # print("Sanity check passed.")
        
    # init state
    psi0 = basis(2, 0)
    
    # Operators
    #June 20 Aviv's changes: removed factor of 1/2 from the sigma definitions
    sx = sigmax() #/ 2
    sp = sigmap() #/ 2
    sm = sigmam() #/ 2
    sz = sigmaz() #/ 2
    
    shape = (
        len(gamma1_array),
        len(omega_rabi_array),
        len(fwhm_array),
        len(gamma2_array),
        len(tlist),
    )
    
    result_array = np.zeros(shape)
    result_ref_array = np.zeros(shape)
    
    for m, gamma1 in enumerate(gamma1_array):
        for k, omega_rabi in enumerate(omega_rabi_array):
            for j, fwhm in enumerate(fwhm_array):
                # Convert FWHM to standard deviation
                sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
                delta_z_vals = np.linspace(-delta_range * sigma, delta_range * sigma, N)
                weights = np.exp(-0.5 * ((delta_z_vals) / sigma) ** 2)
                weights /= np.sum(weights)  # Normalize weights
    
                for i, gamma2 in enumerate(gamma2_array):
                    results = np.zeros_like(tlist)
                    results_ref = np.zeros_like(tlist)
    
                    c_ops = []
                    
                    #June 20 Aviv's changes: removed factor of sqrt(2) from the jump operators                    
                    c_ops.append(np.sqrt(gamma1) * sm) 
                    c_ops.append(np.sqrt(gamma1) * sp)
                    c_ops.append(np.sqrt(gamma2) * sz)

                    
                    T2_temp = 1. / (np.array(gamma2) + np.array(gamma1))
                    fwhmf = fwhm / 2. /np.pi
                    T2star_temp = 2.*np.sqrt(np.log(2.))/np.pi/fwhmf

                    T1_temp = 1/2./gamma1
                    print(f"T1 = {T1_temp:.4e}")
                    print(f"T2 = {T2_temp:.4e}")
                    print(f"T2star = {T2star_temp:.4e}")
                    print(f"Drive rate = {omega_rabi/2/np.pi:.4e}")

                    if active_tlist:
                        tlist = np.linspace(0, 5./2./gamma1, len(tlist))
                        print("Solving up to t= {0} ms".format(np.max(tlist)))

                    #Question by Aviv: should we change this to a random value drawn from a Gaussian?
                    for delta_z, w in zip(delta_z_vals, weights): 
                        # reference
                        
                        #June 20 Aviv's changes: Added factor 1/2 to delta_z below (two instances)
                        # June 30 Charles' change: corrected w factor missing
                        H = (delta_z / 2) * sz
                        sol = mesolve(H, psi0, tlist, c_ops, [sz])
                        results_ref += w*sol.expect[0]
    
                        # driven system
                        
                        #June 20 Aviv's changes: Added factor 1/2 to omega_rabi below 
                        # June 30 Charles' change: corrected w factor missing
                        H = (omega_rabi / 2) * sx + (delta_z / 2) * sz
                        sol = mesolve(H, psi0, tlist, c_ops, [sz])
                        results += w*sol.expect[0]
                        
    
                    result_array[m, k, j, i, :] = results
                    result_ref_array[m, k, j, i, :] = results_ref
    
                    clear_output(wait=True)
                    print(f"[{m + 1}][{len(gamma1_array)}]")
                    print(f"[{k + 1}][{len(omega_rabi_array)}]")
                    print(f"[{j + 1}][{len(fwhm_array)}]")
                    print(f"[{i + 1}][{len(gamma2_array)}]")
    
    # compute contrast as figure of merit
    n_points = len(tlist)
    contrast = (result_ref_array - result_array) / result_ref_array
    int_contrast = np.sum(contrast, axis=-1) / n_points
    max_contrast = np.max(contrast, axis=-1)

    # Example save_dict
    save_dict = {
        "result_array": result_array,
        "result_ref_array": result_ref_array,
        "gamma1_array": gamma1_array,
        "omega_rabi_array": omega_rabi_array,
        "fwhm_array": fwhm_array,
        "gamma2_array": gamma2_array,
        "tlist": tlist,
        "contrast": contrast,
        "int_contrast": int_contrast,
        "max_contrast": max_contrast,
        "current_array":current_array,
        "T1_array":T1_array, 
        "T2_array":T2_array,
        "FWHMf_array":FWHMf_array,
        "T2star_array":T2star_array,
    }
    
    # Metadata with description of sweep param names
    metadata = {
        "experiment": "feberi_sim",
        "sweep_order": "gamma1, omega_rabi, fwhm, gamma2",
    }
    
    # Save
    save_path = save_named_arrays(save_dict, metadata, base_dir=base_dir)
    return save_path, base_dir