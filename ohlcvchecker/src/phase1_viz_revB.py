"""Rev-B Phase-1 viz: prep + build target_eda & candles_extrema HTMLs.
Horizons 3..233, zone/rvol/gap regimes, swing-leg panels.
Run: ./.venv/bin/python src/phase1_viz_revB.py
"""
import json, os, time
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.compute as pc, pyarrow.dataset as ds

ROOT=os.path.expanduser("~/projects/signals/ohlcvchecker"); PROC=f"{ROOT}/data/processed"
EXT=f"{PROC}/excursions_ext.parquet"; VIZ=f"{ROOT}/reports/viz"; OUT=f"{PROC}/viz_prep/revB"
HZ=[3,5,8,13,21,34,55,89,144,233]; DS=ds.dataset(EXT); PLOTLY="https://cdn.plot.ly/plotly-2.35.2.min.js"
SAMPLE_N=400_000; RNG=np.random.default_rng(20261122)
os.makedirs(OUT,exist_ok=True); os.makedirs(VIZ,exist_ok=True)

PCT_EDGES=np.unique(np.round(np.concatenate([-np.geomspace(60,5,41),np.linspace(-5,5,21),np.geomspace(5,60,41)]),6))
ATR_EDGES=np.round(np.arange(-15,40.25,0.25),4)
QLEV=[0.125,0.25,0.5,0.75,0.875]
CORE_REGS=["all","vol0","vol1","vol2","trd-1","trd0","trd1","mwf","nonmwf","zone_top","zone_upmid","zone_chop","zone_downmid","zone_bot","zone_turn","zone_mid"]
ALL_REGS=CORE_REGS  # sample cells use same set
REG_LABEL={"all":"All","vol0":"Vol low","vol1":"Vol mid","vol2":"Vol high","trd-1":"Trend down","trd0":"Trend flat","trd1":"Trend up","mwf":"MWF","nonmwf":"non-MWF","zone_top":"Zone top (2)","zone_upmid":"Zone up-mid (1)","zone_chop":"Zone chop (0)","zone_downmid":"Zone down-mid (-1)","zone_bot":"Zone bottom (-2)","zone_turn":"Turning |zone|=2","zone_mid":"Middle |zone|=1"}
COLS=["market","wd","mfe_pct","mae_pct","ret_pct","mfe_atr","mae_atr","mae_before_peak_atr","dd_before_peak_atr","path_eff","vel_pct","vel_atr","dur_peak","dur_bottom","vol_reg","trd_reg","zone","zone_prox_pct","gap_day","rvol_hi"]

def qlist(v):
    v=v[np.isfinite(v)]
    if v.size==0: return [None]*5
    return [round(float(x),5) for x in np.quantile(v,QLEV)]

def reg_masks(d):
    mwf=np.isin(d["wd"],[0,2,4]); z=d["zone"]
    return {"all":np.ones(len(z),bool),"vol0":d["vol_reg"]==0,"vol1":d["vol_reg"]==1,"vol2":d["vol_reg"]==2,
      "trd-1":d["trd_reg"]==-1,"trd0":d["trd_reg"]==0,"trd1":d["trd_reg"]==1,"mwf":mwf,"nonmwf":~mwf,
      "zone_top":z==2,"zone_upmid":z==1,"zone_chop":z==0,"zone_downmid":z==-1,"zone_bot":z==-2,
      "zone_turn":np.abs(z)==2,"zone_mid":np.abs(z)==1}

