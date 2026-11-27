# SHIEROUU — Beginner Deployment Guide (Netlify)

This project is a static HTML/CSS/JavaScript site. It has no app build step, server-side API, PHP runtime, or database. The guide deploys the existing site; it does not add checkout, payment processing, stock management, or a customer account system.

## 1. Before publishing

- Use the latest `shierouu-qa-final` project folder.
- Replace sample product names, photos, descriptions, prices, sizes, colors, and product details with accurate store information.
- Replace the sample contact information and add official social links only after confirming them.
- Create two Formspree forms (Contact and Newsletter), set their notification destination and spam protection, and copy each public endpoint.
- Keep the original ZIP and a separate backup copy of the folder.

## 2. Configure Formspree

Open `site-config.js` and replace the empty values with the public endpoints shown in your Formspree dashboard:

```js
window.SHIEROUU_CONFIG = {
  contactEndpoint: "https://formspree.io/f/YOUR_CONTACT_FORM_ID",
  newsletterEndpoint: "https://formspree.io/f/YOUR_NEWSLETTER_FORM_ID"
};
```

These endpoint IDs route submissions and are intended to appear in browser code. Never put a private API key, email password, SMTP password, or other secret in `site-config.js`, HTML, JavaScript, or Git. No hosting environment variables are needed for the current static site. If a future integration requires a private secret, it must run on a server-side function/service, not in browser JavaScript.

## 3. Set the production domain and SEO URLs

After deciding the final domain and connecting it to Netlify, run this command from the website folder:

```bash
python3 prepare_domain.py https://your-real-domain.com
```

On Windows, `python prepare_domain.py https://your-real-domain.com` may be used. The script updates canonical and Open Graph URLs on the six indexable pages, fills `sitemap.xml`, and adds the sitemap location to `robots.txt`. It intentionally does not add the 404 page to the sitemap. Review the changes and run `python3 qa_check.py` afterward. Do not use the example domain; use the actual domain you own.

## 4. Create a Netlify site

### Recommended: connect Git for repeatable updates

1. Put the website folder in a Git repository. Keep a backup outside the repository.
2. Sign in at https://app.netlify.com/.
3. Choose **Add new project** / **Import an existing project** and connect your Git provider.
4. Select the repository and production branch (commonly `main`).
5. Set the publish directory to `.` (the project root). Leave the build command empty because this site has no build step.
6. Deploy. Netlify will provide a temporary `*.netlify.app` address.
7. Open that address and complete the live-site tests below before connecting the public domain.

### Alternative: manual upload

1. Unzip the project on your computer.
2. Sign in to Netlify and open its manual deploy / drag-and-drop publisher.
3. Drag the **contents of the `shierouu-homepage` folder** (the folder containing `index.html`, `styles.css`, and `site.js`) into the deploy area. Do not upload only the ZIP file.
4. Wait for Netlify to finish and open the generated `*.netlify.app` URL.
5. For each future manual update, upload the updated site folder again from the site's Deploys page.

Git deployment is preferable for ongoing updates because changes can be reviewed and tracked. Manual upload is simpler for a one-time launch.

## 5. Connect your custom domain

1. In Netlify, open the site and go to **Domain management** / **Production domains**.
2. Choose **Add a domain** and enter the domain you own (for example, `yourdomain.com`).
3. Follow the exact DNS instructions Netlify displays for that site. DNS records can differ by setup; do not copy random A-record or nameserver values from another website.
4. At your domain registrar/DNS provider, add or update the records exactly as shown by Netlify. If using external DNS, configure both the root/apex domain and `www` host as instructed, then choose the primary domain in Netlify.
5. Wait for DNS propagation. Netlify's domain panel should show that the domain is verified and assigned to the site.

You must own/control the domain and have access to its DNS settings. Do not change nameservers unless you understand which existing email and other DNS records would be affected; preserve required MX and TXT records.

## 6. HTTPS

After the domain points correctly to Netlify, use the site's Domain management / HTTPS area to provision the managed TLS certificate. Wait until the certificate is issued and the HTTPS check succeeds. Then enable the option to force HTTPS if Netlify offers it. Test both `https://yourdomain.com` and `https://www.yourdomain.com` and confirm the non-primary version redirects to the chosen primary domain. Do not announce the site as securely live until the certificate works in a browser without warnings.

## 7. Live-site acceptance tests

Test the Netlify preview first, then repeat on the final custom domain:

- Open Home, Shop, Product Details, About, Contact, FAQs, and a deliberately invalid URL (custom 404).
- Check desktop and mobile layouts, including the mobile navigation and 320–390px widths.
- Test product search and category filters.
- Submit the contact form with empty, invalid, and valid test data. Confirm the valid test arrives at the configured Formspree destination.
- Submit a newsletter test and confirm it arrives in the intended destination/list.
- Test form error states with a temporarily invalid endpoint, then restore the correct endpoint.
- Check images, fonts, browser console, page refresh, and direct navigation to each HTML page.
- Confirm canonical URLs, `og:url`, sitemap.xml, and robots.txt use the real HTTPS domain.
- Confirm HTTPS has no browser warning and both domain variants resolve correctly.
- Run the local checks: `python3 qa_check.py` and `node --check site.js`.

The static QA script is not a substitute for real browser tests or real form delivery tests.

## 8. Update website content

1. Keep an untouched backup of the currently published version.
2. Edit the relevant HTML page for text, links, product information, and image references. Update `styles.css` for visual changes and `site.js` only for behavior.
3. Keep `site-config.js` in the project root and do not add secrets to it.
4. Run `python3 qa_check.py` and `node --check site.js` locally.
5. With Git, commit the change to a feature branch, review the Deploy Preview, and merge to the production branch only after approval. With manual deploys, upload the tested folder to the existing site's Deploys page.
6. After publishing, test the changed page and forms again.

## 9. Restore a previous version

In Netlify, open **Deploys**, find the last known-good successful production deploy, open its details, and choose **Publish deploy**. This republishes that exact previous version. If Git auto-publishing is enabled, a later push to the production branch may publish newer code again, so pause/disable auto-publishing or revert the faulty Git commit before making another production push. Keep local ZIP backups too.

## 10. What this deployment does not provide

This is a static storefront/catalogue, not a complete e-commerce platform. There is no cart checkout, payment gateway, order database, stock synchronization, booking system, or admin content manager. Those features require a separate commerce platform or a secure backend. The current product cards and product detail page contain sample/placeholder information and must be replaced before presenting the catalogue as real inventory.

## Launch status

The project can be hosted as a static site, but it is **not yet production-ready for a public business launch** until the owner supplies the real domain, Formspree endpoints, final product content/photos/prices, official contact/social information, and verifies the live site and real form delivery. A Netlify preview URL is not the same as a custom-domain launch.
