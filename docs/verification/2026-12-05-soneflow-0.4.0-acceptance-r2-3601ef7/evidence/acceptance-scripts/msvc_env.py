import hashlib
raw=(E/'msvc-discovery.log').read_bytes();text=raw.decode('cp950');(ROOT/'tmp-r2/msvc-discovery.cp950.raw').write_bytes(raw);(E/'msvc-discovery.log').write_text(text,encoding='utf-8');found=json.loads(text);(ROOT/'tmp-r2/vs-discovery.json').write_text(json.dumps(found),encoding='utf-8')
(E/'msvc-discovery-encoding.json').write_text(json.dumps({'original_encoding':'cp950','delivery_encoding':'utf-8','original_stdout_sha256':hashlib.sha256(raw).hexdigest(),'discovery_exit':0,'initial_parser_error':'UTF-8 decoding failed; parsed original output as active CP950 without rerunning discovery.'},indent=2),encoding='utf-8')
vs=pathlib.Path(found[0]['installationPath']);dev=vs/'Common7/Tools/VsDevCmd.bat'
script='@echo off\r\ncall "'+str(dev)+'" -arch=amd64 -host_arch=amd64 >nul\r\nif errorlevel 1 exit /b %errorlevel%\r\n'
for key in ['PATH','INCLUDE','LIB','LIBPATH']:script+='echo '+key+'=%'+key+'%\r\n'
script+='exit /b 0\r\n';(ROOT/'tmp-r2/msvc-env.cmd').write_text(script,encoding='ascii')
p=run('msvc-env',['cmd','/d','/c',str(ROOT/'tmp-r2/msvc-env.cmd')],ROOT)
# Store only the compiler-required environment keys, not credentials or all environment variables.
text=p.stdout.decode('cp950');(E/'msvc-env.log').write_text(text,encoding='utf-8');env={l.split('=',1)[0]:l.split('=',1)[1] for l in text.splitlines() if '=' in l and l.split('=',1)[0] in ['PATH','INCLUDE','LIB','LIBPATH']}
(ROOT/'tmp-r2/msvc-env.json').write_text(json.dumps(env),encoding='utf-8');print('Developer environment acquired:',sorted(env))