def prep():
    t0=time.time(); payload={"HZ":HZ,"reg_label":REG_LABEL,"pct_edges":PCT_EDGES.tolist(),"atr_edges":ATR_EDGES.tolist(),
      "scaling":{},"cells":{},"mix":{},"legs":{},"counts":{}}
    for H in HZ:
        th=time.time()
        t=DS.to_table(columns=COLS,filter=pc.field("H")==H).to_pandas()
        n=len(t); payload["counts"][str(H)]=int(n)
        d={c:t[c].to_numpy() for c in COLS}
        # percent/down transforms
        d["mfe_pct_p"]=d["mfe_pct"]*100; d["mae_pct_down"]=-d["mae_pct"]*100; d["ret_pct_p"]=d["ret_pct"]*100
        d["mae_atr_down"]=-d["mae_atr"]; d["mae_bpeak_down"]=-d["mae_before_peak_atr"]; d["vel_pct_p"]=d["vel_pct"]*100
        RM=reg_masks(d); mk={"USD":d["market"]=="USD","CAD":d["market"]=="CAD","Both":np.ones(n,bool)}
        # ---- exact scaling: market x core reg, full data quantiles
        scal_metrics=["mfe_pct_p","mae_pct_down","ret_pct_p","mfe_atr","mae_atr_down","mae_bpeak_down","path_eff","vel_atr"]
        for mname in ["USD","CAD","Both"]:
            for rname in CORE_REGS:
                m=mk[mname]&RM[rname]
                if m.sum()<100: continue
                payload["scaling"][f"{H}|{mname}|{rname}"]={met:qlist(d[met][m]) for met in scal_metrics}
        # ---- data mix exact counts, per market so the mix panels respond to the market control
        def mix_for(mask):
            z=d["zone"][mask]; prox=np.abs(d["zone_prox_pct"])[mask]; nn=int(mask.sum())
            rv=d["rvol_hi"][mask]==1; gd=d["gap_day"][mask]==1
            mx={"n":nn}
            for zv in [2,1,0,-1,-2]: mx[f"zone_{zv}"]=int((z==zv).sum())
            mx["zone_turn"]=int((np.abs(z)==2).sum()); mx["zone_mid"]=int((np.abs(z)==1).sum()); mx["zone_chop"]=int((z==0).sum())
            for band in [0.05,0.10,0.20]: mx[f"prox_le_{band}"]=int(np.nansum(prox<=band))
            mx["prox_finite"]=int(np.isfinite(prox).sum())
            mx["rvol_hi"]=int(rv.sum()); mx["gap_day"]=int(gd.sum())
            mx["zone_x_rvolhi"]={str(zv):int(((z==zv)&rv).sum()) for zv in [2,1,0,-1,-2]}
            mx["zone_x_gap"]={str(zv):int(((z==zv)&gd).sum()) for zv in [2,1,0,-1,-2]}
            for src,lab in [("dur_peak","peak"),("dur_bottom","bottom")]:
                dv=np.clip(d[src][mask].astype(np.int64),1,H)
                mx[f"dur_{lab}_boundary_share"]=float((dv==H).mean()) if nn else 0.0
                mx[f"dur_{lab}_median"]=float(np.median(dv)) if nn else 0.0
            return mx
        payload["mix"][str(H)]={mm:mix_for(mk[mm]) for mm in ["Both","USD","CAD"]}
        # ---- sample cells: market x reg x rvol x gap
        idx=RNG.choice(n,min(SAMPLE_N,n),replace=False); idx.sort()
        s={c:d[c][idx] for c in d}; sRM=reg_masks(s); sMk={"USD":s["market"]=="USD","CAD":s["market"]=="CAD","Both":np.ones(len(idx),bool)}
        rvolm={"all":np.ones(len(idx),bool),"hi":s["rvol_hi"]==1,"lo":s["rvol_hi"]==0}
        gapm={"all":np.ones(len(idx),bool),"yes":s["gap_day"]==1,"no":s["gap_day"]==0}
        hist_metrics=[("mfe_pct_p",PCT_EDGES),("mae_pct_down",PCT_EDGES),("mfe_atr",ATR_EDGES),("mae_atr_down",ATR_EDGES)]
        for mname in ["USD","CAD","Both"]:
            for rname in ALL_REGS:
                for rv in ["all","hi","lo"]:
                    for gp in ["all","yes","no"]:
                        m=sMk[mname]&sRM[rname]&rvolm[rv]&gapm[gp]; nn=int(m.sum())
                        if nn<50: continue
                        key=f"{H}|{mname}|{rname}|{rv}|{gp}"
                        cell={"n_sample":nn,"q":{met:qlist(s[met][m]) for met in ["mfe_pct_p","mae_pct_down","ret_pct_p","mfe_atr","mae_atr_down","mae_bpeak_down","path_eff","vel_atr"]},"hist":{}}
                        for met,edges in hist_metrics:
                            v=s[met][m]; v=v[np.isfinite(v)]
                            cnt=np.bincount(np.searchsorted(edges,v,side="right"),minlength=len(edges)+1)
                            cell["hist"][met]=cnt.tolist()
                        payload["cells"][key]=cell
        print(f"H={H} n={n:,} sample={len(idx):,} cells={len(payload['cells'])} {time.time()-th:.0f}s",flush=True)
        del t,d,s
    # ---- swing legs (full)
    legs=pd.read_parquet(f"{PROC}/swing_legs.parquet")
    payload["legs"]["n"]=int(len(legs))
    L={"by_dir":{},"by_R":{},"by_dir_R":{},"dur_hist":{},"vel_hist":{},"eff_hist":{},"by_market_dir":{},"by_vol":{},"by_trd":{}}
    legs["abs_pct"]=legs["pct_chg"].abs(); legs["abs_atr"]=legs["atr_chg"].abs(); legs["abs_vel_pct"]=legs["vel_pct"].abs(); legs["abs_vel_atr"]=legs["vel_atr"].abs()
    for dirv in [1,-1]:
        sub=legs[legs.dir==dirv]
        L["by_dir"][str(dirv)]={"n":int(len(sub)),"dur":qlist(sub.dur_bars.to_numpy(float)),"pct":qlist(sub.abs_pct.to_numpy(float)),"atr":qlist(sub.abs_atr.to_numpy(float)),"vel_pct":qlist(sub.abs_vel_pct.to_numpy(float)),"vel_atr":qlist(sub.abs_vel_atr.to_numpy(float)),"eff":qlist(sub.path_eff.to_numpy(float)),"dur_mean":float(sub.dur_bars.mean()),"dur_med":float(sub.dur_bars.median())}
    for rv in sorted(legs.R.unique()):
        sub=legs[legs.R==rv]
        L["by_R"][str(int(rv))]={"n":int(len(sub)),"dur":qlist(sub.dur_bars.to_numpy(float)),"dur_mean":float(sub.dur_bars.mean()),"dur_med":float(sub.dur_bars.median()),"pct":qlist(sub.abs_pct.to_numpy(float)),"vel_atr":qlist(sub.abs_vel_atr.to_numpy(float)),"eff":qlist(sub.path_eff.to_numpy(float))}
        for dirv in [1,-1]:
            s2=sub[sub.dir==dirv]
            L["by_dir_R"][f"{int(rv)}|{dirv}"]={"n":int(len(s2)),"dur":qlist(s2.dur_bars.to_numpy(float)),"dur_mean":float(s2.dur_bars.mean()),"dur_med":float(s2.dur_bars.median()),"pct_med":float(s2.abs_pct.median()),"vel_atr_med":float(s2.abs_vel_atr.median()),"eff_med":float(s2.path_eff.median())}
    # histograms: dur 1..120 clipped, vel_atr abs log-ish bins, eff 0..1
    for dirv in [1,-1]:
        sub=legs[legs.dir==dirv]
        dv=np.clip(sub.dur_bars.to_numpy(int),1,120); L["dur_hist"][str(dirv)]=np.bincount(dv,minlength=121)[1:].tolist()
        ve=np.quantile(sub.abs_vel_atr.to_numpy(float)[np.isfinite(sub.abs_vel_atr)],np.linspace(0,1,41)) if len(sub) else np.linspace(0,1,41)
        L["vel_hist"][str(dirv)]={"edges":[round(float(x),5) for x in ve],"counts":np.histogram(sub.abs_vel_atr.to_numpy(float),bins=ve)[0].tolist()}
        ee=np.linspace(0,1,26); L["eff_hist"][str(dirv)]={"edges":ee.tolist(),"counts":np.histogram(np.clip(sub.path_eff.to_numpy(float),0,1),bins=ee)[0].tolist()}
    for mkt in ["USD","CAD"]:
        for dirv in [1,-1]:
            sub=legs[(legs.market==mkt)&(legs.dir==dirv)]
            L["by_market_dir"][f"{mkt}|{dirv}"]={"n":int(len(sub)),"dur_med":float(sub.dur_bars.median()),"dur_mean":float(sub.dur_bars.mean()),"eff_med":float(sub.path_eff.median())}
    for vr in sorted(legs.vol_reg.dropna().unique()):
        sub=legs[legs.vol_reg==vr]; L["by_vol"][str(int(vr))]={"n":int(len(sub)),"dur_med":float(sub.dur_bars.median()),"eff_med":float(sub.path_eff.median()),"vel_atr_med":float(sub.abs_vel_atr.median())}
    for tr in sorted(legs.trd_reg.dropna().unique()):
        sub=legs[legs.trd_reg==tr]; L["by_trd"][str(int(tr))]={"n":int(len(sub)),"dur_med":float(sub.dur_bars.median()),"eff_med":float(sub.path_eff.median())}
    # ---- leg cells conditioned on (market, leg-regime, dir, R) so leg panels respond to the controls
    LEG_REGS={"all":np.ones(len(legs),bool),"vol0":legs.vol_reg==0,"vol1":legs.vol_reg==1,"vol2":legs.vol_reg==2,
              "trd-1":legs.trd_reg==-1,"trd0":legs.trd_reg==0,"trd1":legs.trd_reg==1}
    MKMAP={"USD":legs.market=="USD","CAD":legs.market=="CAD","Both":np.ones(len(legs),bool)}
    def lhists(sub):
        if len(sub)==0: return None
        dv=np.clip(sub.dur_bars.to_numpy(int),1,120); dh=np.bincount(dv,minlength=121)[1:].tolist()
        va=sub.abs_vel_atr.to_numpy(float); va=va[np.isfinite(va)]
        edges=np.unique(np.quantile(va,np.linspace(0,1,41))) if va.size else np.array([0.0,1.0])
        if edges.size<2: edges=np.array([0.0,float(va.max())+1e-6]) if va.size else np.array([0.0,1.0])
        vh={"edges":[round(float(x),5) for x in edges],"counts":np.histogram(va,bins=edges)[0].tolist()}
        ee=np.linspace(0,1,26); eh={"edges":ee.tolist(),"counts":np.histogram(np.clip(sub.path_eff.to_numpy(float),0,1),bins=ee)[0].tolist()}
        return {"n":int(len(sub)),"dur_hist":dh,"vel_hist":vh,"eff_hist":eh,"dur_med":float(sub.dur_bars.median()),
                "dur_mean":float(sub.dur_bars.mean()),"pct_med":float(sub.abs_pct.median()),
                "vel_atr_med":float(sub.abs_vel_atr.median()),"eff_med":float(sub.path_eff.median())}
    L["cells"]={}
    for mkn,mkm in MKMAP.items():
        for rgn,rgm in LEG_REGS.items():
            for d in [1,-1]:
                for R in [3,5]:
                    c=lhists(legs[mkm&rgm&(legs.dir==d)&(legs.R==R)])
                    if c and c["n"]>=20: L["cells"][f"{mkn}|{rgn}|{d}|{R}"]=c
    # 13 vs 21 timing shift explicitly
    payload["legs"].update(L)
    with open(f"{OUT}/target_payload.json","w") as f: json.dump(payload,f,separators=(",",":"))
    print("legs n",len(legs),"payload bytes",os.path.getsize(f"{OUT}/target_payload.json"),flush=True)
    return payload

