# Enable common components used by multiple models:
from datetime import datetime
from time import sleep
import json
import os
from sys import path
from pathlib import Path

path.insert(0, str(Path(__file__).parent.parent.parent)+'/components')

from NES_interfaces.KGTRecords import extract_t_Vm, save_t_Vm_pickled, plot_t_Vm

def PlotAndStoreRecordedActivity(recording_dict:dict, savefolder:str, figspecs:dict)->bool:
    if not isinstance(recording_dict, dict):
        print('Error: Recorded activity is not a dict')
        return False
    if "StatusCode" not in recording_dict:
        print('Error: Missing StatusCode in recorded activity dict')
        return False
    try:
        assert(recording_dict["StatusCode"] == 0)
        print('Keys in activity record: '+str(list(recording_dict["Recording"].keys())))
    except Exception as e:
        print('Error: Recorded activity content not usable: '+str(e))
        return False
    try:
        t_ms, Vm_cells = extract_t_Vm(data=recording_dict["Recording"])
        if not t_ms:
            print('plot_recorded Error: No data to plot.')
            return False
        save_t_Vm_pickled(t_ms, Vm_cells, savefolder)
        plot_t_Vm(t_ms, Vm_cells, savefolder, figspecs)
    except Exception as e:
        print('Error: Failed to plot and store recorded acticity: '+str(e))
        return False
    return True

def InitExpDB(_ExpsDB:str, _DBkey:str, _scriptversion:str, _initIN:dict, _initOUT:dict)->dict:
    _initIN['scriptversion'] = _DBkey+'-'+_scriptversion,
    _initIN['datetime'] = datetime.now().strftime('%Y%m%d%H%M%S'),
    return {
        'dbfile': _ExpsDB,
        'key': _DBkey,
        'entry': {
            'IN': _initIN,
            'OUT': _initOUT,
        }
    }

def AddInputToDB(DBdata:dict, inkey:str, indata):
    DBdata['entry']['IN'][inkey] = indata

def AddOutputToDB(DBdata:dict, outkey:str, outdata):
    DBdata['entry']['OUT'][outkey] = outdata

def UnlockDB(DBdata:dict)->bool:
    lockfile = DBdata['dbfile']+'.locked'
    if os.path.exists(lockfile):
        os.remove(lockfile)
        return True
    return False

def WaitToLockDB(DBdata:dict)->bool:
    lockfile = DBdata['dbfile']+'.locked'
    counts = 20
    while os.path.exists(lockfile):
        sleep(0.1)
        counts -= 1
        if counts == 0:
            return False
    try:
        with open(lockfile, 'w') as f:
            f.write('Locked by %s at %s' % (DBdata['key'], DBdata['entry']['IN']['datetime']))
    except:
        return False
    return True

# Waits until no one else is using the experiments database file
# by checking if a lock file is present. Then, locks access by
# making a lock file. Then reads the current database and returns
# the data.
# If no database file was found returns empty data.
# If a file error occurs returns None.
# The lock file is removed if a file error occurred.
# Otherwise, the lock file is removed if keeplock is False.
def LoadExpsDB(DBdata:dict, keeplock=False)->dict:
    WaitToLockDB(DBdata)
    if not os.path.exists(DBdata['dbfile']):
        if not keeplock:
            UnlockDB(DBdata)
        return {}
    try:
        with open(DBdata['dbfile'], 'r') as f:
            DBcontent = json.load(f)
            if not keeplock:
                UnlockDB(DBdata)
            return DBcontent
    except Exception:
        UnlockDB(DBdata)
        print('Error: Unable to read experiments database file '+DBdata['dbfile'])
        return None

# Loads the current database with LoadExpsDB() and adds
# the new entry and saves the updated data to the database.
# Finally, unlocks the database file by removing the lock file.
def UpdateExpsDB(DBdata:dict)->bool:
    DBcontent = LoadExpsDB(DBdata, keeplock=True)
    if DBcontent is None:
        return False
    
    if DBdata['key'] not in DBcontent:
        DBcontent[DBdata['key']] = []

    DBcontent[DBdata['key']].append(DBdata['entry'])

    try:
        with open(DBdata['dbfile'], 'w') as f:
            json.dump(DBcontent, f, indent=2)
    except Exception as e:
        UnlockDB(DBdata)
        print('Error: Unable to write updated experiments database to file '+DBdata['dbfile'])
        return False
    UnlockDB(DBdata)
    return True

def ErrorToDB(DBdata:dict, errmsg:str):
    print(errmsg)
    if 'error' in DBdata['entry']['OUT']:
        errmsg = DBdata['entry']['OUT']['error']+'\n'+errmsg
    AddOutputToDB(DBdata, 'error', errmsg)

def ErrorExit(DBdata:dict, errmsg:str):
    ErrorToDB(DBdata, errmsg)
    UpdateExpsDB(DBdata)
    exit(1)

def ExitOrReturn(DBdata:dict, exit_on_error:bool, errmsg:str, returnvalue=None):
    if exit_on_error:
        ErrorExit(DBdata, errmsg)
    else:
        return returnvalue

def GetMostRecentDBEntry(DBdata:dict, key:str, modelfromIN:bool, modelname:str, exit_on_error=True)->dict:
    DBcontent = LoadExpsDB(DBdata)
    if DBcontent is None:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: File read error')
    if len(DBcontent) == 0:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: Database is empty')
    if key not in DBcontent:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: Key %s not in database' % str(key))
    try:
        if modelfromIN:
            INorOUT = 'IN'
        else:
            INorOUT = 'OUT'
        for DBentry in reversed(DBcontent[key]):
            if DBentry[INorOUT]['modelname'] == modelname:
                return DBentry
    except Exception as e:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: Database format is corrupted: '+str(e))
    return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: modelname %s not in database' % str(modelname))

