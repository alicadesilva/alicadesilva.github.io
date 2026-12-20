# Alica De Silva's portfolio site

A copy of the Wix site https://alicadesilva.wixsite.com/simplysilva, rebuilt as plain web pages so
it can be hosted for free without Wix, without ads, and with a custom address if wanted.

There is no build step and nothing to install. Every page is an ordinary HTML file you can open
and edit in any text editor.

## What's where

| Path | What it is |
| --- | --- |
| `index.html` | The home page (hero, Writing, Poetry, Photography, Projects, About) |
| `blog/index.html` | The blog list |
| `blog/non-fiction/`, `blog/fiction/`, `blog/college-life/` | The 3 category pages |
| `blog/<post-name>/index.html` | One folder per blog post (8 posts) |
| `css/site.css` | All the styling: colours, fonts, sizes, the phone layout |
| `js/site.js` | The moving parts: phone menu, poem tabs, photo viewer, share buttons |
| `images/` | All photos, resized for the web |
| `video/` | The video in the post "How to Sink Successfully" |
| `404.html` | The page people see at an address that doesn't exist |
| `checks/` | Two scripts that screenshot the site and click through it to check nothing broke |

## Common changes

- **Change some text:** open the page's `.html` file, find the words, change them, save.
- **Add a writing card:** in `index.html`, copy one `<li>` holding an `<a class="card">` in the
  Writing section and change its link, picture and title.
- **Add a photo:** put a large copy in `images/photos/` and a square 600 × 600 copy beside it
  named `…-thumb.jpg`, then copy one `<li>` line in the Photography section of `index.html` and
  describe the photo in its `alt` text.
- **Add a blog post:** copy a post folder in `blog/`, rename it, change the text, then add a card
  for it to `blog/index.html` and to its category page.
- **Change a colour:** the colours are named at the top of `css/site.css` (for example `--pink`).

## Checking after a change

The scripts in `checks/` use Python with Playwright. With the team's Python:

```
~/.local/share/sidehustles/venv/Scripts/python.exe -I checks/shoot.py . <folder for screenshots>
~/.local/share/sidehustles/venv/Scripts/python.exe -I checks/interact.py . <folder for screenshots>
```

`shoot.py` takes desktop and phone screenshots and lists errors, broken links and missing
pictures. `interact.py` clicks the tabs, menu and photo viewer and prints PASS or FAIL for each.

## Fonts

Wix used some fonts that are not free to use elsewhere. The site uses free Google Fonts that look
the same or very close: Anton (headings), Work Sans (body text), Poppins (poem buttons), Inknut
Antiqua (blog titles) and Nunito Sans (in place of Wix's Avenir, in blog posts).
