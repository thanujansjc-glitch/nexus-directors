#!/usr/bin/env python3
"""Build the password-protected Ventri members' page from the Club Desk page and a books snapshot."""
import json,re,datetime,os,base64,sys
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# Usage: python3 build.py <club-desk index.html> <books snapshot json> <password>
APP,SNAP,PW=sys.argv[1],sys.argv[2],sys.argv[3]
h=open(APP).read()
docs=json.load(open(SNAP))
upd=datetime.date.today().strftime('%d.%m.%Y')
plain=json.dumps({'docs':docs,'updated':upd},separators=(',',':')).encode()
salt,iv,it=os.urandom(16),os.urandom(12),250000
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=it).derive(PW.encode())
ct=AESGCM(key).encrypt(iv,plain,None)
b=lambda x:base64.b64encode(x).decode()
locked=json.dumps({'salt':b(salt),'iv':b(iv),'ct':b(ct),'iter':it})
h=h.replace('<meta name="viewport"','<meta name="robots" content="noindex,nofollow">\n<meta name="theme-color" content="#1f242b">\n<meta name="viewport"',1)
h=h.replace('<title>Ventri Club Desk</title>','<title>Ventri Members</title>')
h=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="The password-protected members\' page of a badminton club: club finances from the closed monthly accounts, each member\'s subscription record, tournament results and sponsors, and monthly accounts packs to download. Dark dashboard with KPI tiles and bottom tabs.">',h)
h=h.replace('<h1>Ventri Club Desk</h1>','<h1>Ventri Members</h1>')
h=h.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>\n','')
h=h.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>\n<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js"></script>\n','')
h=h.replace('<main id="view" aria-live="polite"><div class="empty">Loading the club books…</div></main>','<main id="view" aria-live="polite"><div class="empty">Opening…</div></main>')
h=h.replace('<script>\n{\n"use strict";','<script>window.__LOCKED='+locked+';</script>\n<script>\n{\n"use strict";',1)
import os
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'index.html'),'w').write(h)
print('written', len(h))
