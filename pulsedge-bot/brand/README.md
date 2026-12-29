# Brand kit

`python build.py OUT_FOLDER` makes every PulsEdge logo and social picture: logos (SVG and PNG), profile pictures,
covers, three Instagram posts, a story, highlight covers, website icons and the link-share picture.

- `mark.py` draws the mark: five arms of a crystal on an isometric grid. Change it there and everything follows.
- The site's header mark is the same shape in the text colour; `assets/mark.svg`, `favicon.png`, `apple-touch-icon.png`
  and `share.jpg` are copies from the kit's `website` folder.
- Needs shapely, fonttools, uharfbuzz, pillow, and node with playwright. Anek Latin (OFL) is downloaded each time.