def atr14(h,l,c):
    tr=np.maximum(h-l,np.maximum(np.abs(h-np.roll(c,1)),np.abs(l-np.roll(c,1)))); tr[0]=h[0]-l[0]
    a=tr.copy()
    for i in range(1,len(tr)): a[i]=(a[i-1]*13+tr[i])/14
    return a

def piv_flags(h,l,R):
    n=len(h); hi=np.zeros(n,bool); lo=np.zeros(n,bool)
    for i in range(R,n-R):
        hi[i]=(h[i]>=h[i-R:i+R+1].max()) and (h[i]>h[i-R:i].max())
        lo[i]=(l[i]<=l[i-R:i+R+1].min()) and (l[i]<l[i-R:i].min())
    return hi,lo

def build_candles():
    PRE,POST=120,260; CTX=[5,13,21,34,89,233]
    tickers=[("USD","AAPL"),("USD","SMCI"),("CAD","RY"),("CAD","HUT")]
    eps=[]
    for mkt,tk in tickers:
        raw=pd.read_parquet(f"{PROC}/market={mkt}/symbol={tk}.parquet",columns=["date","open","high","low","close","volume","ok"])
        df=raw[raw.ok].sort_values("date").reset_index(drop=True); n=len(df)
        dstr=df["date"].astype(str).to_numpy(); idx={s:i for i,s in enumerate(dstr)}
        h=df.high.to_numpy(np.float32); l=df.low.to_numpy(np.float32); c=df.close.to_numpy(np.float32); o=df.open.to_numpy(np.float32); v=df.volume.to_numpy(np.float32)
        atr=atr14(h,l,c).astype(np.float32)
        # excursions for this ticker H=21 + zone lookup (H=3 date-level zone same per date)
        ex=DS.to_table(columns=["date","H","zone","zone_prox_pct","gap_day","atr_gap","rvol_hi","mfe_atr","mae_atr","ret_pct","dur_peak","dur_bottom","mae_before_peak_atr"],filter=(pc.field("market")==mkt)&(pc.field("ticker")==tk)).to_pandas()
        ex["ds"]=ex.date.astype(str)
        zmap={r.ds:(int(r.zone),float(r.zone_prox_pct),int(r.gap_day),float(r.atr_gap),int(r.rvol_hi)) for r in ex[ex.H==3].itertuples()}
        e21=ex[ex.H==21].copy(); e21["t"]=e21.ds.map(idx); e21=e21[(e21.t>=PRE)&(e21.t<=n-1-POST)]
        picks=[]; used=set()
        # a median move, b tail mfe, c tail mae, d turning zone (|zone|=2) with large |ret|, e gap_day
        cands=[("median_move",e21.reindex((e21.ret_pct-e21.ret_pct.median()).abs().sort_values(kind="stable").index)),
               ("tail_breakout",e21.sort_values("mfe_atr",ascending=False)),
               ("mae_spike",e21.sort_values("mae_atr")),
               ("turning_zone",e21[np.abs(e21.zone)==2].sort_values("ret_pct",key=lambda s:s.abs(),ascending=False)),
               ("gap_day",e21[e21.gap_day==1].sort_values("mfe_atr",ascending=False))]
        # de-dupe by t, take 3 per ticker: median, tail, then first available of turning/gap/mae
        chosen=[]
        for name,sub in cands:
            for _,r in sub.iterrows():
                tt=int(r.t)
                if tt not in used: used.add(tt); chosen.append((name,r)); break
            if len(chosen)>=4: break
        chosen=chosen[:4]
        for name,r in chosen:
            tt=int(r.t); eid=f"{mkt}_{tk}_{name}_{r.ds}"
            ctx={}
            for _,rr in ex[ex.ds==r.ds].iterrows():
                hh=int(rr.H)
                for f_ in ["mfe_atr","mae_atr","ret_pct","mae_before_peak_atr"]: ctx[f"{f_}_h{hh}"]=float(rr[f_])
                ctx[f"dur_peak_h{hh}"]=float(rr.dur_peak); ctx[f"dur_bottom_h{hh}"]=float(rr.dur_bottom)
            hi3,lo3=piv_flags(h,l,3); hi5,lo5=piv_flags(h,l,5)
            s,e=tt-PRE,tt+POST+1
            bars=[]
            for i in range(s,e):
                ds_=dstr[i]; z=zmap.get(ds_,(0,float("nan"),0,float("nan"),0))
                gap_flag=int(abs(o[i]/c[i-1]-1)>0.04) if i>0 else 0
                bars.append({"rel":int(i-tt),"date":ds_,"o":float(o[i]),"h":float(h[i]),"l":float(l[i]),"c":float(c[i]),"v":float(v[i]),"atr":float(atr[i]),
                  "zone":z[0],"prox":z[1],"gap_day":z[2],"atr_gap":z[3],"rvol_hi":z[4],"gap_ohlc":gap_flag,
                  "p3":int(1 if hi3[i] else (-1 if lo3[i] else 0)),"p5":int(1 if hi5[i] else (-1 if lo5[i] else 0))})
            # peak/bottom per H from OHLC forward window
            marks={}
            for hh in CTX:
                hw=h[tt+1:tt+hh+1]; lw=l[tt+1:tt+hh+1]
                if len(hw)==hh: marks[str(hh)]={"peak_rel":int(np.argmax(hw)+1),"peak":float(hw.max()),"bottom_rel":int(np.argmin(lw)+1),"bottom":float(lw.min())}
            eps.append({"id":eid,"market":mkt,"ticker":tk,"type":name,"anchor":r.ds,"t":tt,"close_t":float(c[tt]),"atr_t":float(atr[tt]),
              "zone":int(r.zone),"prox":float(r.zone_prox_pct),"gap_day":int(r.gap_day),"rvol_hi":int(r.rvol_hi),
              "ctx":ctx,"bars":bars,"marks":marks})
    with open(f"{OUT}/candle_payload.json","w") as f: json.dump(eps,f,separators=(",",":"))
    print("candle eps",len(eps),"bytes",os.path.getsize(f"{OUT}/candle_payload.json"),flush=True)
    return eps

