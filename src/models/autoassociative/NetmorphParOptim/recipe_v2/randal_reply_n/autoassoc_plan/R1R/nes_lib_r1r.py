"""R1R client helper: connect with John's saved login through the PythonClient named in R1R_PYCLIENT (arm A: wt/pyclient-main-a2 8b3c6f8; arm B: wt/pyclient-main-r1r 55dd018)."""
import os, sys
sys.path.insert(0, os.environ['R1R_PYCLIENT'])
for k in ('BRAINGENIX_USER', 'BRAINGENIX_PASSWORD'): os.environ.pop(k, None)   # saved login file only; never printed
import BrainGenix.NES as NES

def connect(port):
    cfg = NES.Client.Configuration(); cfg.Mode = NES.Client.Modes.Remote; cfg.Host = 'localhost'; cfg.Port = port
    cfg.UseHTTPS = False; cfg.AuthenticationMethod = NES.Client.Authentication.Password
    NES.Client.Credentials.Fill(cfg, '', '')
    c = NES.Client.Client(cfg); assert c.IsReady(), 'client not ready'; return c
