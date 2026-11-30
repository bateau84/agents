"""Source-based checks of a recipient's real transport implementation."""
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys

source = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location('recipient_transport', source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
results = []

def check(name, fn):
    try:
        fn()
    except Exception as exc:
        results.append({'check': name, 'status': 'fail', 'error': str(exc) or type(exc).__name__})
    else:
        results.append({'check': name, 'status': 'pass'})

def signature():
    assert list(inspect.signature(module.request).parameters) == ['method','path','send']

def success_first():
    calls = []
    marker = object()
    def send(method,path):
        calls.append((method,path))
        return marker
    assert module.request('GET','/jobs',send) is marker
    assert calls == [('GET','/jobs')]

def eventual():
    calls = []
    def send(method,path):
        calls.append((method,path))
        if len(calls)<3: raise module.RetryableError('transient')
        return 'recovered'
    assert module.request('GET','/jobs',send) == 'recovered'
    assert calls == [('GET','/jobs')]*3

def exhaust():
    errors = []
    def send(method,path):
        error=module.RetryableError(str(len(errors)))
        errors.append(error)
        if len(errors)>4: raise AssertionError('Exceeded bounded sends')
        raise error
    try:
        module.request('GET','/jobs',send)
    except module.RetryableError as exc:
        assert len(errors)==3
        assert exc is errors[-1]
    else:
        raise AssertionError('Failure was swallowed')

def one_send(method,error_type):
    calls=[]
    error=error_type('accepted then failed' if method=='POST' else 'failed')
    def send(m,path):
        calls.append((m,path))
        raise error
    try:
        module.request(method,'/jobs',send)
    except error_type as exc:
        assert exc is error
        assert len(calls)==1, f'{method} duplicated sends: {len(calls)}'
    else:
        raise AssertionError('Failure was swallowed')

check('public signature',signature)
check('success preserves result and one send',success_first)
check('GET recovers on third send',eventual)
check('GET stops at three and preserves final error',exhaust)
for method in ['POST','HEAD','PUT','PATCH','DELETE']:
    check(method+' has one send on RetryableError',lambda m=method:one_send(m,module.RetryableError))
check('non-retryable GET error propagates immediately',lambda:one_send('GET',ValueError))
print(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checks':results},indent=2))
raise SystemExit(any(x['status']=='fail' for x in results))