PAGE="""<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0"><title>{title}</title><script src="{cdn}"></script>
<style>body{{font-family:system-ui,sans-serif;margin:0;background:#fafafa;color:#222}}.topbar{{position:sticky;top:0;z-index:10;background:#fafafa;border-bottom:1px solid #ddd;padding:8px 12px 6px;box-shadow:0 1px 4px rgba(0,0,0,.06)}}.topbar h3{{margin:0 0 6px}}.ctl{{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;align-items:center}}.ctl input{{width:66px;font-size:12px;padding:2px 4px}}.wrap{{padding:12px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}.card{{background:#fff;border:1px solid #ddd;border-radius:6px;padding:4px}}.note{{font-size:12px;color:#555;padding:4px 6px;line-height:1.55}}.note b{{color:#333}}.note .row{{display:block}}.note .k{{color:#333;font-weight:600}}@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}</style></head><body>{body}<script>{js}</script></body></html>"""

TARGET_JS=r"""
const D=__DATA__; const $=id=>document.getElementById(id);
const fill=(sel,items)=>{sel.innerHTML='';items.forEach(([v,l])=>{const o=document.createElement('option');o.value=v;o.text=l;sel.appendChild(o);});};
const H=$('selH'),SC=$('selSc'),MK=$('selMk'),RG=$('selRg'),RV=$('selRv'),GP=$('selGp'),DIR=$('selDir'),XN=$('xmin'),XX=$('xmax');
const DL=()=>DIR.value==='up'?[1]:DIR.value==='down'?[-1]:[1,-1];
const xr=()=>{const a=parseFloat(XN.value),b=parseFloat(XX.value);return (isFinite(a)&&isFinite(b)&&b>a)?[a,b]:undefined;};
const resetX=()=>{XN.value='';XX.value='';render();};
fill(H,D.HZ.map(h=>[h,h+' bars'])); fill(SC,[['pct','% '],['atr','ATR']]); fill(MK,[['Both','Both'],['USD','USD'],['CAD','CAD']]);
fill(RG,Object.keys(D.reg_label).map(r=>[r,D.reg_label[r]])); fill(RV,[['all','RVOL all'],['hi','RVOL high'],['lo','RVOL low']]); fill(GP,[['all','Gap all'],['yes','Gap day'],['no','No gap']]); fill(DIR,[['both','Legs both'],['up','Up only'],['down','Down only']]);
H.value=21;SC.value='atr';MK.value='Both';RG.value='all';RV.value='all';GP.value='all';DIR.value='both';
const sel=()=>({h:+H.value,sc:SC.value,mk:MK.value,rg:RG.value,rv:RV.value,gp:GP.value});
// leg cells: legs carry market + vol/trend regime labels (no H) -> condition on those; other regimes fall back to 'all'
const LG=s=>['vol0','vol1','vol2','trd-1','trd0','trd1'].includes(s)?s:'all';
const lc=(mk,rg,d,R)=>{const L=D.legs,k=`${mk}|${LG(rg)}|${d}|${R}`;return L.cells[k]||L.cells[`Both|${LG(rg)}|${d}|${R}`]||L.cells[`Both|all|${d}|${R}`];};
const sum2=(a,b)=>a.map((v,i)=>v+b[i]);
const LGCAP=s=>`${s.mk} · ${D.reg_label[s.rg]}`;
const LAY={margin:{t:40,r:20,b:50,l:60},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{color:'#333'},legend:{orientation:'h',y:-0.2,font:{size:9}}};
const CFG={responsive:true,displaylogo:false}; const fmt=v=>(v===null||v===undefined||!isFinite(v))?'n/a':(Math.abs(v)>=100?v.toFixed(0):v.toFixed(2));
function cell(s){return D.cells[`${s.h}|${s.mk}|${s.rg}|${s.rv}|${s.gp}`];}
function p1(){const s=sel();const c=cell(s);if(!c){$('p1note').textContent='No sample cell (n<50)';return;}
 const edges=s.sc==='pct'?D.pct_edges:D.atr_edges; const cx=edges.slice(0,-1).map((v,i)=>(v+edges[i+1])/2);
 const mKey=s.sc==='pct'?'mfe_pct_p':'mfe_atr', dKey=s.sc==='pct'?'mae_pct_down':'mae_atr_down';
 const qm=c.q[mKey],qd=c.q[dKey]; const shapes=[]; const band=(arr,col,a,b)=>{if(arr&&arr[a]!=null&&arr[b]!=null)shapes.push({type:'rect',xref:'x',yref:'paper',x0:arr[a],x1:arr[b],y0:0,y1:1,fillcolor:col,line:{width:0},layer:'below'});};
 band(qm,'rgba(46,158,91,.25)',1,3);band(qm,'rgba(46,158,91,.08)',0,4);band(qd,'rgba(192,57,43,.25)',1,3);band(qd,'rgba(192,57,43,.08)',0,4);
 const ann=[];const lab=(a,i,t,col)=>{if(a&&a[i]!=null)ann.push({x:a[i],y:1,yref:'paper',text:t+' '+fmt(a[i]),showarrow:false,yanchor:'bottom',font:{size:10,color:col}});};
 lab(qm,2,'MFE P50','#2e9e5b');lab(qd,2,'MAE P50','#c0392b');
 Plotly.react('p1',[{x:cx,y:c.hist[mKey],type:'bar',name:'MFE',marker:{color:'#2e9e5b'}},{x:cx,y:c.hist[dKey],type:'bar',name:'MAE-down (+)',marker:{color:'#c0392b'},opacity:.55}],
  Object.assign({},LAY,{title:`MFE / MAE histogram — H=${s.h} · ${s.sc} · ${s.mk} · ${D.reg_label[s.rg]}`,barmode:'overlay',shapes,annotations:ann,xaxis:{title:s.sc==='pct'?'%':'ATR',range:xr(),autorange:xr()?'false':true},yaxis:{title:'sample count'}}),CFG);
 $('p1note').innerHTML=`<span class="row"><span class="k">Bands</span> dark = middle 50% [P25,P75] · light = middle 75% [P12.5,P87.5] · outside = edge/tail.</span>`+
  `<span class="row"><span class="k">MFE</span> q (P12.5/25/50/75/87.5) = ${qm.map(fmt).join(' / ')}</span>`+
  `<span class="row"><span class="k">MAE</span> q = ${qd.map(fmt).join(' / ')} (shown as downside, +)</span>`+
  `<span class="row">Cell hist + quantiles from a 400k/H sample (n=${c.n_sample}); scaling (p2) and mix (p5) are exact full-data.</span>`;}
function p2(){const s=sel();const traces=[];const names=['P12.5','P25','P50','P75','P87.5'];
 const ser=(met)=>D.HZ.map(hh=>{const v=D.scaling[`${hh}|${s.mk}|${s.rg}`];return v?v[met]:null;});
 const cols={mfe_pct_p:'#2e9e5b',mae_pct_down:'#c0392b',mae_bpeak_down:'#7d3c98',ret_pct_p:'#2d6cdf'};
 const map={pct:['mfe_pct_p','mae_pct_down','ret_pct_p'],atr:['mfe_atr','mae_atr_down','mae_bpeak_down']};
 map[s.sc].forEach(m=>names.forEach((nm,i)=>traces.push({x:D.HZ,y:ser(m).map(a=>a?a[i]:null),type:'scatter',mode:'lines+markers',name:`${m} ${nm}`,line:{color:cols[m],dash:i===2?'solid':'dot',width:i===2?3:1.2},marker:{size:4}})));
 Plotly.react('p2',traces,Object.assign({},LAY,{title:`Scaling — H 3..233 · ${s.sc} · ${s.mk} · ${D.reg_label[s.rg]}`,xaxis:{title:'H',type:'log',tickvals:D.HZ,ticktext:D.HZ.map(String)},yaxis:{title:s.sc==='pct'?'%':'ATR (MAE-before-peak shown +)',zeroline:true}}),CFG);}
function p3(){const s=sel();const k=[...Array(120)].map((_,i)=>i+1);const cap=LGCAP(s);const Hh=s.h;const dd=DL();
 const hist=d=>sum2(lc(s.mk,s.rg,d,3).dur_hist,lc(s.mk,s.rg,d,5).dur_hist);
 const tr=dd.map(d=>({x:k,y:hist(d),type:'bar',name:d===1?'up bottom→top':'down top→bottom',marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:d===1?1:.6}));
 const shp=[{type:'rect',xref:'x',yref:'paper',x0:Hh+0.5,x1:120.5,y0:0,y1:1,fillcolor:'rgba(120,120,120,.14)',line:{width:0},layer:'below'}];
 const ann=[{x:Math.min((Hh+121)/2,118),y:1,yref:'paper',text:`beyond H=${Hh}`,showarrow:false,yanchor:'bottom',font:{size:10,color:'#777'}}];
 Plotly.react('p3a',tr,Object.assign({},LAY,{barmode:'group',title:`Leg duration vs horizon H=${Hh} — ${DIR.value==='both'?'up vs down':DIR.value} · ${cap}`,xaxis:{title:'dur_bars (1..120)'},yaxis:{title:'legs'},shapes:shp,annotations:ann}),CFG);
 const cxh=a=>a.edges.slice(0,-1).map((v,i)=>(v+a.edges[i+1])/2);
 const vtr=dd.map(d=>{const h=lc(s.mk,s.rg,d,3).vel_hist;return {x:cxh(h),y:h.counts,type:'bar',name:(d===1?'up':'down')+' |vel_ATR|',marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:d===1?1:.6};});
 Plotly.react('p3b',vtr,Object.assign({},LAY,{barmode:'group',title:`Leg velocity |ATR| per bar (R=3) · ${cap}`,xaxis:{title:'|vel_atr| (quantile bins)'},yaxis:{title:'legs'}}),CFG);
 const kp=d=>{const h=hist(d),t=h.reduce((a,b)=>a+b,0),ke=h.slice(0,Hh).reduce((a,b)=>a+b,0);return [ke,t-ke,t];};
 const rows=[['R=3 up',lc(s.mk,s.rg,1,3)],['R=3 down',lc(s.mk,s.rg,-1,3)],['R=5 up',lc(s.mk,s.rg,1,5)],['R=5 down',lc(s.mk,s.rg,-1,5)]];
 $('p3note').innerHTML=`<span class="row"><span class="k">Horizon cut H=${Hh}</span> — share of legs completing within H: `+dd.map(d=>{const[ke,ce,t]=kp(d);return `${d===1?'up':'down'} ${(100*ke/t).toFixed(1)}%`;}).join(' · ')+`  |  beyond H (grey band): `+dd.map(d=>{const[ke,ce,t]=kp(d);return `${d===1?'up':'down'} ${(100*ce/t).toFixed(1)}%`;}).join(' · ')+`</span>`+
  `<span class="row"><span class="k">Selection</span> ${cap} · ${DIR.value==='both'?'up+down':DIR.value}. Leg durations are horizon-independent; the H cut (grey band) is what scales with bars.</span>`+
  `<span class="row"><span class="k">R=3 vs R=5 timing</span> (pivot confirmation at index+R):</span>`+
  rows.map(([n,v])=>`<span class="row">· ${n}: n=${v.n.toLocaleString()} · dur med ${v.dur_med} (mean ${v.dur_mean.toFixed(1)}) · %chg med ${v.pct_med.toFixed(2)} · |vel_atr| med ${v.vel_atr_med.toFixed(2)} · path_eff med ${v.eff_med.toFixed(2)}</span>`).join('')+
  `<span class="row">R5 legs run ~2–3 bars longer than R3 (extra confirmation lag).</span>`;}
function p4(){const L=D.legs;const s=sel();const dd=DL();
 const eh=d=>{const a=lc(s.mk,s.rg,d,3).eff_hist,b=lc(s.mk,s.rg,d,5).eff_hist;return {edges:a.edges,counts:sum2(a.counts,b.counts)};};
 const cx=a=>a.edges.slice(0,-1).map((v,i)=>(v+a.edges[i+1])/2);
 const tr=dd.map(d=>{const e=eh(d);return {x:cx(e),y:e.counts,type:'bar',name:(d===1?'up':'down')+' path_eff',marker:{color:d===1?'#2e9e5b':'#c0392b'},opacity:d===1?1:.6};});
 Plotly.react('p4a',tr,Object.assign({},LAY,{barmode:'group',title:`Path efficiency (legs) · ${LGCAP(s)}`,xaxis:{title:'path_eff 0..1',range:[0,1]},yaxis:{title:'legs'}}),CFG);
 const c=cell(s);
 Plotly.react('p4b',[{y:c?c.q.path_eff:[],type:'box',name:`excursion path_eff H=${s.h} ${s.mk} ${D.reg_label[s.rg]}`,boxpoints:'outliers'}],
  Object.assign({},LAY,{title:`Excursion path_eff — H=${s.h} · ${s.mk} · ${D.reg_label[s.rg]}`,yaxis:{title:'path_eff',range:[0,1]}}),CFG);
 $('p4note').innerHTML=c?`<span class="row"><span class="k">Excursion path_eff</span> (H=${s.h}, ${s.mk}, ${D.reg_label[s.rg]}) q (P12.5/25/50/75/87.5) = ${c.q.path_eff.map(fmt).join(' / ')} · vel_atr q = ${c.q.vel_atr.map(fmt).join(' / ')}</span>`+
  `<span class="row"><span class="k">Leg path_eff med</span> (${LGCAP(s)}) — up: R3 ${lc(s.mk,s.rg,1,3).eff_med.toFixed(2)} / R5 ${lc(s.mk,s.rg,1,5).eff_med.toFixed(2)} · down: R3 ${lc(s.mk,s.rg,-1,3).eff_med.toFixed(2)} / R5 ${lc(s.mk,s.rg,-1,5).eff_med.toFixed(2)}</span>`+
  `<span class="row"><span class="k">Leg duration med</span> — up R3 ${lc(s.mk,s.rg,1,3).dur_med} / R5 ${lc(s.mk,s.rg,1,5).dur_med} · down R3 ${lc(s.mk,s.rg,-1,3).dur_med} / R5 ${lc(s.mk,s.rg,-1,5).dur_med} bars</span>`+
  `<span class="row">Leg panels (p3a/p3b/p4a) are horizon-independent; the excursion box (p4b) moves with H.</span>`:'no sample cell';}
function p5(){const s=sel();const m=(D.mix[String(s.h)]||{})[s.mk]||D.mix[String(s.h)]['Both'];
 const labels=['top 2','up-mid 1','chop 0','down-mid -1','bottom -2'];const vals=[m.zone_2,m.zone_1,m.zone_0,m['zone_-1'],m['zone_-2']];
 Plotly.react('p5a',[{x:labels,y:vals,type:'bar',name:'exact count',marker:{color:['#c0392b','#2e9e5b','#999','#e67e22','#7d3c98']}}],
  Object.assign({},LAY,{title:`Data mix — zones (H=${s.h} · ${s.mk})`,yaxis:{title:'rows'}}),CFG);
 Plotly.react('p5b',[{x:['prox≤5%','prox≤10%','prox≤20%'],y:[m['prox_le_0.05']/m.prox_finite,m['prox_le_0.1']/m.prox_finite,m['prox_le_0.2']/m.prox_finite],type:'bar',marker:{color:'#2d6cdf'}}],
  Object.assign({},LAY,{title:`Zone proximity bands · RVOL_hi / gap shares (H=${s.h} · ${s.mk})`,yaxis:{title:'share',tickformat:'.1%'}}),CFG);
 $('p5note').innerHTML=`<span class="row">Turning |zone|=2 ${(100*m.zone_turn/m.n).toFixed(1)}% · middle |zone|=1 ${(100*m.zone_mid/m.n).toFixed(1)}% · chop ${(100*m.zone_chop/m.n).toFixed(1)}% (exact n=${m.n.toLocaleString()}).</span>`+
  `<span class="row"><span class="k">Across H (${s.mk}) — turning share</span>: `+D.HZ.map(hh=>{const q=(D.mix[String(hh)]||{})[s.mk]||D.mix[String(hh)]['Both'];return `H${hh} ${(100*q.zone_turn/q.n).toFixed(1)}%`;}).join(' · ')+`</span>`+
  `<span class="row">zone is a causal property of bar t (not of the forward horizon), so the mix is near-invariant across H — only the tail rows truncate. Middle-leg share moves the same way.</span>`+
  `<span class="row">RVOL_hi ${(100*m.rvol_hi/m.n).toFixed(1)}% · gap_day ${(100*m.gap_day/m.n).toFixed(1)}%.</span>`+
  `<span class="row">zone×rvol_hi counts: `+Object.entries(m.zone_x_rvolhi).map(([k,v])=>`zone ${k}=${v.toLocaleString()}`).join(' · ')+`</span>`+
  `<span class="row">zone×gap counts: `+Object.entries(m.zone_x_gap).map(([k,v])=>`zone ${k}=${v.toLocaleString()}`).join(' · ')+`</span>`+
  `<span class="row">dur_peak boundary ${(100*m.dur_peak_boundary_share).toFixed(1)}% (med ${m.dur_peak_median} bars) · dur_bottom boundary ${(100*m.dur_bottom_boundary_share).toFixed(1)}% (med ${m.dur_bottom_median} bars).</span>`;}
function render(){p1();p2();p3();p4();p5();}
[H,SC,MK,RG,RV,GP,DIR].forEach(el=>el.addEventListener('change',render));
[XN,XX].forEach(el=>el.addEventListener('change',()=>p1()));
$('xreset').addEventListener('click',resetX);
render();
"""

