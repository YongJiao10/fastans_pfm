import sys, os
import numpy as np
import pickle
import nibabel as nib


ROOT_DIR = '/home/yojiao/FASTANS'
FASTANS_installation_folderpath = f'{ROOT_DIR}/FASTANS'
resources_folderpath = os.path.join(FASTANS_installation_folderpath, 'resources')
subjects_derivatives = '/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_sur_ziyan/'


# Full path to output folder
output_folderpath = f'{ROOT_DIR}/PFM'
# Prepare output directory
os.makedirs(output_folderpath, exist_ok=True)



# sys.path.append(os.path.join(FASTANS_installation_folderpath, 'code'))
# os.chdir(os.path.join(FASTANS_installation_folderpath, 'code'))
# import FASTANS

# Preprocessed functional (resting-state) timecourses (.dtseries.nii file; 32k_fs_LR space)
functional_data_filepath = f'{subjects_derivatives}/sub-1030/func/sub-1030_task-rest_run-01_space-fsLR_den-91k_bold.dtseries.nii'

# Subject midthickness surfaces (.surf.gii files; 32k_fs_LR space)
surface_midthickness_left_filepath = f'{subjects_derivatives}/sub-1030/anat/sub-1030_hemi-L_space-fsLR_den-32k_midthickness.surf.gii'
surface_midthickness_right_filepath = f'{subjects_derivatives}/sub-1030/anat/sub-1030_hemi-R_space-fsLR_den-32k_midthickness.surf.gii'


def load_cifti_values(cifti_filepath):
    """
    Load values from a CIFTI file and return a cortex-length (64984) vector or
    a 2D array with columns aligned to the HCP 32k_fs_LR cortex blueprint.

    Notes
    -----
    - If the incoming CIFTI contains only cortical data (59412 vertices), this
      function pads it to 64984 using the cortex template mask.
    - Works for ``.dlabel.nii``, ``.dscalar.nii`` and ``.dtseries.nii``.

    Parameters
    ----------
    cifti_filepath : str
        Path to a CIFTI-2 file.

    Returns
    -------
    numpy.ndarray
        1D array (64984,) for a single map or 2D array (T, 64984) for series.
    """


    cifti_template_cortex_filepath = os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii')

    # Load cortex template mask (0/1 per surface vertex; length 64984).
    cifti_template_cortex = nib.load(cifti_template_cortex_filepath)
    cifti_template_cortex_values = cifti_template_cortex.get_fdata()[0]

    # Load data and pick the brainmodel axis mask to extract cortical vertices.
    cifti = nib.load(cifti_filepath)
    cifti_brainmodelaxis = cifti.header.get_axis(1)

    cifti_values = cifti.get_fdata()
    cifti_values = cifti_values[:, cifti_brainmodelaxis.surface_mask]

    if cifti_values.shape[0] == 1:
        # Single map -> flatten to 1D
        cifti_values = cifti_values[0]

        if len(cifti_values) == 59412:
            # Pad to 64984 by placing values at cortical indices in the template.
            cifti_values_tmp = np.zeros(64984)
            cifti_values_tmp[cifti_template_cortex_values == 1] = cifti_values
            cifti_values = cifti_values_tmp

    elif cifti_values.shape[0] > 1:
        # Multi-map (e.g., dtseries). Align each row to cortex blueprint length.
        if cifti_values.shape[1] == 59412:
            cifti_values_tmp = np.zeros([cifti_values.shape[0], 64984])
            for i in np.arange(cifti_values.shape[0]):
                cifti_values_tmp[i, cifti_template_cortex_values == 1] = cifti_values[i, :]
            cifti_values = cifti_values_tmp

    return cifti_values

def array_to_cifti_dscalar(array, cifti_template_filepath, output_filepath):
    """
    Save a 1D array to a ``.dscalar.nii`` by converting through an intermediate text file.

    Parameters
    ----------
    array : array_like
        Vector of length 64984 (cortex blueprint).
    cifti_template_filepath : str
        CIFTI file providing the target header/axes (e.g., CORTEX.32k_fs_LR).
    output_filepath : str
        Destination ``*.dscalar.nii`` path (directories will be created).

    Side Effects
    ------------
    Uses ``wb_command -cifti-convert -from-text`` and removes the temporary text.
    """

    output_path = os.path.split(output_filepath)[0]
    output_filename = os.path.split(output_filepath)[1].replace('.dscalar.nii', '')

    os.makedirs(output_path, exist_ok=True)

    np.savetxt(os.path.join(output_path, output_filename + '.txt'), array)

    os.system('wb_command -cifti-convert -from-text {} {} {}'.format(
        os.path.join(output_path, output_filename + '.txt'),
        cifti_template_filepath,
        output_filepath))

    os.system('rm ' + os.path.join(output_path, output_filename + '.txt'))

