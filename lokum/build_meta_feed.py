"""Builds the Meta (Facebook/Instagram) product feed for lokumhome.com.ua from the Tilda store.

Every product goes in with its Tilda uid as id; every variant (Tilda edition) goes in with its own uid,
grouped under the product by item_group_id. These are the same ids the site sends to the Meta Pixel.
Usage: python3 build_meta_feed.py [output.csv]
"""
import csv, json, re, html, sys, urllib.request
API = 'https://store.tildaapi.one/api/getproductslist/?storepartuid=785613779224&recid=6556016003&getparts=true&size=500'
out = sys.argv[1] if len(sys.argv) > 1 else 'meta-feed.csv'
req = urllib.request.Request(API, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://lokumhome.com.ua/'})
d = json.load(urllib.request.urlopen(req, timeout=60))
parts = {str(p['uid']): p['title'] for p in d.get('parts', [])} if isinstance(d.get('parts'), list) else {}
def num(s):
    s = re.sub(r'[^\d.,]', '', str(s or '')).replace(',', '.')
    try: return float(s) if s else 0.0
    except: return 0.0
def clean(t):
    t = html.unescape(re.sub(r'<br\s*/?>', ' ', str(t or ''), flags=re.I))
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
def avail(q): return 'out of stock' if str(q).strip() == '0' else 'in stock'
items = []
for p in d['products']:
    puid = str(p['uid'])
    eds = p.get('editions') or []
    gal = json.loads(p['gallery']) if isinstance(p.get('gallery'), str) and p['gallery'] else (p.get('gallery') or [])
    imgs = [g['img'] for g in gal if g.get('img')]
    if not imgs: continue
    desc = clean(p.get('descr')) or clean(p.get('text')) or p['title']
    brand = (p.get('brand') or '').strip() or 'LOKUM HOME'
    pu = json.loads(p['partuids']) if isinstance(p.get('partuids'), str) and p['partuids'] else []
    ptype = ' > '.join(parts[str(x)] for x in pu if str(x) in parts)[:750] or None
    chars = {c.get('title'): c.get('value') for c in (p.get('characteristics') or []) if isinstance(c, dict)}
    def item(id_, price, priceold, q, img, sku, opts, title_suffix=''):
        it = {'id': id_, 'title': (p['title'] + title_suffix)[:200], 'description': desc[:9999],
              'availability': avail(q), 'condition': 'new', 'link': p['url'],
              'image_link': img, 'brand': brand, 'visibility': 'published'}
        pr, po = num(price), num(priceold)
        if po > pr > 0: it['price'] = f'{po:.2f} UAH'; it['sale_price'] = f'{pr:.2f} UAH'
        else: it['price'] = f'{pr:.2f} UAH'
        if len(imgs) > 1: it['additional_image_link'] = imgs[1:10]
        if ptype: it['product_type'] = ptype
        if sku: it['custom_label_0'] = sku[:100]
        if len(eds) > 1: it['item_group_id'] = 'grp-' + puid
        sz = opts.get('Розмір') or opts.get('Розміри'); col = opts.get('Колір') or chars.get('Колір')
        if sz: it['size'] = str(sz)[:200]
        if col: it['color'] = str(col)[:200]
        return it
    prices = [num(e.get('price')) for e in eds if num(e.get('price')) > 0]
    base_price = min(prices) if (prices and len(eds) > 1) else p.get('price')
    anyin = any(str(e.get('quantity')).strip() != '0' for e in eds) if eds else True
    items.append(item(puid, base_price, p.get('priceold'), '' if anyin else '0', imgs[0], p.get('sku'), {}))
    for e in eds:
        euid = str(e['uid'])
        if euid == puid: continue
        opts = {k: v for k, v in e.items() if k not in ('uid','externalid','sku','price','priceold','quantity','img')}
        suffix = ' — ' + ', '.join(str(v) for v in opts.values()) if opts else ''
        items.append(item(euid, e.get('price') or p.get('price'), e.get('priceold') or p.get('priceold'),
                          e.get('quantity'), e.get('img') or imgs[0], e.get('sku'), opts, suffix))
ids = [i['id'] for i in items]
assert len(ids) == len(set(ids)), 'duplicate ids'
assert len(items) > 50, 'too few products, refusing to overwrite the feed'
cols = ['id', 'title', 'description', 'availability', 'condition', 'price', 'sale_price', 'link', 'image_link',
        'additional_image_link', 'brand', 'item_group_id', 'size', 'color', 'product_type', 'custom_label_0', 'visibility']
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for i in items:
        i = dict(i)
        if 'additional_image_link' in i: i['additional_image_link'] = ','.join(i['additional_image_link'])
        w.writerow(i)
print('items', len(items), 'groups', len({i.get('item_group_id') for i in items if i.get('item_group_id')}))