CANDLE_JS=r"""
const E=__DATA__; const $=id=>document.getElementById(id); const ep=$('selEp'),hs=$('selH');
E.forEach((e,i)=>{const o=document.createElement('option');o.value=i;o.text=`${e.id} zone=${e.zone} gap=${e.gap_day} rvolhi=${e.rvol_hi}`;ep.appendChild(o);});
[5,13,21,34,89,233].forEach(h=>{const o=document.createElement('option');o.value=h;o.text='H='+h;hs.appendChild(o);});hs.value=21;
const LAY={margin:{t:50,r:20,b:40,l:70},paper_bgcolor:'rgba(0,0,0,0)',showlegend:true,legend:{orientation:'h',y:-0.08,font:{size:9}},
 xaxis:{type:'category',nticks:10},xaxis2:{type:'category',matches:'x',showticklabels:false},xaxis3:{type:'category',matches:'x',showticklabels:false},
 yaxis:{domain:[0.38,1],title:'price'},yaxis2:{domain:[0.2,0.35],title:'vol'},yaxis3:{domain:[0,0.17],title:'ATR'}};
function render(){const e=E[+ep.value],b=e.bars,dates=b.map(x=>x.date),hh=+hs.value,m=e.marks[String(hh)];
 const shapes=[];const zc={'2':'rgba(192,57,43,.18)','-2':'rgba(125,60,152,.18)','1':'rgba(46,158,91,.07)','-1':'rgba(230,126,34,.07)','0':'rgba(0,0,0,0)'};
 b.forEach((x,i)=>{const c=zc[String(x.zone)];if(c&&c!=='rgba(0,0,0,0)')shapes.push({type:'rect',xref:'x',yref:'paper',x0:dates[i],x1:dates[i],y0:0,y1:1,fillcolor:c,line:{width:3},layer:'below'});});
 const tr=[{x:dates,open:b.map(x=>x.o),high:b.map(x=>x.h),low:b.map(x=>x.l),close:b.map(x=>x.c),type:'candlestick',name:e.ticker+' OHLC',increasing:{line:{color:'#2e9e5b'}},decreasing:{line:{color:'#c0392b'}}},
  {x:dates,y:b.map(x=>x.v),type:'bar',name:'volume',xaxis:'x2',yaxis:'y2',marker:{color:'rgba(120,120,120,.5)'}},
  {x:dates,y:b.map(x=>x.atr),type:'scatter',mode:'lines',name:'ATR14',xaxis:'x3',yaxis:'y3',line:{color:'#2d6cdf'}}];
 const a=dates[120];
 if(m){tr.push({x:[a,dates[120+m.peak_rel]],y:[e.close_t,m.peak],mode:'lines+markers',name:`t→Peak_H${hh} ${m.peak_rel} bars`,line:{color:'#2e9e5b',dash:'dash'}});
  tr.push({x:[a,dates[120+m.bottom_rel]],y:[e.close_t,m.bottom],mode:'lines+markers',name:`t→Bottom_H${hh} ${m.bottom_rel} bars`,line:{color:'#c0392b',dash:'dash'}});}
 // MAE-before-peak floor from ctx H21: floor = close_t*(1+mae_atr*ATR/close approx) use mae_before_peak_atr
 const ctx=e.ctx; const mbp=ctx['mae_before_peak_atr_h21'];
 if(mbp!==undefined){const floor=e.close_t+mbp*e.atr_t; tr.push({x:[dates[0],dates[dates.length-1]],y:[floor,floor],mode:'lines',name:'MAE_before_Peak floor H21 (ATR)',line:{color:'#7d3c98',dash:'dot'}});}
 // high vol / gap markers
 const hv=b.map((x,i)=>x.rvol_hi?dates[i]:null), hvY=b.map((x,i)=>x.rvol_hi?x.h:null);
 const gp=b.map((x,i)=>x.gap_day?dates[i]:null), gpY=b.map((x,i)=>x.gap_day?x.h:null);
 tr.push({x:hv.filter(Boolean),y:hvY.filter(Boolean),mode:'markers',name:'rvol_hi bar',marker:{color:'#2d6cdf',symbol:'diamond',size:7}});
 tr.push({x:gp.filter(Boolean),y:gpY.filter(Boolean),mode:'markers',name:'gap_day bar',marker:{color:'#e67e22',symbol:'x',size:9}});
 // pivots R3/R5 location triangles, confirm circles offset +R in bar index
 const pv=(key,R,col)=>{const hi=b.filter(x=>x[key]===1),lo=b.filter(x=>x[key]===-1);
  tr.push({x:hi.map(x=>x.date),y:hi.map(x=>x.h),mode:'markers',name:`R${R} piv hi loc`,marker:{color:col,symbol:'triangle-down',size:9}});
  tr.push({x:lo.map(x=>x.date),y:lo.map(x=>x.l),mode:'markers',name:`R${R} piv lo loc`,marker:{color:col,symbol:'triangle-up',size:9}});
  const hc=b.filter((x,i)=>x[key]===1&&i+R<b.length),lc=b.filter((x,i)=>x[key]===-1&&i+R<b.length);
  tr.push({x:hc.map(x=>dates[b.indexOf(x)+R]),y:hc.map(x=>x.h),mode:'markers',name:`R${R} piv hi conf (+${R})`,marker:{color:col,symbol:'circle-open',size:8}});
  tr.push({x:lc.map(x=>dates[b.indexOf(x)+R]),y:lc.map(x=>x.l),mode:'markers',name:`R${R} piv lo conf (+${R})`,marker:{color:col,symbol:'circle-open',size:8}});};
 pv('p3',3,'#e67e22');pv('p5',5,'#16a085');
 const ttl=`${e.ticker} (${e.market}) · ${e.type} · anchor ${e.anchor}<br><sup style="font-size:9px">close_t=${e.close_t.toFixed(2)} ATRt=${e.atr_t.toFixed(2)} zone=${e.zone} prox=${e.prox.toFixed(3)} gap=${e.gap_day} rvol_hi=${e.rvol_hi} | ctx H21 mfe_atr=${ctx['mfe_atr_h21']?.toFixed(2)} mae_atr=${ctx['mae_atr_h21']?.toFixed(2)} ret=${ctx['ret_pct_h21']?.toFixed(4)} mbp_atr=${ctx['mae_before_peak_atr_h21']?.toFixed(2)} durP=${ctx['dur_peak_h21']} durB=${ctx['dur_bottom_h21']}</sup>`;
 Plotly.react('pc',tr,Object.assign({},LAY,{title:{text:ttl,font:{size:13}},shapes}),{responsive:true,displaylogo:false});}
[ep,hs].forEach(el=>el.addEventListener('change',render));render();
"""

