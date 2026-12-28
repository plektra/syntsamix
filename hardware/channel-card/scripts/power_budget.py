# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Channel card supply budget and regulator dissipation (system validation 2026-10-06, finding 2).

Same method as hardware/master/scripts/power_budget.py: count the parts on the channel
sheets (scripts/build/bom.csv) and add their supply currents, typical and worst case
(every IC at datasheet maximum, every LED lit), per rail. Sources: NE5532 TI SLOS075K
(6 / 16 mA per package); TL072 TI SLOS080W (1.4 / 2.5 mA per amplifier); OPA2171 TI SBOS516H
(0.475 / 0.595 mA per amplifier); TL062 TI SLOS078N (0.2 / 0.25 mA per amplifier); SSI2144 Rev 3.0
(ICC 5.0 / 6.2 mA, IEE 5.2 / 6.4 mA); SSI2162 Rev 1.2 (Class AB 6 / 8 mA); LM13700 TI
SNOSBW2 (2.6 / 4 mA, both channels at IABC 500 uA) plus the Q current; LM339 TI SLCS006
(0.8 / 2.5 mA, as in the master script; V- on PGND, so +15 V only); uA78L05 TI SLVS010X (3.6 / 6 mA, stand-in for the
ST part). The AD8273 receiver became a TL072 (decision 143).
DG413 and CD4052B (TI SCHS047O: IDD 60 uA max) draw microamps and are left out; the CD4052B VEE
zener (R505 10k from -15 V, decision 183) is counted.
Also prints the decision 96 sizing figure.
Usage: python3 power_budget.py [raw rail, default 20]
"""
import sys
RAW=float(sys.argv[1]) if len(sys.argv)>1 else 20.0
V15,V5=15.1,5.0
RDROP=300.0   # R506 + R507 in front of the 78L05 (decision 193)
# part: (count, typ mA, max mA, rails) -- "pm" = both ±15 V, "p" = +15 V only
parts={
 "NE5532":(8,6.0,16.0,"pm"),
 "TL072 (incl. U1 receiver, decision 143; U601-U605 of the HPF, decision 217; U206 BALANCE, decision 227)":(11,2.8,5.0,"pm"),
 "TL062 (U401, U404)":(2,0.4,0.5,"pm"),
 "OPA2171 (U204, fader buffer and control summer; U207 BALANCE adders, decision 227)":(2,0.95,1.19,"pm"),
 "SSI2144 (ICC/IEE, worse rail)":(2,5.2,6.4,"pm"),
 "SSI2162 (U201; U611-U613 of the HPF, decision 217)":(4,6.0,8.0,"pm"),
 "LM13700 incl. Q current (both IABC at 482 uA, JP182 fitted, decision 200)":(1,3.6,5.0,"pm"),
 "LM339 (meter)":(2,0.8,2.5,"p"),
}
led_btn=(V15-2.0)/12.0                     # 9 button LEDs (HPF added, decision 217), 12k from +15 V
fixed_p={"LM317 divider 2k4":(6.25,6.25),"CUTOFF and offset pots, refs (+15 V)":(1.8,1.8),
         "BALANCE divider; max: U206 drive at full turn (decision 227, balance.py)":(0.43,3.6)}
fixed_m={"LM337 divider 2k4":(6.25,6.25),"fader and pots (-15 V)":(1.5,1.5),"BALANCE divider; max: U206 sink at full turn (decision 227)":(0.43,1.0),"VEE zener, R505 10k (BZT52C6V2, 5.89 V min)":((V15-6.2)/10.0,(V15-5.89)/10.0)}
btn=(4.5*led_btn,9*led_btn)              # typical: about half the buttons lit
# HPF cutoff divider R661 + R662 (4k22) on FCV: U107 sources or sinks it, so it loads either rail
fcv=(0.5,2.6)
# +5 V from the 78L05, taken from +15 V: 8 meter LEDs, 1k5 from +5 V (about 2 mA each)
led5=(8.0,16.0)                            # typical: about half the meter lit
iq78=(3.6,6.0)
# signal current into the master's virtual earths: 11 bus lines at 22k, a few mA average
sig=(2.0,6.0)
# direct output into a recorder (decision 241): two sides into 10k, half-wave average per rail, +4 dBu typical, about +20 dBu max
dout=(0.1,0.7)
def total(i):
    p=sum(n*(t,m)[i] for n,t,m,r in parts.values())
    mneg=sum(n*(t,m)[i] for n,t,m,r in parts.values() if r=="pm")
    p+=sum(v[i] for v in fixed_p.values())+btn[i]; mneg+=sum(v[i] for v in fixed_m.values())
    i5=led5[i]+iq78[i]; p+=i5
    p+=sig[i]+fcv[i]+dout[i]; mneg+=sig[i]+fcv[i]+dout[i]
    return p,mneg,i5
def p78(i):
    vin=V15-RDROP*(led5[i]+iq78[i])/1000   # V at the 78L05 input
    return (vin-V5)*led5[i]/1000+vin*iq78[i]/1000, vin, RDROP/2*((led5[i]+iq78[i])/1000)**2
for i,k in enumerate(("typ","max")):
    p,m,i5=total(i)
    print(f"{k}: +15 V {p:.0f} mA, -15 V {m:.0f} mA, +5 V {i5:.0f} mA | "
          f"LM317 {(RAW-V15)*p/1000:.2f} W, LM337 {(RAW-V15)*m/1000:.2f} W, "
          f"78L05 {p78(i)[0]:.3f} W at {p78(i)[1]:.1f} V in, R506/R507 {p78(i)[2]*1000:.0f} mW each (raw {RAW:g} V)")
# Sizing for shared supply parts (decision 96): IC quiescent current at typical x 1.5,
# use-dependent loads (LEDs, signal) at their maximum. Read by tools/system_power_budget.py.
K=1.5
ic_p=sum(n*t for n,t,m,r in parts.values()); ic_m=sum(n*t for n,t,m,r in parts.values() if r=="pm")
sp=K*(ic_p+iq78[0])+sum(v[1] for v in fixed_p.values())+btn[1]+led5[1]+sig[1]+fcv[1]+dout[1]
sm=K*ic_m+sum(v[1] for v in fixed_m.values())+sig[1]+fcv[1]+dout[1]
print(f"sizing: +15 V {sp:.0f} mA, -15 V {sm:.0f} mA")
