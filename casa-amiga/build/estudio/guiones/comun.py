# Utilidades compartidas por los guiones.
M = '/home/user/Sangrado-ruidso/casa-amiga/material/'
A = '/home/user/Sangrado-ruidso/casa-amiga/build/assets/'
SEG = '/tmp/claude-0/s/793906176791/scratchpad/seg'
def ramp(segs, u0=0):
    """Rampa de velocidad: [(duración, velocidad), ...] → función U(l) = segundo del clip."""
    def U(l):
        u = u0
        for d, v in segs:
            if l <= d: return u + l * v
            u += d * v; l -= d
        return u + l * segs[-1][1]
    return U
def sube(a, b, k):
    return lambda t: k * min(1, max(0, (t - a) / max(1e-3, b - a)))
