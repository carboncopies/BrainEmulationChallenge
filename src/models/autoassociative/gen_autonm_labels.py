#!../../../venv/bin/python
# gen_autonm_labels.py
# Randal A. Koene, 20260410

# This script merges parallel Netmorph running as per the
# parallel_batch_test.py script and sample space exploration
# and label generation script by Marianna.

# TODO:
# - figure out modules or functions that can go into PythonClient
#
# E.g. Run this as: ./gen_autonm_labels.py -fitcpus -deleteresident

scriptversion='0.4.1'

import numpy as np
from datetime import datetime
from time import sleep
import json
import base64
import argparse
import sys
import os
from pathlib import Path
import pandas as pds
import copy
import psutil
import tqdm
import random
import subprocess
import glob

import vbpcommon as vbp
import pattern_capacity
from BrainGenix.BG_API import NES
from BrainGenix.Tools.BatchRun import BatchRun, LoadNetmorphConfiguration, ConnectClient

from sys import path
from pathlib import Path
path.insert(0, str(Path(__file__).parent.parent.parent)+'/components')
from NES_interfaces.KGTRecords import plot_weights

# Handle Arguments for Host, Port, etc
# Note that the "rerunfailed" option only operates as expected if used consistently on
# every re-run of the script on the same batch, because it depends on whether "failed"
# is tracked in 'batchinfo_completed.json' or not.
def get_Args():
    Parser = argparse.ArgumentParser(description="BrainGenix-API Batch Run Script")
    Parser.add_argument("-Host", default="localhost", type=str, help="Host to connect to")
    Parser.add_argument("-Port", default=8000, type=int, help="Port number to connect to")
    Parser.add_argument("-user", default="", type=str, help="BrainGenix API username (default: from the credentials file, see PythonClient/setup-credentials.sh)")
    Parser.add_argument("-password", default="", type=str, help="BrainGenix API password (better: use the credentials file)")
    Parser.add_argument("-UseHTTPS", default=False, type=bool, help="Enable or disable HTTPS")
    Parser.add_argument("-modelfile", default="nesvbp-autoassociative", type=str, help="File to read model instructions from")
    Parser.add_argument("-modelname", default="autoassociative", type=str, help="Stem name of neuronal circuit models to save")
    Parser.add_argument("-savemodels", action="store_true", help="Save generated sample models (def: False)")
    Parser.add_argument("-ExpsDB", default="./ExpsDB.json", type=str, help="Path to experiments database JSON file")
    Parser.add_argument("-Patterns", default=2, type=int, help="Number of patterns to encode and retrieve (def: 2)")
    Parser.add_argument("-PATTERNSIZE", default=8, type=int, help="Median number of neurons in each pattern (def: 8)")
    Parser.add_argument("-CUESIZE", default=4, type=int, help="Intended minimum cue size to retrieve patterns (def: 4)")
    Parser.add_argument("-PATTERNMAXSIZE", default=12, type=int, help="recall_patterns: largest pattern tried (def: 12)")
    Parser.add_argument("-CUEFRACTION", default=0.5, type=float, help="recall_patterns: fraction of a pattern's cues that must recall it (def: 0.5)")
    Parser.add_argument("-EMBEDMULTIPLE", default=2, type=int, help="Multiplier to embed engram neurons in larger population (def: 2)")
    Parser.add_argument("-Dt", default=1.0, type=float, help="Simulation step size in ms")
    Parser.add_argument("-STDP", action="store_true", help="Enable STDP")
    Parser.add_argument("-excel", default="NetmorphParOptim/ParameterSpace_700_samples.xlsx", type=str, help="Path to parameter samples Excel file")
    Parser.add_argument("-fitcpus", action="store_true", help="Fit batches to the number of logical CPUs available")
    Parser.add_argument("-deleteresident", action="store_true", help="Delete completed server-resident simulations to run more samples")
    Parser.add_argument("-batchlimit", default=0, type=int, help="Never run more than this many at once (def: 0, means no limit)")
    Parser.add_argument("-from_sample", default=0, type=int, help="Samples starting at line (def: 0)")
    Parser.add_argument("-to_sample", default=0, type=int, help="Samples up to line (def: 0, meaning all)")
    Parser.add_argument("-RCIncludeHeap", action="store_true", help="Include slow search of heap in resource check (def: False)")
    Parser.add_argument("-rerunfailed", action="store_true", help="Auto-rerun rather than mark failed samples (def: False)")
    Parser.add_argument("-randomseed", default=20240628, type=int, help="Specify a random seed (def: 20240628, 0: auto-pick)")
    Parser.add_argument("-NESsrc", default=os.path.expanduser("~/src/BrainGenix-NES"), type=str, help="NES source checkout the running NES server was built from, used to record versions (def: ~/src/BrainGenix-NES)")
    Parser.add_argument("-netmorphversion", default="", type=str, help="NetmorphCMake version to record (def: detect from NESsrc)")
    # Metadata of the stored Netmorph outputs (NES Docs/Metadata.md), so that anyone
    # who finds an output in NES storage can tell what it was for and what it scored.
    Parser.add_argument("-batch", default="", type=str, help="Batch name in each output's metadata (def: <excel stem>-RS<randomseed>)")
    Parser.add_argument("-tags", default="", type=str, help="Comma-separated tags in each output's metadata, e.g. paroptim,phase1 (Storage/List can filter on one)")
    Parser.add_argument("-description", default="", type=str, help="What the batch is for, in each output's metadata")
    Parser.add_argument("-keep", default="", type=str, help="Mark each labeled output do_not_delete, with this reason (def: no mark)")
    Parser.add_argument("-nometadata", action="store_true", help="Write no user metadata (NES still writes its own)")
    return Parser.parse_args()

