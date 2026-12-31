# Remaining big stores and shopping centres of Bratislava

Built on 31 December 2026. `tools/blender/bratislava/more_shops.py` draws the big stores,
supermarkets and shopping centres that were still on the generic or older model code after
`shops.py`, `groceries.py` and `east.py`/`centres.py`. **51 plots**, all keyed `#<plot id>` in
`models.ts` with files `ba_<plot>.glb`.

## What is covered

- **Malls and department stores**: OC Styla (`1058016`) and Styla park (`1058018`), Shopping
  park Soravia (`1057727`), K1 Shopping (`1063802`), Galéria Cubicon (`1053916`), OC Glavica
  (`1060592`), Obchodný dom Ružinov (`1033911`), OC Budúcnosť (`1034063`), OC Helios (`1031222`),
  Prima park (`1033916`), OC Kramáre (`1016522`), Prior (`1011031`), My Bratislava (`1012613`),
  OD Dunaj (`1010884`), U Maxa (`1042230`) and Billa high-rise (`1013489`).
- **DIY, furniture, electronics and building supply**: OBI Lamač (`1063235`), Hornbach Bory
  (`1062285`), ASKO (`1058116`), Merkury Market Bory and Ružinov (`1062444`, `1057628`),
  Merkury Design (`1057709`), Leier (`1072840`), Alza (`1007905`), Hanák Centrum (`1031426`),
  Kusyn (`1057887`), Inštalatércentrum Ptáček (`1062458`), Shopando (`1057565`), Lakšmi
  (`1057550`), MMTel (`1005302`), Sport Mall Bory (`1063228`) and Light Park (`1056498`).
- **Supermarkets**: five more Lidls (`1062729`, `1059851`, `1063660`, `1063257`, `1069755`),
  four Billas/Billa Plus (`1063792`, `1021074`, `1065572`, `1013489`), nine Tesco
  Expres/Supermarket/Hypermarket plots (`1008090`, `1008151`, `1064680`, `1050758`, `1013223`,
  `1015428`, `1028822`, `1048503`, `1058100`), a Terno (`1010343`) and the Lamač Kaufland
  (`1062276`).

The models reuse the `shed()` big-box builder (panelled walls, coloured fascia, glazed shop
bays, flat roof with air units), the `mall()` windowed department-store builder and the
supermarket chain looks from `groceries.py`. Brand names are plain Blender lettering on
coloured fascias, never logos. Triangle counts are 100–2,450.

## Sources and guesses

- Outlines, heights and names: Overture Maps December 2026 and `public/data/bratislava/tiles`;
  store names cross-checked against Overture place categories (`supermarket`, `shopping_mall`,
  `department_store`, `hardware_home_and_garden_store`, `electronics_store`, etc).
- **Guesses:** fascia colours, lettering sizes, which side carries the sign, entrance and
  window rhythm, roof plant, and the real chain at unnamed blocks. The exact tenant mix inside
  malls and retail parks, upper-floor uses and the facade colours of older buildings are not
  surveyed. Sign bands follow typical brand colours; every model puts its name on the longest
  wall.
- Plots already modelled by `shops.py`, `groceries.py`, `east.py`/`centres.py`, or drawn as
  landmarks are not repeated here. Some large offices/shops (`Digital Park`, `Sky Park`,
  `River Park`, `EINPARK`, `Tatracentrum`, `Lakeside Park`, `Aupark` parts, car dealers,
  warehouses, factories, and small convenience units under about 900 m²) are not big stores or
  are covered elsewhere and stay on their own code.
