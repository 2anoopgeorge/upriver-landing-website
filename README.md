# Upriver Landing — website

The website for Upriver Landing, a farm-to-table restaurant in historic Patten House, 9254 Nowell Street, Chilliwack, BC.

It combines the design of the 2026 redesign with the content and page addresses of the current upriverlanding.com, so the site keeps the Google rankings each page has already earned.

## What's in it

| Page | Address (same as today) |
| --- | --- |
| Home | `/` (and `/index`) |
| Menu (lunch, dinner, brunch, bar) | `/menus` (old links like `/menus?cat=14` still open the right menu) |
| Reservations | `/reservations` |
| Group events (with enquiry form) | `/group-events` |
| Gift cards | `/gift-cards` |
| Our story | `/about` |
| Our sources (farms) | `/vendors` |
| Gallery | `/gallery` |
| Order online | `/order-online` |
| Careers | `/careers` |
| Contact, hours, FAQ | `/contact` |

Built in: page titles and descriptions for search, canonical tags, Restaurant and FAQ structured data, `sitemap.xml`, `robots.txt`, social sharing previews, a tap-to-call / book / directions bar on phones, and click tracking ready for Google Analytics 4.

## Everyday edits

All text the restaurant changes often lives in two files:

- `src/data/menu.json`: every dish, price, tag (GF, V, VG) and section note.
- `src/data/site.json`: hours, the announcement bar, special opening days, phone, emails, booking and gift card links, social links, job openings and the Google Analytics ID.

After editing, rebuild the pages:

```
python3 src/build.py
```

Then commit and push. The finished `.html` files in the root are what visitors see; don't edit them directly, because the next build overwrites them.

Photos are in `assets/images/`. To swap a photo, replace the file and keep the same name, or update the name in `src/build.py`.

## Hosting

Any static host works. Two easy options:

- **Netlify** (recommended): connect this repo, no build command, publish directory `/`. The group enquiry form then saves submissions in Netlify Forms automatically, and `_redirects` handles old `menu.php` links.
- **GitHub Pages**: Settings → Pages → deploy from `main`, root folder. The enquiry form falls back to opening a pre-filled email to operations@.

Preview copies on `github.io` or `netlify.app` hide themselves from Google automatically; only `upriverlanding.com` is indexed.

## Launch checklist

1. Set the Google Analytics 4 measurement ID in `site.json` (`ga4_id`), rebuild, and mark these events as key events in GA4: `reservation_click`, `phone_click`, `email_click`, `directions_click`, `gift_card_click`, `group_event_inquiry`, `order_ubereats`, `order_doordash`.
2. Point `upriverlanding.com` at the new host. Redirect `www.upriverlanding.com` to `upriverlanding.com` with a 301 and make sure HTTPS is on.
3. In Google Search Console, submit `https://upriverlanding.com/sitemap.xml` and inspect the home, menu, reservations and group events pages.
4. Test the structured data with Google's Rich Results Test.
5. Watch Search Console's Pages and Performance reports weekly for the first month.

## Details to confirm with management

- Parking wording (the current site says parking at the restaurant; the redesign said street parking and a parkade).
- Gift card bonus tiers ($1,000+ tier) against the maximum card amount in Toast.
- Zero Proof drinks: "Guinness" and "Corona" are listed there; confirm they are the non-alcoholic versions and rename them.
- Creamy Black Kale is marked V (vegetarian), not VG, because it contains Parmesan and cream.
- Careers: openings and pay are copied from the current site; update or remove them in `site.json` as roles are filled.