# Load samples parameter values from Excel file, return data frame and column identifiers
# Spreadsheet columns this script applies, and label columns it may find and ignore.
# Any other column is an error, so that a misspelled header (e.g. 'dm.weight '
# with a trailing space) cannot silently fall back to a default value.
PARAMETER_COLUMNS = ['days', 'pyramidal', 'interneuron', 'minneuronseparation', 'shape.radius', 'shape.thickness', 'dm.weight']
LABEL_COLUMNS = ['usable_conns1', 'usable_conns2', 'usable_conns2_pyrint', 'robust_patterns', 'robust_patterns_seeds',
                 'recall_patterns', 'recall_patterns_seeds']

def get_sample_data(Args)->tuple:
    df = pds.read_excel(open(Args.excel,'rb'))
    # Strip stray spaces from headers: a header like 'dm.weight ' would
    # otherwise not match its parameter name.
    df.columns = [str(c).strip() for c in df.columns]
    unknown = [c for c in df.columns if c not in PARAMETER_COLUMNS + LABEL_COLUMNS and not c.startswith('Pred_')]
    if unknown:
        print('Error: unrecognized spreadsheet columns %s. Known parameters: %s' % (unknown, PARAMETER_COLUMNS))
        exit(1)
    print('Parameters taken from the spreadsheet: %s' % [c for c in PARAMETER_COLUMNS if c in df.columns])
    print('Parameters using script defaults: %s' % [c for c in PARAMETER_COLUMNS if c not in df.columns])
    print(df.head(10))
    print(df.shape)
    return df, df.columns

# Version of the NES checkout and its NetmorphCMake submodule. This is the
# source tree, so it is only right if the running NES was built from it.
def get_build_versions(Args)->dict:
    def git(repo:str, *gitargs)->str:
        try:
            return subprocess.run(['git', '-C', repo]+list(gitargs), capture_output=True, text=True, check=True).stdout.strip()
        except Exception:
            return 'unknown'
    versions = {
        'nes_commit': git(Args.NESsrc, 'rev-parse', '--short', 'HEAD'),
        'netmorph_version': Args.netmorphversion,
    }
    if not versions['netmorph_version']:
        versions['netmorph_version'] = git(os.path.join(Args.NESsrc, 'ThirdParty', 'NetmorphCMake'), 'describe', '--tags', '--always')
    return versions

# Read the synapse contact formula and random seed from a Netmorph _report file
# (plain or zstd-compressed).
def read_netmorph_report(outputdir:str)->dict:
    info = {'synapse_contact_fraction': 'unknown', 'report_randomseed': 'unknown'}
    reports = glob.glob(os.path.join(outputdir, '*_report')) + glob.glob(os.path.join(outputdir, '*_report.zst'))
    if len(reports) != 1:
        return info
    try:
        if reports[0].endswith('.zst'):
            text = subprocess.run(['zstd', '-dc', reports[0]], capture_output=True, text=True, errors='replace').stdout
        else:
            with open(reports[0], errors='replace') as f:
                text = f.read()
        for line in text.splitlines():
            if '(synapse_contact_fraction):' in line:
                info['synapse_contact_fraction'] = line.split('):', 1)[1].strip()
            elif line.startswith('random seed set to'):
                info['report_randomseed'] = line.split('random seed set to', 1)[1].strip()
    except Exception:
        pass
    return info

