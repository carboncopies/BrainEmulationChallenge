"""R1A4 client helper: John's saved login, PythonClient from BGX_PYCLIENT (a4_stack/env.sh: src/pyclient-1989c65, PythonClient 1.6.0)."""
import os, sys
PYC = os.environ['BGX_PYCLIENT']; assert '1989c65' in PYC, 'a4 PythonClient expected, got %s' % PYC
sys.path.insert(0, PYC)
for k in ('BRAINGENIX_USER', 'BRAINGENIX_PASSWORD'): os.environ.pop(k, None)   # saved login file only; never printed
import BrainGenix.NES as NES

def connect(port):
    cfg = NES.Client.Configuration(); cfg.Mode = NES.Client.Modes.Remote; cfg.Host = 'localhost'; cfg.Port = port
    cfg.UseHTTPS = False; cfg.AuthenticationMethod = NES.Client.Authentication.Password
    NES.Client.Credentials.Fill(cfg, '', '')
    c = NES.Client.Client(cfg); assert c.IsReady(), 'client not ready'; return c
