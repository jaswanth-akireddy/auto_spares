"""Expand the compact product pages (p1-p4) into products.json and a Shopify-import products.csv."""
import csv, json, os, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

SNIPPETS = {
    "{DSG}": "<ul>\n<li>Fits: VW Polo, Vento, Ameo and Jetta automatics</li>\n<li>Supplied: knob only</li>\n</ul><p>Price is per piece.</p>",
    "{VT}": "<ul>\n<li>Fits: VW Virtus and Taigun automatics</li>\n<li>Supplied: knob only</li>\n</ul><p>Price is per piece.</p>",
    "{N1}": "<p>Check the fit before you order: send your car's model, year and engine on WhatsApp and we will confirm.</p>",
    "{AIRBAG}": "<p>Price is per piece. Have airbag covers fitted by a qualified technician: a badly fitted cover can affect how the airbag deploys.</p>",
    "{DP}": "<p>Turbo downpipe in T304 stainless steel, TIG welded, with a high-flow catalytic converter. Choose the converter below.</p><p>Fitting by a professional workshop is recommended.</p>",
}


def expand(s):
    for k, v in SNIPPETS.items():
        s = s.replace(k, v)
    assert "{" not in s or "}" not in s, s
    return s


products = []
for n in (1, 2, 3, 4):
    for row in runpy.run_path(os.path.join(HERE, f"p{n}.py"))["P"]:
        pid, handle, title, ptype, vendor, tags, desc, variants = row[:8]
        options = row[8] if len(row) > 8 else [("Title", ["Default Title"])]
        status = row[9] if len(row) > 9 else "ACTIVE"
        vs = []
        for v in variants:
            vid, sku, price = v[:3]
            compare = v[3] if len(v) > 3 else None
            vals = v[4] if len(v) > 4 else ["Default Title"]
            vs.append({"id": vid, "sku": sku, "price": price, "compare_at_price": compare, "options": vals})
        products.append({
            "id": pid, "handle": handle, "title": title, "status": status,
            "product_type": ptype, "vendor": vendor, "tags": tags,
            "description_html": expand(desc),
            "options": [{"name": o[0], "values": o[1]} for o in options],
            "variants": vs,
        })

handles = [p["handle"] for p in products]
assert len(handles) == len(set(handles)), "duplicate handles"
with open(os.path.join(OUT, "products.json"), "w") as f:
    json.dump(products, f, indent=1, ensure_ascii=False)

cols = ["Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published",
        "Option1 Name", "Option1 Value", "Variant SKU", "Variant Price",
        "Variant Compare At Price", "Variant Inventory Policy", "Variant Requires Shipping",
        "Variant Taxable", "Image Src", "Image Position", "Status"]
with open(os.path.join(OUT, "products.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for p in products:
        for i, v in enumerate(p["variants"]):
            first = i == 0
            w.writerow([
                p["handle"],
                p["title"] if first else "",
                p["description_html"] if first else "",
                p["vendor"] if first else "",
                p["product_type"] if first else "",
                ", ".join(p["tags"]) if first else "",
                "TRUE" if first else "",
                p["options"][0]["name"] if first else "",
                v["options"][0],
                v["sku"] or "",
                v["price"],
                v["compare_at_price"] or "",
                "deny", "TRUE", "TRUE", "", "",
                p["status"].lower() if first else "",
            ])

print(len(products), "products,", sum(len(p["variants"]) for p in products), "variants")