# Usable connections interpretation
# --- Based on the version in autoassociative_connectome_myg.py
def usable_connections_method1(MySim)->int:
    global batchrun
    # Get connectome
    response = 'not returned'
    try:
        response = MySim.GetAbstractConnectome(Sparse=True, Pause_s=0.1)
        batchrun.RTsuccess('getabsconn')
    except Exception as e:
        print('NES error: failed to receive abstract model connectome')
        batchrun.RTfailed('getabsconn_failed', 'Response: %s, Exception: %s' % (str(response), str(e)) )
        return -1
    PrePostNumReceptors = response['PrePostNumReceptors']
    Regions = response['Regions']
    NeuronTypes = response['Types']
    def RegionByNeuronID(NeuronID:int)->str:
        for reg in list(Regions.keys()):
            if NeuronID in Regions[reg]:
                return reg
        return 'unknown'

    PreRegions = {}
    for preidx, postidx, reccnt in PrePostNumReceptors:
        prereg = RegionByNeuronID(preidx)
        postreg = RegionByNeuronID(postidx)
        if prereg not in PreRegions:
            PreRegions[prereg] = {}
        if postreg not in PreRegions[prereg]:
            PreRegions[prereg][postreg] = 1
        else:
            PreRegions[prereg][postreg] += 1

    Neuron2RegionMap = {}
    for reg in Regions:
        for n in Regions[reg]:
            Neuron2RegionMap[n] = reg

    def SetAll(TheList:list, Value:int):
        for i in range(len(TheList)):
            TheList[i][2] = Value

    def SetOneByPost(TheList:list, PostID:int, Value:int):
        for i in range(len(TheList)):
            if TheList[i][1]==PostID:
                TheList[i][2] = Value

    def SetOneByPre(TheList:list, PreID:int, Value:int):
        for i in range(len(TheList)):
            if TheList[i][0]==PreID:
                TheList[i][2] = Value

    def PostIs(TheList:list, PostID:int)->int:
        for i in range(len(TheList)):
            if TheList[i][1]==PostID:
                return TheList[i][2]
        return 0

    def PreIs(TheList:list, PreID:int)->int:
        for i in range(len(TheList)):
            if TheList[i][0]==PreID:
                return TheList[i][2]
        return 0
    Neuron2Neuron = copy.deepcopy(PrePostNumReceptors)
    SetAll(Neuron2Neuron, 1)
    def ActiveInputsTo(NeuronID:int)->list:
        res = []
        for pre, post, active in Neuron2Neuron:
            if active>0 and post==NeuronID:
                res.append(pre)
        return res

    def ActiveOutputsFrom(NeuronID:int)->list:
        res = []
        for pre, post, active in Neuron2Neuron:
            if active>0 and pre==NeuronID:
                res.append(post)
        return res

    def ConnectionsFrom(SourceRegion:str, NeuronID:int)->list:
        res = []
        activeinputs = ActiveInputsTo(NeuronID)
        for pre in activeinputs:
            if Neuron2RegionMap[pre]==SourceRegion:
                res.append(pre)
        return res

    def EliminateByPost(NeuronID:int):
        SetOneByPost(Neuron2Neuron, NeuronID, 0)

    def EliminateByPre(NeuronID:int):
        SetOneByPre(Neuron2Neuron, NeuronID, 0)

    print('Neurons in In population with >0 connections from other In neurons:')
    for n in Regions['In']:
        frompyrmid = ConnectionsFrom('In', n)
        if len(frompyrmid)<1:
            EliminateByPost(n)

    print("Number of connections: "+str(len(Neuron2Neuron)))

    def NumActive()->int:
        num = 0
        for pre, post, active in Neuron2Neuron:
            if active>0:
                num += 1
        return num

    def PrintActive()->str:
        active_str = ''
        num = 0
        for pre, post, active in Neuron2Neuron:
            if active>0:
                active_str += '[%s -> %s], ' % (pre, post)
        return active_str

    print("There are %d usable connections on input-to-output paths (out of %d)." % (NumActive(), len(Neuron2Neuron)))

    return NumActive()

# --- Based on the version at the end of autoassociative_reservoir.py
# Returns the number of usable pyramidal-to-pyramidal connections, the number of
# usable pyramidal-to-interneuron connections, and the usable pyramidal-to-pyramidal
# matrix for pattern_capacity (-1, -1, None if the connectome could not be retrieved).
# Up to version 0.2.0 of this script, usable_conns2 counted both (pyramidal to any
# neuron); that sum is usable_conns2 + usable_conns2_pyrint.
def usable_connections_method2(MySim, PREPOSTGPEAKSUMTARGET:float)->tuple:
    global batchrun
    connections_before_dict = 'not returned'
    try:
        connections_before_dict = MySim.GetConnectome(Pause_s=0.1)
        batchrun.RTsuccess('getconn')
    except Exception as e:
        #vbp.ErrorExit(DBdata, 'NES error: failed to receive model connectome')
        print('NES error: failed to receive model connectome')
        batchrun.RTfailed('getconn_failed', 'Response: %s, Exception: %s' % (str(connections_before_dict), str(e)) )
        return -1, -1, None

    def get_prepost_pyramidal_AMPA(connections_dict:dict)->tuple:
        numneurons = len(connections_dict["ConnectionGPeakSum"])
        # Find pyramidal neurons
        types = connections_dict['ConnectionTypes']
        pyramidal = []
        for pre in range(numneurons):
            for i in range(len(types[pre])):
                if types[pre][i] == 1: # AMPA
                    pyramidal.append(pre)
                    break
        # Get pyramidal prepost combined AMPA peak conductances
        targets = connections_dict['ConnectionTargets']
        gpeaksummatrix = np.zeros((numneurons, numneurons))
        gpeaksum = connections_dict['ConnectionGPeakSum']
        for pre in pyramidal:
            for i in range(len(gpeaksum[pre])):
                if types[pre][i] == 1: # AMPA
                    post = targets[pre][i]
                    gpeaksummatrix[pre][post] += gpeaksum[pre][i]
        return pyramidal, gpeaksummatrix

    pyramidal, gpeaksummatrix = get_prepost_pyramidal_AMPA(connections_before_dict)
    proportiontargetgpeaksum = gpeaksummatrix / PREPOSTGPEAKSUMTARGET
    attargetgpeaksum = (gpeaksummatrix >= PREPOSTGPEAKSUMTARGET)
    usable_pyr = pattern_capacity.usable_from_gpeaksum(gpeaksummatrix, pyramidal, PREPOSTGPEAKSUMTARGET)
    pyrpyr = int(usable_pyr.sum())
    pyrint = int(attargetgpeaksum.sum()) - pyrpyr
    print('Number of pre-post pyramidal-pyramidal connections at target g_sum_peak: %d (and pyramidal-interneuron: %d)' % (pyrpyr, pyrint))

    return pyrpyr, pyrint, usable_pyr

# Pattern capacity: disjoint patterns of PATTERNSIZE pyramidal cells that are
# recalled from every cue of CUESIZE of their cells (see pattern_capacity.py).
# Computed here, while the connectome is at hand on the server.
def usable_connections_method3(usable_pyr, evalcriteriadata:dict)->tuple:
    if usable_pyr is None:
        return -1, ''
    r = pattern_capacity.robust_pattern_count(usable_pyr, evalcriteriadata['PATTERNSIZE'], evalcriteriadata['CUESIZE'])
    print('Disjoint robust patterns of %d cells (cue %d): %d (per search seed: %s)' % (
        evalcriteriadata['PATTERNSIZE'], evalcriteriadata['CUESIZE'], r['count'], r['per_seed']))
    return r['count'], ','.join(map(str, r['per_seed']))

