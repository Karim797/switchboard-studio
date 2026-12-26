"""Local RC12 checks. Start disposable servers and fail on the first broken check."""
import os, sys, time, socket, subprocess as sp
from pathlib import Path
from contextlib import ExitStack
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise SystemExit("Run without -O so assertions are enabled")
env=dict(os.environ, BIND_ADDRESS="127.0.0.1", PYTHONUTF8="1")
for name in ('RENDER_EXTERNAL_URL','LLM_API_KEY','LLM_MODEL','LLM_BASE_URL','PYTHONOPTIMIZE','TWILIO_AUTH_TOKEN','PUBLIC_URL','RAILWAY_PUBLIC_DOMAIN','CHECKPOINT_DB','CONFORMANCE_OTARI_API_KEY'):env.pop(name,None)
def run(*args):
    print('Checking',*args[1:],flush=True)
    sp.run(args,env=env,check=True,timeout=150)
def serve(port,*args):
    address=('127.0.0.1',port)
    with socket.socket() as test:test.bind(address)
    child=sp.Popen([sys.executable,*args],env=dict(env,PORT=str(port)),stdout=sp.DEVNULL,stderr=sp.DEVNULL)
    def stop():
        child.terminate()
        try:child.wait(4)
        except sp.TimeoutExpired:child.kill();child.wait()
    stack.callback(stop)
    for _ in range(100):
        if child.poll() is not None:raise RuntimeError(f'Server exited on {port}')
        try:
            with socket.create_connection(address,.2):return
        except OSError:time.sleep(.1)
    raise RuntimeError(f'Server did not start on {port}')
py=sys.executable
with ExitStack() as stack:
    run(py,'-m','unittest')
    run(py,'fresh_cases.py')
    run(py,'case_benchmark.py')
    for port in (8588,8135):serve(port,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port),'--no-access-log')
    for case in ['local_load','reconnect_check','precision_browser','echo_browser','browser_check','pair_browser','invite_browser','knock_check']:run(py,case+'.py')
    run(py,'local_load.py','--quick')
    run(py,'journey.py')
    run(py,'quick_browser.py')
    run(py,'audit_browser.py')
print('Switchboard local checks passed. Carrier testing is separate.')