def fast_pfm(timeseries_filepath, parcellation, output_folderpath, surface_midthickness_left_filepath, surface_midthickness_right_filepath):
    """
    Fast precision functional mapping (PFM) using published priors.

    Given a vertexwise (dtseries) timeseries, project it into prior network
    timecourses, z-score both spaces, compute weights (correlations), and assign
    each vertex to its most likely network. Post-process with cluster cleanup
    and dilation to remove holes and re-serialize as a clean ``.dlabel.nii``.

    Parameters
    ----------
    timeseries_filepath : str
        Input CIFTI dtseries path (surface-aligned; 32k_fs_LR).
    parcellation : {'Lynch2024', 'Hermosillo2024'}
        Choice of priors/labels.
    output_folderpath : str
        Output directory.
    surface_midthickness_left_filepath, surface_midthickness_right_filepath : str
        Surfaces used by Workbench for cluster/dilation ops.

    Outputs
    -------
    - ``PFM_<parcellation>priors.dlabel.nii`` (final network map)
    - Intermediate files are removed.
    """

    if parcellation == 'Lynch2024':
        priors_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Lynch2024', 'Lynch2024_priors.pickle')
        labels_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Lynch2024', 'Lynch2024_LabelList.txt')
    elif parcellation == 'Hermosillo2024':
        priors_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Hermosillo2024', 'Hermosillo2024_priors.pickle')
        labels_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Hermosillo2024', 'Hermosillo2024_LabelList.txt')

    cifti_template_cortex = load_cifti_values(os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'))

    with open(priors_filepath, 'rb') as read_obj:
        priors = pickle.load(read_obj)

    timeseries = load_cifti_values(timeseries_filepath)
    timeseries_means = timeseries.mean(axis=0, keepdims=True)
    timeseries_stds = timeseries.std(axis=0, keepdims=True)
    timeseries_standardized = (timeseries - timeseries_means) / timeseries_stds

    prior_timeseries = np.matmul(priors, np.transpose(timeseries))
    prior_timeseries_means = prior_timeseries.mean(axis=1, keepdims=True)
    prior_timeseries_stds = prior_timeseries.std(axis=1, keepdims=True)
    prior_timeseries_standardized = (prior_timeseries - prior_timeseries_means) / prior_timeseries_stds

    network_weights = np.matmul(prior_timeseries_standardized, timeseries_standardized) / (len(timeseries_standardized) - 1)

    network_labels = np.argmax(network_weights, axis=0)
    network_labels = network_labels + 1

    array_to_cifti_dscalar(network_labels,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'))

    os.system('wb_command -cifti-label-import {} {} {}'.format(
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'),
                labels_filepath,
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii')))

    pfm_data = load_cifti_values(os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii'))
    pfm_labels = np.unique(pfm_data)
    pfm_data_new = np.zeros(len(pfm_data))

    for i in pfm_labels:
        pfm_data_tmp = pfm_data.copy()
        pfm_data_tmp[pfm_data != i] = 0

        array_to_cifti_dscalar(pfm_data_tmp,
                               os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                               os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors_network' + str(i) + '.dscalar.nii'))

        os.system('wb_command -cifti-find-clusters {} 0 50 0 50 COLUMN {} -left-surface {} -right-surface {} -merged-volume'.format(
            os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors_network' + str(i) + '.dscalar.nii'),
            os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors_network' + str(i) + '.dscalar.nii'),
            surface_midthickness_left_filepath,
            surface_midthickness_right_filepath))

        network_data = load_cifti_values(os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors_network' + str(i) + '.dscalar.nii'))
        network_data[network_data != 0] = i
        pfm_data_new = pfm_data_new + network_data

        os.system('rm ' + os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors_network' + str(i) + '.dscalar.nii'))

    array_to_cifti_dscalar(pfm_data_new,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'))

    os.system('wb_command -cifti-label-import {} {} {}'.format(
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'),
                labels_filepath,
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii')))

    os.system('wb_command -cifti-dilate {} COLUMN 50 50 -left-surface {} -right-surface {} {} -nearest'.format(
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii'),
                surface_midthickness_left_filepath,
                surface_midthickness_right_filepath,
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii')))

    pfm_data_new = load_cifti_values(os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii'))
    pfm_data_new[cifti_template_cortex == 0] = 0

    array_to_cifti_dscalar(pfm_data_new,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'))

    os.system('wb_command -cifti-label-import {} {} {}'.format(
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'),
                labels_filepath,
                os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dlabel.nii')))

    os.system('rm ' + os.path.join(output_folderpath, 'PFM_' + parcellation + 'priors.dscalar.nii'))


# Lynch 2024 parcellation
fast_pfm(functional_data_filepath,
        'Lynch2024',
        output_folderpath,
        surface_midthickness_left_filepath,
        surface_midthickness_right_filepath)