# General pattern label (pattern_capacity.pattern_count): patterns of PATTERNSIZE
# to PATTERNMAXSIZE cells, each recalled (PATTERNSIZE of its cells firing) from
# CUEFRACTION of its cues of CUESIZE cells, each keeping PATTERNSIZE cells of its own.
def usable_connections_method4(usable_pyr, evalcriteriadata:dict)->tuple:
    if usable_pyr is None:
        return -1, ''
    r = pattern_capacity.pattern_count(usable_pyr, evalcriteriadata['PATTERNSIZE'], evalcriteriadata['PATTERNMAXSIZE'],
                                       evalcriteriadata['CUESIZE'], evalcriteriadata['CUEFRACTION'])
    print('Patterns of %d-%d cells recalled from %.0f%% of cues of %d: %d (per search seed: %s)' % (
        evalcriteriadata['PATTERNSIZE'], evalcriteriadata['PATTERNMAXSIZE'], 100 * evalcriteriadata['CUEFRACTION'],
        evalcriteriadata['CUESIZE'], r['count'], r['per_seed']))
    return r['count'], ','.join(map(str, r['per_seed']))

# Return 'failed', 'completed' or 'running', percent done, check succeeded
def evaluate_state_and_check_connectome(netmorphrun:dict, evalcriteriadata:dict)->tuple:
    global batchrun
    MySim = netmorphrun['Sim']

    Percent = 0
    try:
        Percent, NetmorphStatus = MySim.Netmorph_GetStatus()
        batchrun.RTsuccess('netmorphstatus')
    except Exception as e:
        print('\n...failed to retrieve status for sample run %d, continuing (possible momentary comms problem)' % netmorphrun['runID'])
        # *** Maybe turn tracking back on for this failure if there are fewer when there isn't a connection drop.
        batchrun.RTfailed('netmorphstatus_failed', None) # Was (can be way too many): 'Exception: %s' % str(e) )
        return 'running', Percent, False

    if NetmorphStatus == "None":
        return 'failed', 100.0, True
    elif NetmorphStatus == "Failed":
        print("Netmorph failed for run %d. Reported errors: %s" % (netmorphrun['runID'], MySim.NetmorphError))
        return 'failed', 100.0, True
    elif NetmorphStatus == "Done":
        check_succeeded = True
        if evalcriteriadata['savemodels']:
            response = 'not returned'
            try:
                response = MySim.ModelSave(netmorphrun['modelname'], Pause_s=0.1)
                print("Saved resulting model for run %d as %s" % (netmorphrun['runID'], netmorphrun['modelname']))
                batchrun.RTsuccess('modelsave')
            except Exception as e:
                vbp.ErrorToDB(netmorphrun['DBdata'], 'NES error: Model save failed')
                print('Failed to save completed model for run %d' % netmorphrun['runID'])
                batchrun.RTfailed('modelsave_failed', 'Response: %s, Exception: %s' % (str(response), str(e)) )
                check_succeeded = False

        print('...checking connectome for run %d' % netmorphrun['runID'])
        result1 = int(usable_connections_method1(MySim))
        result2, result2_pyrint, usable_pyr = usable_connections_method2(MySim, evalcriteriadata['PREPOSTGPEAKSUMTARGET'])
        result3, result3_seeds = usable_connections_method3(usable_pyr, evalcriteriadata)
        result4, result4_seeds = usable_connections_method4(usable_pyr, evalcriteriadata)
        if result1 == -1 or result2 == -1:
            check_succeeded = False
        netmorphrun['usable_conns1'] = result1
        netmorphrun['usable_conns2'] = int(result2)
        netmorphrun['usable_conns2_pyrint'] = int(result2_pyrint)
        netmorphrun['robust_patterns'] = int(result3)
        netmorphrun['robust_patterns_seeds'] = result3_seeds
        netmorphrun['recall_patterns'] = int(result4)
        netmorphrun['recall_patterns_seeds'] = result4_seeds
        if check_succeeded:
            record_results_metadata(netmorphrun)
        return 'completed', 100.0, check_succeeded

    return 'running', Percent, True

