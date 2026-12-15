#!/usr/bin/env python3
"""meanfield.py: offline mean-field preview for the multi-memory plan (E). No NES.
Required per-pair conductance G_pair so that a non-cue member gets >= G_needed from the cue: p*c*(K-1)*G_pair >= G_needed (B-01).
Crosstalk: fraction of a random cell pair's connections potentiated by the P-1 other memories (Willshaw-style, random sets): rho = 1-(1-f^2)^(P-1)."""
N=128; GS=0.98  # nS per grown Pyr->Pyr synapse at weight 1 (engram_j)
print('K/N  K   c     p      Gneed  Gpair_req_nS  spp_req')
for f in (0.10,0.20,0.31):
    K=round(f*N)
    for c in (0.75,0.5):
        for p in (0.131,0.24):
            for G in (19,25):
                g=G/(p*c*(K-1)); print(f'{f:.2f} {K:3d} {c:.2f} {p:.3f} {G:5.0f} {g:9.1f} {g/GS:8.1f}')
print('\ncrosstalk rho (share of a non-member\'s cue inputs potentiated by other memories)')
for f in (0.10,0.20,0.31):
    print(f, [round(1-(1-f*f)**(P-1),3) for P in (1,3,5)])
print('\nunion coverage of P random memories (share of N in >=1 memory)')
for f in (0.10,0.20,0.31):
    print(f, [round(1-(1-f)**P,2) for P in (1,3,5)])
