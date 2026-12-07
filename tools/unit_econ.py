# Unit economics for a Rs 1,499 auto accessory, per 100 orders shipped
P = 1499.0            # price incl. 18% GST
gst_rate = 0.18
net = P / (1 + gst_rate)
supplier = 650.0      # supplier cost ex-GST (GST on purchase claimed back as input credit)
ship = 80.0           # forward freight per shipment (~1 kg chargeable)
rto_freight = 80.0    # return freight per RTO
cod_fee = 40.0        # COD collection fee per delivered COD order
pay_fee = 0.04        # Razorpay 2% + Shopify Basic 2% third-party fee on prepaid orders (GST on fees claimed back)
prepaid_rto = 0.03

def model(prepaid_share, cod_rto, label, verbose=False):
    n = 100.0
    pre = n * prepaid_share
    cod = n - pre
    pre_del = pre * (1 - prepaid_rto)
    cod_del = cod * (1 - cod_rto)
    delivered = pre_del + cod_del
    rto = n - delivered
    revenue_net = delivered * net
    gst = delivered * (P - net)
    sup = delivered * supplier
    fwd = n * ship
    back = rto * rto_freight
    codf = cod_del * cod_fee
    payf = pre * P * pay_fee
    contrib = revenue_net - sup - fwd - back - codf - payf
    per_del = contrib / delivered
    gmv_placed = n * P
    be_roas = gmv_placed / contrib
    out = dict(label=label, delivered=delivered, rto=rto, per_del=per_del, be_roas=be_roas,
               steps=dict(price=P, gst=-(P-net), supplier=-supplier, ship=-fwd/delivered, rto=-back/delivered,
                          cod=-codf/delivered, pay=-payf/delivered, contrib=per_del))
    # profit per delivered order at given ROAS on placed GMV
    for roas in (2, 3, 4, 5):
        ad = gmv_placed / roas
        out[f'profit_at_{roas}x'] = (contrib - ad) / delivered
    return out

for args in [(0.40, 0.25, 'Base: 40% prepaid, COD RTO 25%'),
             (0.40, 0.15, 'Confirm every COD order: COD RTO 15%'),
             (0.60, 0.15, 'Prepaid push + confirmation: 60% prepaid, COD RTO 15%')]:
    o = model(*args)
    print(o['label'])
    print(f"  delivered per 100 shipped: {o['delivered']:.1f}   RTO: {o['rto']:.1f}")
    print(f"  contribution before ads per delivered order: Rs {o['per_del']:.0f}")
    print(f"  break-even ROAS on placed GMV: {o['be_roas']:.2f}x")
    for r in (2,3,4,5):
        print(f"  profit per delivered order at {r}x ROAS: Rs {o[f'profit_at_{r}x']:.0f}")
    print('  waterfall steps:', {k: round(v,1) for k,v in o['steps'].items()})
    print()

# Low-ticket check: Rs 799 item, supplier Rs 350 ex-GST, same logistics
P2 = 799.0; net2 = P2/1.18; sup2 = 350.0
n=100; pre=40; cod=60; pre_del=pre*0.97; cod_del=cod*0.75; d=pre_del+cod_del; rto=n-d
c = d*net2 - d*sup2 - n*80 - rto*80 - cod_del*40 - pre*P2*0.04
print(f"Rs 799 item: left before ads per delivered order Rs {c/d:.0f}, break-even ROAS {n*P2/c:.2f}x")
# Shopify Grow vs Basic break-even on prepaid GMV per month
print(f"Grow pays off above prepaid GMV of Rs {(5599-1499)/0.01:,.0f} per month (yearly billing)")
print(f"Waterfall rows sum: {1499-228.7-650-95.5-15.5-21.5-28.6:.1f}")