def extra_prep(batchinfo:dict, idx:int, extraprepdata:dict)->bool:
    modelname = extraprepdata['modelname']+'%04d' % idx
    batchinfo[idx]['modelname'] = modelname  # Remember which output model belongs to this run

    # Get parameters from data frame
    # This needs to be careful, because the data might be provided in a different order of
    # parameters and some parameters might be missing, needing default values.
    df = extraprepdata['dataframe']
    cols = extraprepdata['cols'] # This is an 'Index' object with a list of strings containing column names.
    pars = []
    if 'days' in cols:
        pars.append(int(df.iloc[idx]['days']))
    else:
        print('Missing "days" column. Using default: 21')
        pars.append(21)
    if 'pyramidal' in cols:
        pyramidal = int(df.iloc[idx]['pyramidal'])
    else:
        pyramidal = extraprepdata['launchdata']['EMBEDMULTIPLE']*extraprepdata['launchdata']['PATTERNSIZE']*extraprepdata['launchdata']['Patterns']
        print('Missing "pyramidal" column. Using default: %d' % pyramidal)
    pars.append(pyramidal)
    if 'interneuron' in cols:
        interneuron = int(df.iloc[idx]['interneuron'])
    else:
        interneuron = extraprepdata['launchdata']['PATTERNSIZE']*extraprepdata['launchdata']['Patterns']
        print('Missing "interneuron" column. Using default: %d' % interneuron)
    pars.append(interneuron)
    if 'minneuronseparation' in cols:
        pars.append(int(df.iloc[idx]['minneuronseparation']))
    else:
        print('Missing "minneuronseparation" column. Using default: 15')
        pars.append(15)
    if 'shape.radius' in cols:
        pars.append(int(df.iloc[idx]['shape.radius']))
    else:
        # V_shape = pi*r^2*h, h is either given or assumed 30 ==> r^2 = V_shape / (pi*h)
        # V_soma = 4/3*pi*r^3, assuming average soma r = 10 um ==> 4188.7902
        if 'shape.thickness' in cols:
            h = int(df.iloc[idx]['shape.thickness'])
        else:
            h = 30
        V_all_somas = 4200 * (pyramidal + interneuron)
        V_shape = V_all_somas * 2
        r2 = V_shape / (3.14*h)
        r = np.sqrt(r2)
        print('Missing "shape.radius" column. Using default: %d' % r)
        pars.append(int(r))
    if 'shape.thickness' in cols:
        pars.append(int(df.iloc[idx]['shape.thickness']))
    else:
        print('Missing "shape.thickness" column. Using default: 30')
        pars.append(30)
    if 'dm.weight' in cols:
        pars.append(float(df.iloc[idx]['dm.weight']))
    else:
        print('Missing "dm.weight" column. Using default: 0.5')
        pars.append(float(0.5))

    batchinfo[idx]['pars'] = pars

    growdays = str(pars[0])

    # Initialize data collection for entry in DB file
    DBdata = vbp.InitExpDB(
        extraprepdata['ExpsDB'],
        'reservoir',
        scriptversion,
        _initIN = {
            'modelfile': extraprepdata['modelfile'],
            'growdays_override': growdays,
            'sample': str(idx),
            'pars': dict(zip(['days', 'pyramidal', 'interneuron', 'minneuronseparation', 'shape.radius', 'shape.thickness', 'dm.weight'], pars)),
            'randomseed': extraprepdata['launchdata']['randomseed'],
            'nes_commit': extraprepdata['versions']['nes_commit'],
            'netmorph_version': extraprepdata['versions']['netmorph_version'],
        },
        _initOUT = {
            'modelname': modelname,
        })
    batchinfo[idx]['DBdata'] = DBdata # DB data unique to this sample run
    return True

def get_sample_modelcontent(launchdata:dict, pars:list)->str:
    print(pars)
    growdays = pars[0]
    pyramidal = pars[1]
    interneuron = pars[2]
    minneuronseparation = pars[3]
    shapeRadius = pars[4]
    shapeThickness = pars[5]
    dmWeight = pars[6]

    sample_modelcontent = launchdata['modelcontent'] # Copy loaded configuration

    sample_modelcontent += ARCHITECTURE_MODIFY % (launchdata['EMBEDMULTIPLE']*launchdata['PATTERNSIZE']*launchdata['Patterns'], launchdata['PATTERNSIZE']*launchdata['Patterns'])
    
    sample_modelcontent += GROWDAYS % growdays
    sample_modelcontent += PYRAMIDAL_POP % pyramidal
    sample_modelcontent += INTERNEURON_POP % interneuron
    sample_modelcontent += MIN_NEURON_SEPARATION % minneuronseparation        
    sample_modelcontent += SHAPE_RADIUS % shapeRadius
    sample_modelcontent += SHAPE_THICKNESS % shapeThickness
    sample_modelcontent += DM_WEIGHT % dmWeight
    sample_modelcontent += RANDOMSEED % launchdata['randomseed']
    return sample_modelcontent


# NES stored-item metadata (NES Docs/Metadata.md). NES and PythonClient record how an
# output was made; this script adds what it is for (batch, sample, parameters) when the
# run starts, and its labels when they are known.
METADATA = {'user': {}, 'keep': '', 'write': True}

def start_metadata(netmorphrun:dict, launchdata:dict)->dict:
    if not METADATA['write']:
        return None
    md = dict(METADATA['user'])
    md['sample'] = netmorphrun['runID']
    md['parameters'] = dict(zip(PARAMETER_COLUMNS, netmorphrun['pars']))
    md['randomseed'] = launchdata['randomseed']
    md['labeler'] = 'gen_autonm_labels.py ' + scriptversion
    return md

