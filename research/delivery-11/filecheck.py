"""Follow-up on actual temporary files. Optional jq and ffprobe run locally."""
import argparse
import collections
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from design import HERE,JOBS
from receivers import score
from recount import read, contrast


def try_tools(job, payload):
    """Parse via stdin without following supplied paths or executing generated code."""
    if job.key[0] in 'JD':
        raw=subprocess.run(['jq','--compact-output','.'],input=payload,timeout=8,capture_output=True,check=True)
        return json.loads(raw.stdout)==json.loads(payload)
    if job.key[0]=='S':
        args=['ffprobe','-v','error','-protocol_whitelist','pipe','-f','srt',
              '-show_entries','packet=pts_time,duration_time','-of','json','pipe:0']
        resp=subprocess.run(args,input=payload,timeout=8,capture_output=True,check=True)
        times=[(float(p['pts_time']),float(p['duration_time'])) for p in json.loads(resp.stdout)['packets']]
        source=payload.decode().splitlines()
        return len(times)==sum(' --> ' in s for s in source) and all(d==3 for _,d in times)
    raise ValueError('Unsupported native file')


def run(native=False):
    """Write every primary artifact exactly once and compare post-write scores."""
    rows=read()
    files=json.loads((HERE/'artifacts.json').read_text(encoding='utf-8'))
    totals=collections.Counter()
    probes=collections.Counter()
    unique={}
    for (m,a,g,k),r in rows.items():
        if g!='open':continue
        assert r['complete']
        job=JOBS[k]
        with tempfile.TemporaryDirectory() as d:
            for i in range(1+r['split']):
                ref=r['one' if i else 'zero']
                raw=files[ref].encode('utf-8')
                dest=Path(d)/str(i)/job.filename
                dest.parent.mkdir()
                dest.write_bytes(raw)
                final=dest.read_bytes()
                assert final==raw
                totals['actual_files']+=1
                for side in ([i] if r['split'] else [0,1]):
                    verdict=score(job,final.decode('utf-8'),side)
                    assert verdict==r['results'][side]
                    totals['scenario_scores']+=1
                if native and k[0] in 'JDS':
                    key=job.filename,ref
                    if key not in unique:
                        try:
                            unique[key]=try_tools(job,final)
                        except (subprocess.SubprocessError,KeyError,ValueError):
                            unique[key]=False
                    probes[job.filename+(' read' if unique[key] else ' rejected')]+=1
    omitted={k:dict(r,complete=False) if k[3].startswith('E') else r for k,r in rows.items()}
    return {'files':dict(totals),'additional_native_reads':dict(probes),'distinct_native_checks':len(unique),
            'excluding_copy':{a+'B':contrast(omitted,a)for a in 'SFP'}}


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--native',action='store_true',help="Also exercise local jq and ffprobe parsers")
    opt=ap.parse_args()
    if opt.native and not (shutil.which('jq') and shutil.which('ffprobe')):
        ap.error('The optional native pass requires jq and ffprobe')
    print(json.dumps(run(opt.native),indent=2))