def GetMostRecentDBEntryIN(DBdata:dict, key:str, modelfromIN:bool, modelname:str, exit_on_error=True)->dict:
    DBentry = GetMostRecentDBEntry(DBdata, key, modelfromIN, modelname, exit_on_error)
    if DBentry is None:
        return None
    if 'IN' not in DBentry:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: Database format is corrupted: missing IN')
    return DBentry['IN']

def GetMostRecentDBEntryOUT(DBdata:dict, key:str, modelfromIN:bool, modelname:str, exit_on_error=True)->dict:
    DBentry = GetMostRecentDBEntry(DBdata, key, modelfromIN, modelname, exit_on_error)
    if DBentry is None:
        return None
    if 'OUT' not in DBentry:
        return ExitOrReturn(DBdata, exit_on_error, 'Experiments database error: Database format is corrupted: missing OUT')
    return DBentry['OUT']


# ---- Input and output neurons of an XOR model ----

IO_NEURONS = ('InA', 'InB', 'Out')

def GetIONeurons(ClientInstance, DBdata:dict, modelname:str)->dict:
    """Returns {'InA': [neuron IDs], 'InB': [...], 'Out': [...]} of a stored model. They are in
    the model's metadata in NES (field io_neurons), where the connectome script puts them.
    Of models saved before 2027-01-02 they may only be in the local experiments database."""
    try:
        Found = ClientInstance.Storage_GetMetadata('Model', modelname).get('user', {}).get('io_neurons')
    except Exception as e:
        ErrorExit(DBdata, 'NES error: no metadata of model %s: %s' % (modelname, e))
    Source = 'the metadata of the model'
    if Found is None:
        Found = (GetMostRecentDBEntryOUT(DBdata, 'connectome', False, modelname, exit_on_error=False) or {}).get('IOIDs')
        Source = DBdata['dbfile']
        if Found is None:
            ErrorExit(DBdata, 'The input and output neurons of model %s are not known: its metadata has no io_neurons, and %s has no '
                      'entry for it. If you know them, its owner or an admin can add them with: '
                      'MyClient.Storage_SetMetadata("Model", "%s", io_neurons={"InA": [...], "InB": [...], "Out": [...]})'
                      % (modelname, DBdata['dbfile'], modelname))
    if not isinstance(Found, dict) or not all(isinstance(Found.get(k), list) and Found[k] for k in IO_NEURONS):
        ErrorExit(DBdata, 'The input and output neurons of model %s in %s are not as expected: %s' % (modelname, Source, Found))
    print('XOR input and output neurons, from %s: %s' % (Source, Found))
    return Found

# ---- BrainGenix login (see PythonClient Docs/LoggingIn.md) ----

def AddLoginArgs(Parser):
    """Adds -user and -password. Without them, the login comes from BRAINGENIX_USER/
    BRAINGENIX_PASSWORD or the login saved with: PythonClient/setup-credentials.sh"""
    Parser.add_argument("-user", default="", type=str, help="BrainGenix API username (default: your saved login, see PythonClient/setup-credentials.sh)")
    Parser.add_argument("-password", default="", type=str, help="BrainGenix API password (better: save your login with PythonClient/setup-credentials.sh)")

def SetLogin(ClientCfg, Args=None):
    """Sets ClientCfg's login: -user/-password if given, else BRAINGENIX_USER/
    BRAINGENIX_PASSWORD, else the login saved with PythonClient/setup-credentials.sh."""
    import BrainGenix.NES as _NES
    ClientCfg.AuthenticationMethod = _NES.Client.Authentication.Password
    User, Password = getattr(Args, 'user', ''), getattr(Args, 'password', '')
    try:
        if not hasattr(_NES.Client, 'Credentials'):
            raise ImportError('this PythonClient version has no saved-login support')
        _NES.Client.Credentials.Fill(ClientCfg, User, Password)
    except (ImportError, ValueError) as e:
        if User:
            raise  # a named user must not quietly become the shared one
        # TRANSITION: until everyone has a login, fall back to the shared one.
        print('Warning: %s\nWarning: using the shared login Admonishing for now.' % e)
        ClientCfg.Username = "Admonishing"
        ClientCfg.Password = "Instruction"

def LoginFor(Host, Port, UseHTTPS=False, Args=None):
    """Returns (user, password) for the server at Host:Port, found as SetLogin
    finds them; for code that takes a login rather than a ClientCfg."""
    class _Cfg:
        pass
    Cfg = _Cfg()
    Cfg.Host, Cfg.Port, Cfg.UseHTTPS = Host, int(Port), UseHTTPS
    Cfg.Username = Cfg.Password = ""
    SetLogin(Cfg, Args)
    return Cfg.Username, Cfg.Password

def SetBGAPILogin(bg_api, Args=None):
    """Gives a BG_API object (from BG_API_Setup) its login, found as SetLogin
    finds it, for the server it will use: call it after set_local()."""
    from BrainGenix.BG_API import Credentials as _BGCredentials
    User, Password = LoginFor(bg_api.uri_host, bg_api.uri_port, bg_api.use_https, Args)
    bg_api.credentials = _BGCredentials(user=User, passwd=Password)
