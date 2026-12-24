# Adding a post

Write a JSON file outside the repository, then run `python3 _tools/add_post.py /path/post.json` from the repository root.
The script draws the cover, writes the post page, and updates the home page and sitemap. It refuses duplicates.

Fields:
- slug: lowercase-with-hyphens
- title: under 80 characters, says what the app does
- summary: one or two plain sentences
- category: one of Video, Audio, Assistant, Image, Coding, Productivity, Research
- icon: chat, image, video, audio, code, search, document, agent, chart or globe
- alt: "A glass tile with a ... icon, connected to glowing circuit lines"
- price: short. free (optional): starts with Yes or No, then the limit
- app_url: the official site
- body: HTML using only p, h2, ul, li, strong, em. An opening paragraph, then the headings "What stands out" (ul), "Who it suits", "Watch out for"
- sources: at least two https links that were really opened, the official one first
- checked: YYYY-MM-DD, the day prices were checked

Style: plain English, short sentences, 180 to 350 words, no hype, never claim hands-on testing. Write in your own words.
