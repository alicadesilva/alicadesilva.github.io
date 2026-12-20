# Handoff: portfolio site off Wix

## Where it stands (2026-12-13)

- The whole Wix site is rebuilt here: the home page, the blog, its 3 category pages and all 8
  posts. Text is copied word for word from Wix.
- Checked against Wix side by side at desktop width. The phone layout is new, because Wix's own
  phone version cuts text off.
- 32 click-through checks pass: poem tabs, photo viewer, phone menu, jump links, blog links,
  share links, the video, every internal link and picture.
- Not online yet. Nothing is committed to git yet.

## Decided

- Hand-built site, not WordPress or Wix (Alica, 2026-12-13).
- Hosting: GitHub Pages recommended, because updating is simplest. Its free plan needs the code
  to be public. Cloudflare Pages is the choice if the code should be private. Either way it must
  be a personal account, not a work one.

## Differences from Wix, on purpose

- Post view and like counts are gone (they lived in Wix's database).
- Blog tags show as plain labels, not links.
- The picture on "3 Tips for Dealing with Back-to-School Syndrome" came from Wix's own stock
  library, which can only be used on Wix sites, so it shows a plain pink-square design instead.

## Next steps

1. Alica picks GitHub or Cloudflare and makes a personal account (their sign-in, not Claude's).
2. Claude pushes the site there after Alica's yes, and Alica turns on Pages.
3. Once the final address is known, add it to each page's head tags (`canonical`, `og:image`),
   which need the full address. If the site lives in a subfolder (like
   `username.github.io/simplysilva/`), `404.html` needs its links changed from `/` to the
   subfolder.
4. Optional: buy a domain (simplysilva.com was free at Cloudflare on 2026-12-13, US$11.17 a year)
   and point it at the site.
5. Optional: pick a new picture for the 3 Tips post.

## How the pages were made

A one-off script read the Wix pages and wrote these files. It is not kept, because from now on
the pages are edited by hand. `README.md` says how.
