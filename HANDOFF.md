# Handoff: portfolio site off Wix

## Where it stands (2026-12-13)

- The whole Wix site is rebuilt here: the home page, the blog, its 3 category pages and all 8
  posts. Text is copied word for word from Wix.
- Checked against Wix side by side at desktop width. The phone layout is new, because Wix's own
  phone version cuts text off.
- 39 click-through checks pass (`checks/interact.py`): poem tabs, photo viewer, phone menu, jump
  links, blog card sizes, Recent Posts, copy link, the video, every internal link and picture.
- A second Claude reviewed it fresh. Everything it found is fixed except the items under
  "Next steps".
- **Live at https://alicadesilva.github.io** (since 2026-12-20), from the public repository
  https://github.com/alicadesilva/alicadesilva.github.io on Alica's personal GitHub account.
  Every push to `main` updates the site within a minute or two. Small edits can also be made
  straight on github.com (pencil icon on a file, then "Commit changes").
- Pushing from this PC: the project's own git settings make git use Windows' GitHub sign-in as
  `alicadesilva`, not the work account's `gh` login, and commits carry the personal account's
  private email. Keep it that way; never push this project with the work account.
- To look at it on this PC, ask Claude to open the "simplysilva-site" preview: it is listed in
  `~/Claude/Projects/hub-search-redesign/.claude/launch.json`.

## Decided

- Hand-built site, not WordPress or Wix (Alica, 2026-12-13).
- Hosting: GitHub Pages on a personal account (Alica, 2026-12-20), because it is simplest to
  keep up alone: files can be edited on github.com with no software. The files are public.

## Differences from Wix, on purpose

- Post view and like counts are gone (they lived in Wix's database).
- Blog tags show as plain labels, not links.
- The picture on "3 Tips for Dealing with Back-to-School Syndrome" came from Wix's own stock
  library, which can only be used on Wix sites, so it shows a plain pink-square design instead.

## Next steps

1. Optional: buy a domain (simplysilva.com was free at Cloudflare on 2026-12-13, US$11.17 a year)
   and point it at the site. Then change the full addresses in every page's head tags
   (`og:url`, `og:image`, `canonical`) to the new domain.
2. Optional: pick a new picture for the 3 Tips post.
3. Optional: rewrite README.md as a step-by-step guide for editing on github.com without Claude.

## Link previews and links (2026-12-20)

- Every page except `404.html` has link-preview tags (`og:image`, `og:url`, `canonical` and
  others) pointing at https://alicadesilva.github.io. The pictures are in `images/share/`: a
  collage of Alica for the home page, blog list, category pages and the 3 Tips post, and one per
  post. The "Staying Unplugged" picture is mostly text (the word BLACKOUT), which the team's SEO
  guide advises against; kept because it is the post's own picture.
- The links Wix had cut short are fixed: 4 turned into plain text, "this article" in the 3 Tips
  post points at the full address, and "here" in the First-Gen post (a guide that no longer
  exists) points at its 2022 copy on the Internet Archive.

## How the pages were made

A one-off script read the Wix pages and wrote these files. It is not kept, because from now on
the pages are edited by hand. `README.md` says how.
