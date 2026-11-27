# SHIEROUU — Static fashion website

A responsive multi-page website built with HTML5, CSS3, and lightweight browser JavaScript. There is no database or custom backend included.

## Pages
- `index.html` — homepage and newsletter signup
- `shop.html` — product catalogue with live client-side search and category filter
- `product.html` — product detail template
- `about.html` — brand story
- `contact.html` — contact form
- `faq.html` — frequently asked questions
- `404.html` — custom not-found page

## Run locally
Open `index.html`, or run a local server from this folder:

```bash
python -m http.server 8000
```

Then visit `http://localhost:8000`.

## Configure contact and newsletter delivery
The contact and newsletter forms use **Formspree** as an external form processor. They do not pretend to submit while unconfigured, and they show success only after Formspree responds with a successful HTTP status.

1. Create two forms in your Formspree account: one for Contact and one for Newsletter.
2. Configure each form's email destination, spam protection, and any required confirmation/consent settings in Formspree.
3. Copy the public form endpoint for each form (format: `https://formspree.io/f/xxxxxxxx`).
4. Open `site-config.js` and set:

```js
window.SHIEROUU_CONFIG = {
  contactEndpoint: "https://formspree.io/f/YOUR_CONTACT_FORM_ID",
  newsletterEndpoint: "https://formspree.io/f/YOUR_NEWSLETTER_FORM_ID"
};
```

The endpoint identifiers are public routing identifiers, not secret credentials. Do not put private API keys, SMTP passwords, or database credentials in frontend files. Formspree performs server-side request handling/validation; configure allowed domains and spam controls in its dashboard. If you require full ownership of submissions, custom validation, or a self-hosted workflow, replace the Formspree integration with a server endpoint (for example, a Vercel/Netlify function) that validates fields server-side, rate-limits requests, and sends mail through a server-side provider.

## What works now
- Search filters the product cards present on `shop.html` by their searchable text.
- Category dropdown filters those same local cards.
- Contact form performs browser validation and sends through Formspree once configured.
- Newsletter signup performs browser validation and sends through Formspree once configured.
- Forms display loading, success, and error states; they never show success when the endpoint is missing or the request fails.
- A hidden honeypot field provides basic bot friction; it is not a substitute for provider spam protection or rate limiting.

## Limitations / demo content
- The catalogue currently contains four placeholder product cards. Search is not connected to a live inventory or database; replace the placeholder card content and `data-search` / `data-category` attributes when adding products.
- There is no booking flow because SHIEROUU is a clothing storefront and the brief does not define an appointment-based service. Product ordering/availability is still handled by contacting the seller; a real cart, checkout, stock, or order management needs a commerce backend/platform.
- Product details, prices, imagery, contact details, and policies remain placeholders until supplied by the owner.
- No API secret or backend credential is stored in this project.

## Deployment
Upload the folder to a static host. Keep `site.js`, `site-config.js`, and `styles.css` alongside the HTML files. Ensure the host serves `404.html` for missing routes. For Apache hosting, add `ErrorDocument 404 /404.html` to `.htaccess` if required.

## Responsive and accessibility update

The shared stylesheet now includes a responsive pass for phone (including narrow 320–360px layouts), tablet, and desktop widths. The navigation switches to a native, keyboard-operable `<details>` menu before the desktop links become crowded. Interactive controls have larger touch areas, visible keyboard focus, and form controls use a 16px minimum font size to avoid mobile browser auto-zoom. Layout grids collapse cleanly, cards and form fields are constrained to their containers, and reduced-motion preferences disable nonessential transitions and smooth scrolling.

### Manual responsive QA

A local Chromium layout check was run against the homepage at 360px, 390px, 768px, 1024px, and 1440px viewport widths. The document's scroll width matched the viewport at each tested width (no horizontal page overflow). The homepage was also visually inspected at 390px. External Unsplash photography and Google Fonts may not load in an offline/local preview, so confirm the final image focal points and font rendering after deployment.

Before launch, manually check every page at 320px, 375px, 768px, 1024px, and 1440px; open and close the mobile menu using touch, Enter, and Space; tab through all links and forms; verify focus outlines; submit forms with empty and invalid values; and test browser zoom at 200% and 400%. Confirm real product imagery, especially faces and garment details, are not cropped awkwardly. This is a static storefront: ordering, cart, stock, and booking flows are not implemented.


## Technical SEO and performance setup

- Page-specific title tags and meta descriptions are set for the home, shop, product template, about, contact, and FAQ pages. The 404 page is marked `noindex,follow`.
- Open Graph and Twitter summary-large-image metadata is included. The hero editorial image is used as the temporary share image; replace it with an approved SHIEROUU campaign image before launch.
- The production domain is **PENDING** because no domain was provided. Canonical tags and `og:url` have intentionally not been fabricated. Once the final HTTPS domain is known, add a self-referencing canonical URL and matching `og:url` to every indexable page.
- `sitemap.xml` is intentionally an empty valid sitemap placeholder; add the absolute HTTPS URLs for `index.html`, `shop.html`, `product.html`, `about.html`, `contact.html`, and `faq.html` after confirming the production domain. Do not include `404.html`.
- `robots.txt` currently allows crawling and omits a Sitemap directive until the domain is confirmed. Then add `Sitemap: https://YOUR-DOMAIN/sitemap.xml`.
- Structured data is limited to an Organization entity on the home page and FAQPage data matching the visible FAQ copy. No Product, Offer, AggregateRating, LocalBusiness, or address schema is added because real product prices, inventory, reviews, and business location have not been supplied.
- The hero image is preloaded, has explicit width/height, uses `fetchpriority=high`, and is not lazy-loaded. Decorative/category/product images remain CSS backgrounds; replace the sample Unsplash images with optimized WebP/AVIF files when real product photography is available.
- Local scripts are deferred and only loaded on pages that need interactive forms/search.

### Before launch
1. Confirm the production domain (for example, `https://yourdomain.com`) and add canonical URLs plus `og:url` values to each indexable page.
2. Populate `sitemap.xml` with absolute production URLs and add its URL to `robots.txt`. Submit the sitemap in Google Search Console and Bing Webmaster Tools.
3. Replace placeholder product text, sample images, contact details, and policy copy. Use factual alt text for each final product image.
4. Generate appropriately sized WebP/AVIF product and campaign images, include intrinsic width/height, and lazy-load below-the-fold `<img>` elements when they are converted from CSS backgrounds.
5. Run Lighthouse/PageSpeed Insights against the deployed production site on mobile and desktop; this local static project has not been measured for Core Web Vitals or real-world network performance.

## Pre-launch QA audit

Run the dependency-free static audit from this folder:

```bash
python qa_check.py
node --check site.js
```

The audit checks all seven HTML routes, page titles/descriptions, one H1 per page, unique IDs, local navigation and fragment targets, form-control labels, image alt attributes, local CSS/JS references, sitemap XML, homepage Organization JSON-LD, FAQPage JSON-LD, and common accidental credential patterns. It exits non-zero for failed checks. It also reports launch warnings for deliberately unfinished product/contact content and unconfigured Formspree endpoints. This static script does not replace browser interaction, accessibility, external URL, or production network testing.
