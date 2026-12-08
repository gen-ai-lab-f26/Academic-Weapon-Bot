"""Check the tracked working tree without printing sensitive matching values."""
from pathlib import Path
import json,re,subprocess,sys
paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
failures=[]
for name in paths:
 if not name or not Path(name).exists():continue
 data=Path(name).read_bytes()
 if b'\0' in data[:4096]:continue
 try:text=data.decode()
 except UnicodeDecodeError:continue
 if re.search(r'/'+'Users/'+r'(?!USER(?:/|\b))[^/\s]+',text):failures.append((name,'personal home path'))
 if name.startswith('benchmarks/results-'):
  value=json.loads(text)
  if any('answer' in row for row in value.get('rows',[])):failures.append((name,'full private model response'))
  if re.search(r'[A-Za-z0-9._+%-]+@(?:gmail\.com|nyu\.edu|stern\.nyu\.edu)',text,re.I):failures.append((name,'personal or institutional contact'))
 if name.endswith('.env.example'):
  for line in text.splitlines():
   if re.match(r'\w*(API_KEY|TOKEN|PASSWORD)=\S+',line):failures.append((name,'nonempty secret example'))
 if re.search(r'const AW_INSTALL_KEY\s*=\s*[\x27\x22][-_A-Za-z0-9]{43}[\x27\x22]',text):failures.append((name,'generated private installer'))
 if re.search(r'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',text) and not name.startswith('tests/'):failures.append((name,'private key marker'))
for path,kind in failures:print(path+': '+kind)
if failures:sys.exit(1)
print('Tracked-tree privacy checks passed; historical commits and contributor metadata are not erased by this check.')