def build_htmls(payload,eps):
    body="""<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 — target EDA rev-B (H 3..233, zone/RVOL/gap, swing legs)</h3>
<div class="ctl"><label>H <select id="selH"></select></label><label>Scale <select id="selSc"></select></label><label>Market <select id="selMk"></select></label><label>Regime <select id="selRg"></select></label><label>Volume <select id="selRv"></select></label><label>Gap <select id="selGp"></select></label><label>Legs <select id="selDir"></select></label><label>Hist X min <input id="xmin" type="number" step="any" placeholder="auto"></label><label>X max <input id="xmax" type="number" step="any" placeholder="auto"></label><button id="xreset">reset X</button></div></div>
<div class="wrap"><div class="grid">
<div class="card"><div id="p1" style="height:420px"></div><div class="note" id="p1note"></div></div>
<div class="card"><div id="p2" style="height:420px"></div></div>
<div class="card"><div id="p3a" style="height:380px"></div><div class="note" id="p3note"></div></div>
<div class="card"><div id="p3b" style="height:380px"></div></div>
<div class="card"><div id="p4a" style="height:380px"></div><div class="note" id="p4note"></div></div>
<div class="card"><div id="p4b" style="height:380px"></div></div>
<div class="card"><div id="p5a" style="height:380px"></div><div class="note" id="p5note"></div></div>
<div class="card"><div id="p5b" style="height:380px"></div></div></div>
<div class="note"><span class="row"><b>Source</b> · excursions_ext.parquet (43,627,630 rows) + swing_legs.parquet (1,139,879 rows).</span><span class="row">p1 / p4b histograms + quantiles: 400k random sample per H (seed 20261122).</span><span class="row">p2 scaling, p5 data-mix and all leg panels: exact full-data.</span><span class="row">Use Hist X min/max to zoom the histogram axis; drag-zoom works on any panel.</span></div></div>"""
    html=PAGE.format(title="Phase 1 target EDA rev-B",cdn=PLOTLY,body=body,js=TARGET_JS.replace("__DATA__",json.dumps(payload,separators=(",",":"))))
    open(f"{VIZ}/phase_1_target_eda.html","w").write(html)
    cbody="""<div class="topbar"><h3 style="margin:0 0 6px">Phase 1 — candlestick extrema rev-B (anchor, Peak/Bottom, zones, pivots)</h3>
<div class="ctl"><label>Episode <select id="selEp"></select></label><label>Overlay <select id="selH"></select></label></div></div>
<div class="wrap"><div class="card"><div id="pc" style="height:760px"></div></div>
<div class="note"><span class="row">Window 120 bars before / 260 after anchor.</span><span class="row">Shading · red = top zone · purple = bottom · green/orange tint = middle legs.</span><span class="row">Markers · diamond = rvol_hi · x = gap_day · triangle = pivot location · open circle = confirmation bar (+R).</span><span class="row">MAE-before-Peak floor (H=21) = store mae_before_peak_atr × ATR14_t.</span><span class="row">Drag-zoom on any panel.</span></div></div>"""
    html2=PAGE.format(title="Phase 1 candles extrema rev-B",cdn=PLOTLY,body=cbody,js=CANDLE_JS.replace("__DATA__",json.dumps(eps,separators=(",",":"))))
    open(f"{VIZ}/phase_1_candles_extrema.html","w").write(html2)
    for f in ["phase_1_target_eda.html","phase_1_candles_extrema.html"]:
        print(f,os.path.getsize(f"{VIZ}/{f}"),flush=True)

if __name__=="__main__":
    import sys
    if "--html-only" in sys.argv:   # reuse existing payloads (HTML/layout edits only)
        payload=json.load(open(f"{OUT}/target_payload.json")); eps=json.load(open(f"{OUT}/candle_payload.json"))
    else:
        payload=prep(); eps=build_candles()
    build_htmls(payload,eps)
    # verify vs CSV: horizon summary H21 medians approx sample? print exact scaling H21 Both/all
    print("VERIFY scaling H21 Both all mfe_atr",payload["scaling"].get("21|Both|all",{}).get("mfe_atr"))
    print("VERIFY mix H21",payload["mix"].get("21"))
    print("VERIFY legs",payload["legs"]["n"],payload["legs"]["by_dir"])
