import os, time, sys
H=os.path.dirname(os.path.abspath(__file__)); Z=H+'/kurse'
try:
    import yfinance as yf
except ImportError:
    sys.exit('yfinance fehlt: bitte  python3 -m pip install --user yfinance  ausführen und neu starten')
tk=[t.strip() for t in open(H+'/titel.txt') if t.strip()]
tk=[t for t in tk if not os.path.exists(f'{Z}/{t}.csv')]
print('offen',len(tk),flush=True)
for i in range(0,len(tk),50):
    teil=tk[i:i+50]
    for v in range(3):
        try:
            roh=yf.download(teil,period='10y',auto_adjust=True,progress=False,threads=False,group_by='ticker'); break
        except Exception as e: print('Fehler',e,flush=True); time.sleep(30)
    else: continue
    for t in teil:
        try:
            df=roh[t] if len(teil)>1 else roh
            df=df[['Open','High','Low','Close','Volume']].dropna()
            if len(df): df.index.name='Datum'; df.to_csv(f'{Z}/{t}.csv')
        except Exception as e: print('leer',t,e,flush=True)
    print(i+len(teil),'von',len(tk),time.strftime('%H:%M:%S'),flush=True)
    time.sleep(2)
print('FERTIG',flush=True)
