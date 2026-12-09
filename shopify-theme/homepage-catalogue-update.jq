# Applied to templates/index.json (after stripping the comment header) with:
#   jq -f homepage-catalogue-update.jq index.json
.sections.rl_hero.settings.text = "Body kits, lights, interior upgrades and performance parts for VW, Skoda, Maruti, Honda and more, checked for fit before they ship."
| .sections.rl_ride.blocks = {
  r1:{type:"ride",settings:{label:"Volkswagen",sub:"Polo, Virtus, Taigun, Jetta, Golf",link:"shopify://collections/volkswagen"}},
  r2:{type:"ride",settings:{label:"Skoda",sub:"Octavia, Slavia, Kushaq, Laura",link:"shopify://collections/skoda"}},
  r3:{type:"ride",settings:{label:"Maruti Suzuki",sub:"Swift, Ertiga, Jimny",link:"shopify://collections/maruti-suzuki"}},
  r4:{type:"ride",settings:{label:"Honda",sub:"Civic, Jazz, City",link:"shopify://collections/honda"}},
  r5:{type:"ride",settings:{label:"Hyundai",sub:"i20 N Line, Elantra, Venue",link:"shopify://collections/hyundai"}},
  r6:{type:"ride",settings:{label:"Toyota",sub:"Fortuner, Innova, Hycross",link:"shopify://collections/toyota"}},
  r7:{type:"ride",settings:{label:"BMW",sub:"3 Series and 5 Series",link:"shopify://collections/bmw"}},
  r8:{type:"ride",settings:{label:"Other cars",sub:"Mercedes-Benz, Audi, Mahindra, Land Rover",link:"shopify://collections/all"}}}
| .sections.rl_ride.block_order = ["r1","r2","r3","r4","r5","r6","r7","r8"]
| .sections.rl_build.settings.text = "Pick the job. Every part lists the cars it fits, and we check yours before it ships."
| .sections.rl_build.blocks.c6 = {type:"row",settings:{title:"Body kits",note:"Full kits, conversions, lips and skirts",link:"shopify://collections/body-kits"}}
| .sections.rl_build.blocks.c8 = {type:"row",settings:{title:"Lighting",note:"Headlights, tail lights and fog lamps",link:"shopify://collections/lighting"}}
| .sections.rl_build.blocks.c7 = {type:"row",settings:{title:"Spoilers",note:"Roof, boot-lip and extenders",link:"shopify://collections/spoilers"}}
| .sections.rl_build.blocks.c5 = {type:"row",settings:{title:"Interior upgrades",note:"DSG knobs, carbon wheels, paddle extenders",link:"shopify://collections/interior-upgrades"}}
| .sections.rl_build.blocks.c3 = {type:"row",settings:{title:"Brakes",note:"Brembo pads, discs and rotors",link:"shopify://collections/brakes"}}
| .sections.rl_build.blocks.c4 = {type:"row",settings:{title:"Air filters",note:"BMC performance and replacement filters",link:"shopify://collections/air-filters"}}
| .sections.rl_build.block_order = ["c6","c8","c7","c5","c3","c4","c1","c2","c9"]
| .sections.product_list_bodykits = (.sections.product_list_fa6P9H
    | .settings.collection = "body-kits"
    | .blocks["static-header"].blocks = {bk_title: (.blocks["static-header"].blocks.product_list_text_YFtzcL | .settings.text = "<h2>Body kits and conversions</h2>"), bk_button: .blocks["static-header"].blocks.product_list_button_MWeP9V}
    | .blocks["static-header"].block_order = ["bk_title","bk_button"]
    | .blocks["static-product-card"].blocks = {bk_gallery: .blocks["static-product-card"].blocks.product_card_gallery_677WP3, bk_ptitle: .blocks["static-product-card"].blocks.product_title_YXxMTj, bk_price: .blocks["static-product-card"].blocks.price_JQzVV4}
    | .blocks["static-product-card"].block_order = ["bk_gallery","bk_ptitle","bk_price"])
| .sections.product_list_fa6P9H.settings["padding-block-start"] = 24
| .order = ["rl_hero","rl_ride","rl_build","product_list_bodykits","product_list_fa6P9H","rl_fitted"]
# Also: sections/footer-group.json newsletter copy changed to
# "New parts for VW, Skoda, Maruti, Honda and more. No spam."

# Second pass (applied after the above):
#   .sections.rl_build.settings.heading = "What are you looking for?"
#   | .sections.rl_build.settings.text = "Pick a category. Every part lists the cars it fits, and we check yours before it ships."
#   | .sections.rl_build.settings.menu = "shop-by-category"      # Navigation menu: Exterior, Lighting, Interior, Performance
#   | .sections.rl_build.blocks = {c9: .sections.rl_build.blocks.c9} | .sections.rl_build.block_order = ["c9"]
#   | del(.sections.product_list_fa6P9H)                          # Fresh off the bench removed
#   | .order = ["rl_hero","rl_ride","rl_build","product_list_bodykits","rl_fitted"]
# sections/rl-build-rows.liquid now renders the menu as grouped photo tiles (3 per row, 2 on phones).
