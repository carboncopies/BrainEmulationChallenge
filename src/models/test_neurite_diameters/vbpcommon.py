# Enable common components used by multiple models:
from sys import path
from pathlib import Path
path.insert(0, str(Path(__file__).parent.parent.parent)+'/components')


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