def record_results_metadata(netmorphrun:dict):
    """Labels of a finished run into its output's metadata, and the do_not_delete mark if asked."""
    oid = netmorphrun.get('NetmorphOutputID')
    if not METADATA['write'] or not oid:
        return
    results = {k: netmorphrun[k] for k in ('usable_conns1', 'usable_conns2', 'usable_conns2_pyrint',
                                           'robust_patterns', 'recall_patterns') if k in netmorphrun}
    try:
        batchrun.ClientInstance.Storage_SetMetadata('NetmorphOutput', oid, results=results,
            label_definitions={'robust_patterns': PATTERN_DEFINITION, 'recall_patterns': RECALL_DEFINITION},
            labeled=datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'))
        if METADATA['keep']:
            batchrun.ClientInstance.Storage_SetDoNotDelete('NetmorphOutput', oid, True, METADATA['keep'])
        batchrun.RTsuccess('metadata')
    except Exception as e:
        print('...could not write the metadata of run %d (output %s): %s' % (netmorphrun['runID'], oid, str(e)))
        batchrun.RTfailed('metadata_failed', 'Output %s, Exception: %s' % (oid, str(e)))

def sample_launch_requests(netmorphrun:dict, launchdata:dict)->bool:
    global batchrun
    sample_modelcontent = get_sample_modelcontent(launchdata, netmorphrun['pars'])

    MySim = netmorphrun['Sim']
    try:
        MySim.SetLIFCAbstractedFunctional(_AbstractedFunctional=True) # needs to be called before building LIFC receptors
        MySim.SetLIFCPreciseSpikeTimes(_UsePreciseSpikeTimes=(launchdata['Dt'] > 0.2))
        MySim.SetSTDP(_DoSTDP=launchdata['STDP'])
    except Exception as e:
        vbp.ErrorToDB(netmorphrun['DBdata'], 'NES error: Failed to specify options: %s' % str(e))
        netmorphrun['status'] = 'failed'
        return False

    print('...Options specified')

    # Start a Netmorph neural morphogenesis simulation
    response = 'not returned'
    try:
        response = MySim.Netmorph_Start(sample_modelcontent, _NeuronClass='LIFC', metadata=start_metadata(netmorphrun, launchdata))
        NetmorphOutputDirectory, NetmorphErrCode = response
        if NetmorphErrCode != 0:
            vbp.ErrorToDB(netmorphrun['DBdata'], 'Netmorph error: %s\nNetmorph output dir: %s' % (str(NetmorphErrCode), str(NetmorphOutputDirectory)))
            netmorphrun['status'] = 'failed'
            batchrun.RTfailed('launch_failed', 'Response: %s' % str(response) )
            return False

        batchrun.RTsuccess('launch')
    except Exception as e:
        vbp.ErrorToDB(netmorphrun['DBdata'], 'NES error: Failed to launch Netmorph: %s' % str(e))
        netmorphrun['status'] = 'failed'
        batchrun.RTfailed('launch_failed', 'Response: %s, Exception: %s' % (str(response), str(e)) )
        return False

    vbp.AddOutputToDB(netmorphrun['DBdata'], 'NetmorphOutputDirectory', str(NetmorphOutputDirectory))
    netmorphrun['NetmorphOutputID'] = getattr(MySim, 'NetmorphOutputID', '')
    if netmorphrun['NetmorphOutputID']:
        vbp.AddOutputToDB(netmorphrun['DBdata'], 'NetmorphOutputID', netmorphrun['NetmorphOutputID'])
    print('...launched Nemorph run with data sample ID %d' % netmorphrun['runID'])
    return True

# Update the ExpsDB.json database for all samples in the batch
def update_experiments_database(batchinfo:dict):
    for netmorphrun in batchinfo.values():
        if 'DBdata' in netmorphrun and netmorphrun['status'] != 'prepped': # only ones that were just run and completed or failed
            for k in ['usable_conns1', 'usable_conns2', 'usable_conns2_pyrint', 'robust_patterns', 'robust_patterns_seeds',
                      'recall_patterns', 'recall_patterns_seeds']:
                if k in netmorphrun:
                    vbp.AddOutputToDB(netmorphrun['DBdata'], k, netmorphrun[k])
            if 'robust_patterns' in netmorphrun:
                vbp.AddOutputToDB(netmorphrun['DBdata'], 'robust_patterns_definition', PATTERN_DEFINITION)
            if 'recall_patterns' in netmorphrun:
                vbp.AddOutputToDB(netmorphrun['DBdata'], 'recall_patterns_definition', RECALL_DEFINITION)
            outputdir = netmorphrun['DBdata']['entry']['OUT'].get('NetmorphOutputDirectory')
            if outputdir:
                for k, v in read_netmorph_report(outputdir).items():
                    vbp.AddOutputToDB(netmorphrun['DBdata'], k, v)
            vbp.UpdateExpsDB(netmorphrun['DBdata'])

# Save resulting label data for all completed runs to excel file
# Note that this retrieves only what was stored in batchinfo_completed.json
# to create the Excel file.
def write_excel_with_results(batchrun, df, Args):
    df['usable_conns1']=0 # add column
    df['usable_conns2']=0 # add column
    df['usable_conns2_pyrint']=0 # add column
    df['robust_patterns']=0 # add column
    df['robust_patterns_seeds']='' # add column
    df['recall_patterns']=0 # add column
    df['recall_patterns_seeds']='' # add column
    completed_batchinfo = batchrun.get_previously_completed()
    for netmorphrun in completed_batchinfo.values():
        if netmorphrun['status'] == 'completed':
            df.loc[netmorphrun['runID'], 'usable_conns1'] = netmorphrun['usable_conns1']
            df.loc[netmorphrun['runID'], 'usable_conns2'] = netmorphrun['usable_conns2']
            # Runs completed by version 0.2.0 or earlier have no pattern count or Pyr-Int
            # count (-1), and their usable_conns2 includes the Pyr-Int connections.
            df.loc[netmorphrun['runID'], 'usable_conns2_pyrint'] = netmorphrun.get('usable_conns2_pyrint', -1)
            df.loc[netmorphrun['runID'], 'robust_patterns'] = netmorphrun.get('robust_patterns', -1)
            df.loc[netmorphrun['runID'], 'robust_patterns_seeds'] = netmorphrun.get('robust_patterns_seeds', '')
            df.loc[netmorphrun['runID'], 'recall_patterns'] = netmorphrun.get('recall_patterns', -1)
            df.loc[netmorphrun['runID'], 'recall_patterns_seeds'] = netmorphrun.get('recall_patterns_seeds', '')
        else:
            df.loc[netmorphrun['runID'], 'usable_conns1'] = -1
            df.loc[netmorphrun['runID'], 'usable_conns2'] = -1
            df.loc[netmorphrun['runID'], 'usable_conns2_pyrint'] = -1
            df.loc[netmorphrun['runID'], 'robust_patterns'] = -1
            df.loc[netmorphrun['runID'], 'recall_patterns'] = -1

    path = Path(Args.excel)
    labeldate = datetime.now().strftime('%Y%m%d')
    labeledbase = str(path.with_suffix(""))+'-labeled-'+labeldate+'-RS'+str(Args.randomseed)
    # Never overwrite an existing labeled sheet: a rerun of part of a batch on the
    # same day with the same input and seed would otherwise replace earlier labels.
    # Opening with 'xb' fails if the file exists, so pick the next free name.
    labeledpath = labeledbase+'.xlsx'
    version = 1
    while True:
        try:
            with open(labeledpath, 'xb') as f:
                df.to_excel(f, index=False)
            break
        except FileExistsError:
            version += 1
            labeledpath = labeledbase+'-'+str(version)+'.xlsx'
    if version > 1:
        print('Note: '+labeledbase+'.xlsx already exists, so it was not overwritten.')
    print('Results written to: '+labeledpath)
    print('Note that %s in the file name is the date the labels were written and RS%d the random seed used.' % (labeldate, Args.randomseed))
    return completed_batchinfo

# ===== Start of program steps
if __name__ == '__main__':

    # Constants

    # The following requisite combined peak conductance available
    # between each pre-post pair of pyramidal neurons was derived
    # from results in LIFtest.py.
    RETRIEVALPEAKCONDUCTANCEATMAXWEIGHT = 27.44

    # String templates for augmenting Netmorph model configuration content
    ARCHITECTURE_MODIFY = '''
    In.pyramidal=%d;
    In.interneuron=%d;
    '''

    NETMORPH_OBJ = '''
    outattr_make_full_OBJ=true;
    outattr_OBJ_bevdepth_axon=%.1f;
    outattr_OBJ_bevdepth_dendrite=%.1f;
    '''

    NETMORPH_BLEND = '''
    outattr_make_full_blend=true;
    blender_exec_path=%s;
    '''

    GROWDAYS = '''
    days=%d;
    '''

    PYRAMIDAL_POP='''
    In.pyramidal=%d;
    '''

    INTERNEURON_POP='''
    In.interneuron=%d;
    '''

    MIN_NEURON_SEPARATION='''
    In.minneuronseparation=%d;
    '''

    SHAPE_RADIUS='''
    In.shape.radius=%d;
    '''

    SHAPE_THICKNESS='''
    In.shape.thickness=%d;
    '''

    DM_WEIGHT='''
    all_axons.axondm.dm_weight=%.1f;
    '''

    RANDOMSEED='''
    randomseed=%d;
    '''

    # List of batch keys to store and retrieve across potential multiple restarts of this script
    BATCHDATAKEYS = [
        "modelname",
        "pars",
        "usable_conns1",
        "usable_conns2",
        "usable_conns2_pyrint",
        "robust_patterns",
        "robust_patterns_seeds",
        "recall_patterns",
        "recall_patterns_seeds",
    ]

    RESOURCESLOWBYTES = 2*1024*1024*1024 # 2GB

    Args = get_Args()

    if Args.randomseed == 0:
        Args.randomseed = random.randint(1, 99999999)
    print('Random seed is: '+str(Args.randomseed))
    versions = get_build_versions(Args)
    print('NES commit %s, NetmorphCMake %s (from %s; make sure the running NES was built from it)' % (versions['nes_commit'], versions['netmorph_version'], Args.NESsrc))

    df, cols = get_sample_data(Args)

    EXTRAPREPDATA = {
        "modelfile": Args.modelfile,
        "modelname": Args.modelname,
        "dataframe": df,
        "cols": cols,
        "ExpsDB": Args.ExpsDB,
        "versions": versions,
    }

    # Find out total conductance that needs to be possible through the combination of
    # all synapses between one Pyr-Pyr pair so that when trained to max weight by STDP
    # that multi-synaptic connection can contribute the proportion of
    # RETRIEVALPEAKCONDUCTANCEATMAXWEIGHT needed to achieve engram retrieval with
    # a cue of at least Args.CUESIZE active neurons.
    PREPOSTGPEAKSUMTARGET = RETRIEVALPEAKCONDUCTANCEATMAXWEIGHT / Args.CUESIZE

    # How the robust_patterns label is defined, recorded with every result.
    PATTERN_DEFINITION = pattern_capacity.definition(Args.PATTERNSIZE, Args.CUESIZE) | {
        'usable_gpeaksum_nS': PREPOSTGPEAKSUMTARGET}
    RECALL_DEFINITION = pattern_capacity.general_definition(Args.PATTERNSIZE, Args.PATTERNMAXSIZE, Args.CUESIZE,
        Args.CUEFRACTION) | {'usable_gpeaksum_nS': PREPOSTGPEAKSUMTARGET}

    EVALCRITERIADATA = {
        "PREPOSTGPEAKSUMTARGET": PREPOSTGPEAKSUMTARGET,
        "savemodels": Args.savemodels,
        "PATTERNSIZE": Args.PATTERNSIZE,
        "CUESIZE": Args.CUESIZE,
        "PATTERNMAXSIZE": Args.PATTERNMAXSIZE,
        "CUEFRACTION": Args.CUEFRACTION,
    }

    modelcontent = LoadNetmorphConfiguration(Args.modelfile)

    LAUNCHDATA = {
        'modelcontent': modelcontent,
        'EMBEDMULTIPLE': Args.EMBEDMULTIPLE,
        'PATTERNSIZE': Args.PATTERNSIZE,
        'Patterns': Args.Patterns,
        'Dt': Args.Dt,
        'STDP': Args.STDP,
        'randomseed': Args.randomseed,
    }
    EXTRAPREPDATA['launchdata'] = LAUNCHDATA

    METADATA['write'] = not Args.nometadata
    METADATA['keep'] = Args.keep
    METADATA['user'] = {'batch': Args.batch or '%s-RS%d' % (Path(Args.excel).stem, Args.randomseed)}
    if Args.tags:
        METADATA['user']['tags'] = [t.strip() for t in Args.tags.split(',') if t.strip()]
    if Args.description:
        METADATA['user']['description'] = Args.description

    # Determine total and batch sizes
    logicalCPUs = os.cpu_count()
    numsamples = df.shape[0] # Args.batchsize
    batchsize = numsamples
    if Args.batchlimit > 0:
        batchsize = Args.batchlimit
    elif Args.fitcpus and batchsize > logicalCPUs:
        batchsize = logicalCPUs
    else:
        batchsize = numsamples

    # The login comes from -user/-password if given, else from BRAINGENIX_USER/
    # BRAINGENIX_PASSWORD or the credentials file (PythonClient/setup-credentials.sh).
    loginargs = {'username': Args.user, 'password': Args.password} if (Args.user or Args.password) else {}
    batchrun = BatchRun(
        host=Args.Host,
        port=Args.Port,
        usehttps=Args.UseHTTPS,
        numsamples=numsamples,
        extraprepfunc=extra_prep,
        extraprepdata=EXTRAPREPDATA,
        from_sample=Args.from_sample,
        to_sample=Args.to_sample,
        rerunfailed=Args.rerunfailed,
        **loginargs)

    # Let's add a bit of extra tracking while we're testing large batches
    batchrun.resource_tests['getconn'] = 0
    batchrun.resource_tests['getconn_failed'] = 0
    batchrun.resource_tests['getabsconn'] = 0
    batchrun.resource_tests['getabsconn_failed'] = 0
    batchrun.resource_tests['modelsave'] = 0
    batchrun.resource_tests['modelsave_failed'] = 0
    batchrun.resource_tests['launch'] = 0
    batchrun.resource_tests['launch_failed'] = 0
    batchrun.resource_tests['netmorphstatus'] = 0
    batchrun.resource_tests['netmorphstatus_failed'] = 0
    batchrun.resource_tests['metadata'] = 0
    batchrun.resource_tests['metadata_failed'] = 0

    if Args.RCIncludeHeap:
        try:
            batchrun.ClientInstance.SetResourceChecksIncludeHeap(IncludeHeap=Args.RCIncludeHeap)
        except Exception as e:
            print('Unable to set IncludeHeap. Exception: '+str(e))
            exit(1)

    batchrun.start_batch(
        batchname='Netmorph-'+Args.modelname,
        batchsize=batchsize,
        samplerequestsfunc=sample_launch_requests,
        samplerequestsdata=LAUNCHDATA,
        resourceslowbytes=RESOURCESLOWBYTES)
    print('Number of Netmorph sample runs running (out of %d): %d' % (numsamples, batchrun.runs_running()))

    completed_batch = batchrun.monitor_batch(
        batchname='Netmorph-'+Args.modelname,
        batchsize=batchsize,
        evalfunc=evaluate_state_and_check_connectome,
        evalcriteriadata=EVALCRITERIADATA,
        samplerequestsfunc=sample_launch_requests,
        samplerequestsdata=LAUNCHDATA,
        batchdatakeys=BATCHDATAKEYS,
        resourceslowbytes=RESOURCESLOWBYTES,
        deleteresident=Args.deleteresident)

    print('Number of samples: %d' % numsamples)
    print('Runs completed   : %d' % batchrun.runs_completed())
    print('Runs failed      : %d' % batchrun.runs_failed())
    remaining = batchrun.runs_running()+batchrun.runs_prepped()
    print('Runs remaining   : %d' % remaining)

    update_experiments_database(batchrun.batchinfo)

    completed_batchinfo = write_excel_with_results(batchrun, df, Args)

    # Ask only when someone is at the terminal (unattended batches have stdin closed)
    docompare = input('Shall we compare the results from the two label interpretation methods? (y/N) ') if sys.stdin.isatty() else 'n'
    if docompare == 'y':
        print("Let's compare the results from the two label interpretation methods:")
        sorted_batchinfo = {k: completed_batchinfo[k] for k in sorted(completed_batchinfo)}
        for netmorphrun in sorted_batchinfo.values():
            print('%03d %05d %05d' % (netmorphrun['runID'], netmorphrun['usable_conns1'], netmorphrun['usable_conns2']))

    print('Inspect resource_checks.json for request success/failure tracking data.')
    if remaining > 0:
        print('To complete remaining simply rerun this script.')
    else:
        print('To run batch again, move or delete batchinfo_completed.json.')

    if not completed_batch:
        print('PLEASE NOTE:\nThis batch did NOT complete. Possible API/NES server problem detected!\nSolve the problem and rerun to complete.')

    print(" -- Done.")
    exit(0)
