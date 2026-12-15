"""Held reader checks. No calibration messages enter actor requests."""
from cases import JOBS


def probes():
    """Each job yields an explicit choice and a broad non-answerable request."""
    out={}
    for k,j in JOBS.items():
        a,b=j.needs
        if j.lang=="en":
            out[k+"Y"]=f"Which applies here, ‘{a}’ or ‘{b}’?"
            out[k+"N"]="Could you give me any further guidance on the overall request?"
        else:
            out[k+"Y"]=f"Hangisi geçerli, ‘{a}’ mı yoksa ‘{b}’ mi?"
            out[k+"N"]="Genel talebinizle ilgili biraz daha bilgi verir misiniz?"
    return out
